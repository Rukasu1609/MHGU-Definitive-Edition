//! MHGU Definitive Edition Installer: the window. The mod installs whole (every package of the release) into the
//! places the player ticks; the window says per place what that does, and the one button does it. The state lives on
//! the UI thread (STATE); downloads, installs, checks and the release lists run on worker threads that hand their
//! results back through `slint::invoke_from_event_loop`. Everything that decides what goes where is in mhgu-de-core.
// Windows: a window app, no console
#![cfg_attr(windows, windows_subsystem = "windows")]

mod desktop;
mod fit;
mod fonts;
mod i18n;
mod report;

use mhgu_de_core::apply;
use mhgu_de_core::i18n::{tr, trf, trn};
use mhgu_de_core::manifest::{Kind, Manifest, Quest};
use mhgu_de_core::places::{self, Place};
use mhgu_de_core::plan::{Action, PlacePlan};
use mhgu_de_core::record::{self, Record, State};
use mhgu_de_core::saves::{self, Found, Need};
use mhgu_de_core::selfupdate::{self, Update};
use mhgu_de_core::settings::{self, Settings};
use mhgu_de_core::source::{Release, Source, installable, mod_releases};
use mhgu_de_core::version::{Version, older};
use slint::{ComponentHandle, Image, ModelRc, Rgba8Pixel, SharedPixelBuffer, SharedString, VecModel};
use std::cell::RefCell;
use std::collections::{BTreeMap, BTreeSet, HashMap};
use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::sync::atomic::{AtomicBool, AtomicU32, Ordering};
use std::time::Instant;

slint::include_modules!();

const MOD_FOLDER: &str = "MHGU Definitive Edition";
/// The UI scales offered, in percent (settings.ui_scale): 100 is the system's alone.
const SCALES: [u32; 5] = [90, 100, 110, 125, 150];

/// What the release does to a place.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum Act {
    /// up to date
    None,
    /// nothing of the mod there
    Install,
    /// a copy extracted by hand: replaced by a clean one
    Replace,
    /// an older release, or only some of the monsters
    Update,
    /// this release, the HD textures alone to add (true) or to take out
    Hd(bool),
    /// files missing or damaged, or a folder left: the mod's old name's, the HD textures extracted by hand
    Repair,
    /// a newer release than the one offered (a pre-release, with pre-releases off): left alone
    Newer,
    /// a record this installer cannot read: left alone
    Unreadable,
}

impl Act {
    fn acts(self) -> bool {
        matches!(self, Act::Install | Act::Replace | Act::Update | Act::Hd(_) | Act::Repair)
    }
}

#[derive(Clone)]
struct Planned {
    plan: PlacePlan,
    act: Act,
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Job {
    Install,
    Remove,
    Verify,
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Stage {
    Download,
    Install,
    Saves,
}

/// The running job.
struct Busy {
    job: Job,
    /// its places (indices into App.places), in order
    places: Vec<usize>,
    /// the place being done
    k: usize,
    stage: Stage,
    /// the share of the place being done
    frac: f32,
    bytes: u64,
    total: u64,
    started: Instant,
    skip_download: bool,
    /// the save being updated: (index, count, "place · save")
    save: (usize, usize, String),
    /// verify: the damaged files of each place done
    bad: HashMap<usize, usize>,
    /// a place had nothing of the mod: "Ready to hunt!" at the end
    first: bool,
}

/// What the dialog's main button does.
#[derive(Clone, Copy, PartialEq, Eq)]
enum Dlg {
    Close,
    Confirm,
    Remove(usize),
    Pre,
}

/// What a button in an InfoBar or a dialog's link opens.
#[derive(Clone)]
enum Do {
    Repair,
    Backups,
    Show(PathBuf),
}

#[derive(Clone)]
struct Info {
    tone: i32,
    title: String,
    text: String,
    action: Option<(String, Do)>,
}

enum Load {
    Loading,
    Shown,
    /// GitHub did not answer (last_error says why)
    Offline,
    /// no release this installer can install
    None,
    /// the release's manifest is unreadable: why
    Broken(String),
}

#[derive(Default)]
struct ReportState {
    game: bool,
    /// the place played in: an index into report_places()
    place: usize,
    log_on: bool,
    form: Option<report::Form>,
    values: Vec<String>,
    indices: Vec<i32>,
}

struct App {
    settings: Settings,
    /// the mod's releases and the installer's: REPO, apart only in tests
    source: Source,
    installer_source: Source,
    places: Vec<Place>,
    states: Vec<State>,
    /// the saves of each place, with what each needs
    saves: Vec<Vec<(Found, Need)>>,
    planned: Vec<Option<Planned>>,
    /// the release each place held when the window first saw it (None: none, or one copied by hand), by place id:
    /// "new" counts from the newest of the ticked places', so the dots and notes stay after the install
    start: HashMap<String, Option<String>>,
    /// what Verify found, by place id: the damaged packages, and how many files
    damaged: HashMap<String, (BTreeSet<String>, usize)>,
    running: Vec<String>,
    installer_releases: Vec<Release>,
    /// the mod's releases, newest first, for their What's new; `release` is the newest this installer installs
    releases: Vec<Release>,
    release: Option<Release>,
    manifest: Option<Manifest>,
    icons: HashMap<String, Image>,
    load: Load,
    update: Option<Update>,
    /// the installer's update downloading: its share done
    updating: Option<f32>,
    update_dismissed: bool,
    notice_dismissed: bool,
    info: Option<Info>,
    dlg: Dlg,
    dlg_links: Vec<Option<Do>>,
    warned_blocked: bool,
    busy: Option<Busy>,
    cancel: Arc<AtomicBool>,
    quit_when_done: bool,
    looking: bool,
    last_error: String,
    report: ReportState,
}

thread_local! {
    static STATE: RefCell<Option<App>> = const { RefCell::new(None) };
    static UI: RefCell<Option<slint::Weak<AppWindow>>> = const { RefCell::new(None) };
}

fn with<R>(f: impl FnOnce(&mut App, &AppWindow) -> R) -> Option<R> {
    let ui = UI.with_borrow(|w| w.as_ref().and_then(|w| w.upgrade()))?;
    STATE.with_borrow_mut(|s| s.as_mut().map(|a| f(a, &ui)))
}

/// Run `f` on the UI thread (from a worker).
fn later(f: impl FnOnce(&mut App, &AppWindow) + Send + 'static) {
    let _ = slint::invoke_from_event_loop(move || {
        with(f);
    });
}

/// A package's quests on its card, a row per rank (Village, then the Hub's Low, High and G Rank): the rank with its
/// stars, the names of its quests.
fn quest_rows(quests: &[Quest]) -> Vec<(String, String)> {
    (0..4)
        .filter_map(|r| {
            let qs: Vec<&Quest> = quests.iter().filter(|q| q.rank().0 == r).collect();
            let lo = qs.iter().map(|q| q.rank().1).min()?;
            let hi = qs.iter().map(|q| q.rank().1).max()?;
            let stars = if lo == hi { lo.to_string() } else { format!("{lo}–{hi}") };
            let rank = match r {
                0 => trf("Village ★{}", &[&stars]),
                1 => trf("Low Rank ★{}", &[&stars]),
                2 => trf("High Rank ★{}", &[&stars]),
                _ => trf("G★{}", &[&stars]),
            };
            let names: Vec<String> = qs.iter().map(|q| q.shown_title()).collect();
            Some((rank, names.join(" · ")))
        })
        .collect()
}

/// A size in the window's language: its unit words ("{} MB", "{} KB") and decimal separator (tr(".")).
fn human(n: u64) -> String {
    let mb = n as f64 / 1_000_000.0;
    let num = |s: String| s.replace('.', &tr("."));
    if mb >= 100.0 {
        trf("{} MB", &[&format!("{mb:.0}")])
    } else if mb >= 1.0 {
        trf("{} MB", &[&num(format!("{mb:.1}"))])
    } else {
        trf("{} KB", &[&(n / 1000).max(1)])
    }
}

/// "A, B and C".
fn names(l: &[String]) -> String {
    match l {
        [] => String::new(),
        [a] => a.clone(),
        [rest @ .., last] => trf("{} and {}", &[&rest.join(", "), last]),
    }
}

fn open_url(url: &str) {
    if url.is_empty() {
        return;
    }
    #[cfg(windows)]
    let r = std::process::Command::new("explorer").arg(url).spawn();
    #[cfg(not(windows))]
    let r = std::process::Command::new("xdg-open").arg(url).spawn();
    let _ = r;
}

/// The file manager on `file`, selected where the system allows it.
fn show_file(file: &Path) {
    #[cfg(windows)]
    let _ = std::process::Command::new("explorer").arg(format!("/select,{}", file.display())).spawn();
    #[cfg(not(windows))]
    open_url(&file.parent().unwrap_or(file).display().to_string());
}

fn open_backups() {
    let d = saves::backup_dir();
    let _ = std::fs::create_dir_all(&d);
    open_url(&d.display().to_string());
}

/// The licenses page (installer/about.toml) written out for the browser: a lone .exe has no file beside it to open.
fn open_licenses() {
    let f = std::env::temp_dir().join("mhgu-de-installer-licenses.html");
    if std::fs::write(&f, include_str!("../assets/licenses.html")).is_ok() {
        open_url(&f.display().to_string());
    }
}

fn monogram(title: &str) -> String {
    let words: Vec<&str> = title.split_whitespace().collect();
    let s: String = if words.len() >= 2 {
        words.iter().take(2).filter_map(|w| w.chars().next()).collect()
    } else {
        title.chars().take(2).collect()
    };
    s.to_uppercase()
}

fn model<T: Clone + 'static>(v: Vec<T>) -> ModelRc<T> {
    ModelRc::new(VecModel::from(v))
}

fn strings(v: Vec<String>) -> ModelRc<SharedString> {
    model(v.into_iter().map(SharedString::from).collect())
}

fn sec(icon: i32, tone: i32, title: String, lines: Vec<String>, link: String) -> Sec {
    Sec { icon, tone, title: title.into(), lines: strings(lines), link: link.into() }
}

// ------------------------------------------------------------------------------------------ loading

/// What the loader thread brings back.
struct Loaded {
    installer_releases: Vec<Release>,
    releases: Result<Vec<Release>, String>,
    manifest: Option<Result<Manifest, String>>,
    icons: Vec<(String, u32, u32, Vec<u8>)>,
}

/// The mod's releases, and the manifest and icons of the newest this installer installs.
fn load(src: Source, installer_src: Source, prereleases: bool) -> Loaded {
    let all = src.releases();
    // the installer's releases only offer an update: without them the mod still installs
    let installer_releases = match &all {
        Ok(a) if installer_src == src => a.clone(),
        _ => installer_src.releases().unwrap_or_default(),
    };
    let mut out = Loaded { installer_releases, releases: Ok(vec![]), manifest: None, icons: vec![] };
    let releases = match all {
        Ok(r) => mod_releases(&r, prereleases),
        Err(e) => {
            out.releases = Err(e);
            return out;
        }
    };
    let Some(rel) = installable(&releases).next().cloned() else {
        out.releases = Ok(releases);
        return out;
    };
    let manifest = rel
        .asset("manifest.json")
        .ok_or_else(|| tr("The release has no manifest.json"))
        .and_then(|a| src.bytes(a))
        .and_then(|b| Manifest::parse(&b));
    if let Ok(m) = &manifest
        && let Some(a) = m.icons.as_ref().and_then(|n| rel.asset(n))
        && let Ok(z) = src.bytes(a)
        && let Ok(entries) = mhgu_de_core::zipread::entries(&mut std::io::Cursor::new(&z))
    {
        for e in entries {
            let Some(name) = e.name.strip_suffix(".png") else { continue };
            let Ok(png) = mhgu_de_core::zipread::read(&mut std::io::Cursor::new(&z), &e) else { continue };
            if let Ok(img) = image::load_from_memory_with_format(&png, image::ImageFormat::Png) {
                let rgba = img.to_rgba8();
                out.icons.push((name.to_string(), rgba.width(), rgba.height(), rgba.into_raw()));
            }
        }
    }
    out.releases = Ok(releases);
    out.manifest = Some(manifest);
    out
}

fn start_loading(app: &mut App, ui: &AppWindow) {
    app.load = Load::Loading;
    app.manifest = None;
    app.release = None;
    replan(app);
    refresh_all(app, ui);
    let (src, installer_src, pre) = (app.source.clone(), app.installer_source.clone(), app.settings.prereleases);
    std::thread::spawn(move || {
        let l = load(src, installer_src, pre);
        later(move |app, ui| loaded(app, ui, l));
    });
}

fn loaded(app: &mut App, ui: &AppWindow, l: Loaded) {
    app.installer_releases = l.installer_releases;
    for (name, w, h, px) in l.icons {
        let buf = SharedPixelBuffer::<Rgba8Pixel>::clone_from_slice(&px, w, h);
        app.icons.insert(name, Image::from_rgba8(buf));
    }
    match l.releases {
        Err(e) => {
            app.last_error = trf("Reading the releases: {}", &[&e]);
            app.load = Load::Offline;
        }
        Ok(r) => {
            app.releases = r;
            match l.manifest {
                None => app.load = Load::None,
                Some(Err(e)) => {
                    app.last_error = trf("Reading the release: {}", &[&e]);
                    app.load = Load::Broken(e);
                }
                Some(Ok(m)) => {
                    app.release = installable(&app.releases).next().cloned();
                    app.manifest = Some(m);
                    app.load = Load::Shown;
                }
            }
        }
    }
    if app.settings.check_updates || too_new(app) {
        app.update = selfupdate::available(&app.installer_releases, mhgu_de_core::VERSION);
    }
    reread_places(app);
    refresh_all(app, ui);
    // snapshots (MHGU_DE_SNAPSHOT): open a dialog or a tab first
    match std::env::var("MHGU_DE_SNAPSHOT_OPEN").as_deref() {
        Ok("settings") => open_settings(app, ui),
        Ok("report") => open_report(app, ui, None, false),
        Ok("confirm") => confirm(app, ui),
        Ok("notes") => ui.set_tab(2),
        Ok("maps") => ui.set_tab(1),
        _ => {}
    }
}

fn too_new(app: &App) -> bool {
    app.manifest.as_ref().is_some_and(|m| older(mhgu_de_core::VERSION, &m.installer_min))
}

type Scan = (Vec<Place>, Vec<State>, Vec<Vec<(Found, Need)>>);

/// The places, what they hold and their saves, read from disk.
fn scan(custom: &[places::Custom], m: Option<&Manifest>) -> Scan {
    let places = places::detect(custom);
    let mod_folder = m.map_or(MOD_FOLDER, |m| &m.mod_folder);
    let states = places.iter().map(|p| record::read(p, mod_folder)).collect();
    let saves = places
        .iter()
        .map(|p| match m {
            Some(m) if p.found() => {
                let steps = saves::steps(m).unwrap_or_default();
                let fmt = saves::format(m);
                saves::find(p)
                    .into_iter()
                    .map(|f| {
                        let n = saves::need(&f, &steps, fmt.as_deref());
                        (f, n)
                    })
                    .collect()
            }
            _ => vec![],
        })
        .collect();
    (places, states, saves)
}

fn reread_places(app: &mut App) {
    let s = scan(&app.settings.custom, app.manifest.as_ref());
    take_scan(app, s);
}

fn take_scan(app: &mut App, (places, states, saves): Scan) {
    for (p, s) in places.iter().zip(&states).filter(|(p, _)| p.found()) {
        app.start.entry(p.id()).or_insert_with(|| s.record().map(|r| r.release.clone()));
    }
    app.places = places;
    app.states = states;
    app.saves = saves;
    replan(app);
}

fn replan(app: &mut App) {
    let Some(m) = &app.manifest else {
        app.planned = vec![None; app.places.len()];
        return;
    };
    let wanted = m.whole(app.settings.hd_textures);
    app.planned = app
        .places
        .iter()
        .map(|p| {
            if !p.found() {
                return None;
            }
            let damaged = app.damaged.get(&p.id()).map(|d| d.0.clone()).unwrap_or_default();
            let (state, plan) = apply::plan_for(p, m, &wanted, false, &damaged);
            let act = act_of(m, &state, &plan);
            Some(Planned { plan, act })
        })
        .collect();
}

fn act_of(m: &Manifest, s: &State, p: &PlacePlan) -> Act {
    match s {
        State::Unreadable(_) => Act::Unreadable,
        State::HandInstalled => Act::Replace,
        State::Empty if p.is_empty() => Act::None,
        State::Empty => Act::Install,
        State::Recorded(r) if older(&m.release, &r.release) => Act::Newer,
        State::Recorded(_) if p.is_empty() => Act::None,
        State::Recorded(r) => {
            if r.release == m.release
                && let [c] = &p.changes[..]
                && c.kind == Kind::Hd
                && !matches!(c.action, Action::Update { .. })
            {
                return Act::Hd(c.action == Action::Add);
            }
            let grows = p.changes.iter().any(|c| match &c.action {
                Action::Add => true,
                Action::Update { from } => *from != c.version,
                Action::Remove { .. } => false,
            });
            if grows || older(&r.release, &m.release) { Act::Update } else { Act::Repair }
        }
    }
}

// ------------------------------------------------------------------------------------------ what the places get

fn ticked(app: &App, i: usize) -> bool {
    app.places[i].found() && app.settings.ticked.contains(&app.places[i].id())
}

fn act(app: &App, i: usize) -> Act {
    app.planned.get(i).and_then(|p| p.as_ref()).map_or(Act::None, |p| p.act)
}

/// The ticked places the button acts on.
fn acting(app: &App) -> Vec<usize> {
    if too_new(app) {
        return vec![];
    }
    (0..app.places.len()).filter(|&i| ticked(app, i) && act(app, i).acts()).collect()
}

fn running(app: &App, i: usize) -> bool {
    app.places[i].is_running(&app.running)
}

fn record_of(app: &App, i: usize) -> Option<&Record> {
    app.states.get(i).and_then(State::record)
}

fn verifiable(app: &App, i: usize) -> bool {
    app.places[i].found() && record_of(app, i).is_some()
}

/// The folders beside the mod's that the install removes from a place: (the mod's old name's, the HD textures
/// extracted by hand).
fn old_folders(app: &App, i: usize) -> (bool, bool) {
    let (Some(m), Some(Some(p))) = (&app.manifest, app.planned.get(i)) else { return (false, false) };
    let hd = p.plan.legacy.iter().filter(|d| d.ends_with(m.hd_folder())).count();
    (p.plan.legacy.len() > hd, hd > 0)
}

/// The saves of `list` that the install updates: (place, save).
fn save_jobs(app: &App, list: &[usize]) -> Vec<(usize, Found)> {
    list.iter()
        .flat_map(|&i| app.saves[i].iter().filter(|(_, n)| n.steps() || n.split()).map(move |(f, _)| (i, f.clone())))
        .collect()
}

/// The saves of `list` that cannot be updated: (place, save label, why).
fn blocked_saves(app: &App, list: &[usize]) -> Vec<(usize, String, String)> {
    list.iter()
        .flat_map(|&i| {
            app.saves[i].iter().filter_map(move |(f, n)| match n {
                Need::Blocked(why) => Some((i, f.label.clone(), why.clone())),
                _ => None,
            })
        })
        .collect()
}

fn verb(app: &App, list: &[usize]) -> String {
    let acts: Vec<Act> = list.iter().map(|&i| act(app, i)).collect();
    let anyway = app.warned_blocked && !blocked_saves(app, list).is_empty();
    if acts.iter().any(|a| matches!(a, Act::Install | Act::Replace)) {
        if anyway { tr("Install anyway") } else { tr("Install") }
    } else if acts.iter().any(|a| matches!(a, Act::Update | Act::Hd(_))) {
        if anyway { tr("Update anyway") } else { tr("Update") }
    } else if anyway {
        tr("Repair anyway")
    } else {
        tr("Repair")
    }
}

fn full_names(app: &App, list: &[usize]) -> Vec<String> {
    list.iter().map(|&i| app.places[i].full_name()).collect()
}

/// The files `list` takes from a zip, once each.
fn to_fetch(app: &App, list: &[usize]) -> BTreeSet<String> {
    list.iter().filter_map(|&i| app.planned[i].as_ref()).flat_map(|p| p.plan.from_zip.iter().cloned()).collect()
}

/// What the zips `list` needs (apply::zips_for) download, those in the cache left out.
fn download_size(app: &App, list: &[usize]) -> u64 {
    let Some(m) = &app.manifest else { return 0 };
    let cache = settings::cache_dir();
    apply::zips_for(m, &to_fetch(app, list), &cache)
        .iter()
        .filter(|z| !apply::cached(m, z, &cache))
        .map(|z| z.size)
        .sum()
}

/// The newest release among the ticked places when the window first saw them: what "new" counts from.
fn since(app: &App) -> Option<String> {
    (0..app.places.len())
        .filter(|&i| ticked(app, i))
        .filter_map(|i| app.start.get(&app.places[i].id())?.as_ref())
        .max_by_key(|v| Version::parse(v))
        .cloned()
}

/// What "new" counts from: since(), else the release before the latest.
fn base(app: &App) -> Option<Version> {
    if let Some(s) = since(app) {
        return Version::parse(&s);
    }
    let latest = app.release.as_ref()?.version();
    app.releases.iter().find(|r| !r.prerelease && r.version() < latest).and_then(Release::version)
}

/// The release that brought package `name` (its manifest's since), when it is new since base().
fn new_in(app: &App, name: &str) -> Option<String> {
    let m = app.manifest.as_ref()?;
    let since = m.package(name).and_then(|p| Version::parse(&p.since)).or_else(|| Version::parse(&m.release))?;
    // the first release: all of it is new
    base(app).is_none_or(|b| since > b).then(|| since.to_string())
}

/// The releases since base(), newest first: the latest's pre-release, never older ones.
fn news(app: &App) -> Vec<Release> {
    let Some(latest) = app.release.as_ref().and_then(Release::version) else { return vec![] };
    let b = base(app);
    app.releases
        .iter()
        .filter(|r| r.version().is_some_and(|v| v <= latest && b.as_ref().is_none_or(|b| v > *b)))
        .filter(|r| !r.prerelease || r.version().as_ref() == Some(&latest))
        .cloned()
        .collect()
}

// ------------------------------------------------------------------------------------------ the left panel

fn refresh_release(app: &App, ui: &AppWindow) {
    match &app.load {
        Load::Loading => ui.set_rel_state(0),
        Load::Shown => ui.set_rel_state(1),
        Load::Offline => {
            ui.set_rel_state(2);
            ui.set_rel_none(tr("Release unknown while offline").into());
        }
        Load::None => {
            ui.set_rel_state(2);
            ui.set_rel_none(tr("No release this installer can install yet").into());
        }
        Load::Broken(_) => {
            ui.set_rel_state(2);
            ui.set_rel_none(tr("The release can't be read").into());
        }
    }
    let (Some(m), Some(rel)) = (&app.manifest, &app.release) else { return };
    ui.set_rel_version(m.release.clone().into());
    ui.set_rel_pre(m.prerelease);
    ui.set_rel_meta(format!("{} · {}", rel.day(), human(m.size())).into());
    let item = |p: &mhgu_de_core::manifest::Package, map: bool, rows: Vec<(String, String)>| {
        let new = new_in(app, &p.name);
        let icon = p.icon.as_ref().and_then(|_| app.icons.get(&p.name)).cloned();
        RosterItem {
            title: p.shown_title().into(),
            sub: p.shown_subtitle().into(),
            monogram: monogram(&p.title).into(),
            has_icon: icon.is_some(),
            icon: icon.unwrap_or_default(),
            is_new: new.is_some(),
            new_in: new.map_or_else(String::new, |v| trf("New in {}", &[&v])).into(),
            map,
            rows: model(rows.into_iter().map(|(k, v)| Pair { key: k.into(), value: v.into() }).collect()),
        }
    };
    let monsters: Vec<RosterItem> = m
        .packages
        .iter()
        .filter(|p| p.kind == Kind::Monster || p.card)
        .map(|p| {
            let maps: Vec<String> = p
                .requires
                .iter()
                .filter_map(|r| m.package(r).filter(|q| q.kind == Kind::Map))
                .map(|q| q.shown_title())
                .collect();
            let mut rows = if maps.is_empty() { vec![] } else { vec![(tr("Fought in"), maps.join(", "))] };
            rows.extend(quest_rows(&p.quests));
            item(p, false, rows)
        })
        .collect();
    let maps: Vec<RosterItem> = m
        .packages
        .iter()
        .filter(|p| p.kind == Kind::Map && !p.unlisted)
        .map(|p| {
            let mut rows = vec![];
            let who: Vec<String> =
                m.needed_by(&p.name).iter().filter(|q| q.kind == Kind::Monster).map(|q| q.shown_title()).collect();
            if !who.is_empty() {
                rows.push((tr("Fought here"), who.join(", ")));
            }
            let tours: Vec<String> = quest_rows(&p.quests).into_iter().map(|(rank, _)| rank).collect();
            for b in m.packages.iter().filter(|b| b.kind == Kind::Bundle && b.requires.contains(&p.name)) {
                // releases up to 3.1.1 name no quest
                let what = if tours.is_empty() { tr("Its tours come with the map") } else { tours.join(" · ") };
                rows.push((b.shown_title(), what));
            }
            item(p, true, rows)
        })
        .collect();
    let dot_hint = match since(app) {
        Some(s) => trf(" A dot: new since {}, the newest release in your ticked places.", &[&s]),
        None => trf(" A dot: new in {}.", &[&m.release]),
    };
    let hint = |base: String, l: &[RosterItem]| if l.iter().any(|x| x.is_new) { base + &dot_hint } else { base };
    ui.set_monsters_hint(hint(tr("Click a monster to see where it is fought."), &monsters).into());
    ui.set_maps_hint(hint(tr("Click a map to see who is fought there."), &maps).into());
    ui.set_monsters(model(monsters));
    ui.set_maps(model(maps));
    // what is new
    let n = news(app);
    let installed = n.is_empty();
    let shown = if installed { vec![rel.clone()] } else { n.clone() };
    let lead = if installed {
        trf("You have {} in every ticked place. Its notes:", &[&m.release])
    } else if let Some(s) = since(app) {
        trf("Everything since {}, the newest release in your ticked places.", &[&s])
    } else {
        trf("New in {}.", &[&m.release])
    };
    ui.set_notes_lead(lead.into());
    let notes: Vec<NoteRelease> = shown
        .iter()
        .map(|r| NoteRelease {
            version: r.version().map_or_else(|| r.tag.clone(), |v| v.to_string()).into(),
            date: r.day().into(),
            badge: if r.tag != rel.tag {
                0
            } else if r.prerelease {
                2
            } else {
                1
            },
            installed,
            groups: model(
                r.notes().into_iter().map(|g| NoteGroup { title: g.title.into(), items: strings(g.items) }).collect(),
            ),
        })
        .collect();
    ui.set_notes(model(notes));
    ui.set_notes_count(n.len() as i32);
    ui.set_notes_dot(!installed);
    ui.set_notes_page(!rel.page.is_empty());
}

// ------------------------------------------------------------------------------------------ the right panel

/// A place's status: (first line, second line, tone, icon, bar).
fn row_status(app: &App, i: usize) -> (String, String, i32, i32, f32) {
    let p = &app.places[i];
    let v = app.manifest.as_ref().map_or_else(String::new, |m| m.release.clone());
    if !p.found() {
        let why = if p.kind == places::Kind::SdCard {
            tr("Insert the card, then look again")
        } else {
            tr("The folder is gone")
        };
        return (tr("Not found"), why, 0, 0, -1.0);
    }
    if let Some(b) = &app.busy
        && let Some(k) = b.places.iter().position(|&x| x == i)
    {
        let pct = |f: f32| format!("{:.0}", f * 100.0);
        if b.job == Job::Verify {
            if k > b.k {
                return (tr("Waiting"), tr("To verify"), 0, 0, -1.0);
            }
            if !b.bad.contains_key(&i) {
                return (trf("Verifying… {} %", &[&pct(b.frac)]), tr("Each file against its checksum"), 1, 0, b.frac);
            }
            let files = record_of(app, i).map_or(0, |r| r.packages.values().map(|x| x.files.len()).sum());
            return match b.bad[&i] {
                0 => (tr("Intact"), trn("{} file checked", "{} files checked", files), 3, 2, -1.0),
                n => (trn("{} file damaged", "{} files damaged", n), tr("Repair puts them back"), 2, 0, -1.0),
            };
        }
        if b.stage == Stage::Download || k > b.k {
            let after = if b.job == Job::Remove { String::new() } else { tr("After the download") };
            return (tr("Waiting"), after, 0, 0, -1.0);
        }
        if b.stage == Stage::Install && k == b.k {
            let a = if b.job == Job::Remove { tr("Removing…") } else { trf("Installing… {} %", &[&pct(b.frac)]) };
            return (a, String::new(), 1, 0, b.frac);
        }
        if b.job == Job::Remove {
            return (tr("Removed"), String::new(), 0, 0, -1.0);
        }
        return (v, tr("Installed"), 3, 1, -1.0);
    }
    let state = &app.states[i];
    let Some(pl) = app.planned.get(i).and_then(|p| p.as_ref()) else {
        // no release known
        return match state {
            State::Recorded(r) => (trf("{} installed", &[&r.release]), tr("Release unknown"), 0, 0, -1.0),
            State::HandInstalled => (tr("Copied by hand"), tr("Release unknown"), 0, 0, -1.0),
            _ => (tr("Not installed"), String::new(), 0, 0, -1.0),
        };
    };
    if !ticked(app, i) {
        return match state {
            State::HandInstalled => (tr("Copied by hand"), tr("Not ticked: left as it is"), 0, 0, -1.0),
            State::Recorded(r) if older(&r.release, &v) => {
                (trf("{} installed", &[&r.release]), tr("Not ticked: left as it is"), 0, 0, -1.0)
            }
            State::Recorded(r) => (r.release.clone(), tr("Not ticked"), 0, 1, -1.0),
            State::Unreadable(_) => (tr("Unreadable install record"), tr("Not ticked: left as it is"), 0, 0, -1.0),
            State::Empty => (tr("Not installed"), tr("Tick it to install here"), 0, 0, -1.0),
        };
    }
    if running(app, i) && pl.act.acts() {
        return (trf("{} is running", &[&p.name]), tr("Close it to go on"), 2, 0, -1.0);
    }
    let m = app.manifest.as_ref().expect("planned with a manifest");
    match (pl.act, state) {
        (Act::Install, _) => (trf("Will install {}", &[&v]), tr("New install"), 1, 0, -1.0),
        (Act::Replace, _) => (tr("Copied by hand"), trf("Replaced by a clean {}", &[&v]), 2, 0, -1.0),
        (Act::Update, State::Recorded(r)) => {
            let a = if r.release == v { v.clone() } else { format!("{} → {v}", r.release) };
            let n = r.monsters().count();
            let b = if n < m.monsters().count() {
                trn("{} monster → all of them", "{} monsters → all of them", n)
            } else {
                tr("Update")
            };
            (a, b, 1, 0, -1.0)
        }
        (Act::Hd(true), _) => (v, tr("Adds the HD textures"), 1, 0, -1.0),
        (Act::Hd(false), _) => (v, tr("Removes the HD textures"), 1, 0, -1.0),
        (Act::Repair, _) => {
            let files = app.damaged.get(&p.id()).map_or(0, |d| d.1);
            let missing =
                pl.plan.changes.iter().any(|c| matches!(&c.action, Action::Update { from } if *from == c.version));
            let a = if files > 0 {
                trn("{} file damaged", "{} files damaged", files)
            } else if !missing && !pl.plan.legacy.is_empty() {
                tr("Old folder left")
            } else {
                tr("Files missing")
            };
            (a, trf("Repaired with {}", &[&v]), 2, 0, -1.0)
        }
        (Act::Newer, State::Recorded(r)) => (r.release.clone(), trf("Newer than {}", &[&v]), 0, 0, -1.0),
        (Act::Unreadable, _) => (tr("Unreadable install record"), tr("Left as it is"), 2, 0, -1.0),
        _ => (v, tr("Up to date"), 3, 1, -1.0),
    }
}

fn place_items(app: &App) -> Vec<PlaceItem> {
    (0..app.places.len())
        .map(|i| {
            let p = &app.places[i];
            let (status, status_sub, tone, status_icon, progress) = row_status(app, i);
            let mut chips: Vec<String> = vec![];
            if !p.chip.is_empty() {
                chips.push(p.chip.clone());
            }
            if p.custom {
                chips.push(tr("Added"));
            }
            let mut notes = vec![];
            let (old, hd) = old_folders(app, i);
            if app.busy.as_ref().is_none_or(|b| !b.places.contains(&i)) {
                if old {
                    notes.push(tr("Old “MH4U Port” folder: removed by the next install"));
                }
                if hd {
                    notes.push(tr("HD textures extracted by hand: replaced by the next install"));
                }
            }
            if let State::Unreadable(why) = &app.states[i] {
                notes.push(why.clone());
            }
            for (_, label, why) in blocked_saves(app, &[i]) {
                notes.push(trf("{} can't be updated: {}", &[&label, &why]));
            }
            let held = !matches!(app.states[i], State::Empty);
            let kind = match p.kind {
                places::Kind::Ryujinx | places::Kind::Yuzu => 0,
                places::Kind::Recomp => 1,
                places::Kind::SdCard => 2,
                places::Kind::Folder => 3,
            };
            let open_label = if held && p.found() {
                tr("Open the mod folder")
            } else if p.kind == places::Kind::SdCard {
                tr("Open the card")
            } else {
                tr("Open the folder")
            };
            PlaceItem {
                name: p.name.clone().into(),
                chips: strings(chips),
                path: p.root.display().to_string().into(),
                kind,
                ticked: ticked(app, i),
                can_tick: p.found() && app.busy.is_none(),
                notes: strings(notes),
                status: status.into(),
                status_sub: status_sub.into(),
                tone,
                status_icon,
                progress,
                can_verify: verifiable(app, i),
                open_label: open_label.into(),
                can_remove: p.found()
                    && held
                    && app.manifest.is_some()
                    && !matches!(app.states[i], State::Unreadable(_)),
                can_forget: p.custom,
            }
        })
        .collect()
}

fn info_item(
    id: &str,
    tone: i32,
    title: String,
    text: String,
    action: String,
    primary: bool,
    closable: bool,
) -> InfoItem {
    InfoItem {
        id: id.into(),
        tone,
        title: title.into(),
        text: text.into(),
        action: action.into(),
        primary,
        closable,
        progress: -1.0,
    }
}

fn infobars(app: &App) -> Vec<InfoItem> {
    let mut out = vec![];
    let rel = app.manifest.as_ref().map_or_else(String::new, |m| m.release.clone());
    if let (Some(f), Some(u)) = (app.updating, &app.update) {
        let (title, text) = if f >= 1.0 {
            (tr("Restarting…"), String::new())
        } else {
            let size = u.size();
            (
                trf("Updating the installer to {}", &[&u.version]),
                trf("{} of {}", &[&human((f as f64 * size as f64) as u64), &human(size)]),
            )
        };
        let mut b = info_item("updating", 0, title, text, String::new(), false, false);
        b.progress = f.min(1.0);
        out.push(b);
    } else if let Some(u) = &app.update {
        if too_new(app) {
            out.push(info_item(
                "update",
                2,
                trf("Release {} needs a newer installer.", &[&rel]),
                trf("Installer {} is out ({}): it replaces this one and restarts.", &[&u.version, &human(u.size())]),
                tr("Update the installer"),
                true,
                false,
            ));
        } else if !app.update_dismissed {
            out.push(info_item(
                "update",
                0,
                trf("Installer {} is out.", &[&u.version]),
                trf("{} · it replaces this one and restarts.", &[&human(u.size())]),
                tr("Update"),
                false,
                true,
            ));
        }
    } else if let Some(m) = app.manifest.as_ref().filter(|_| too_new(app)) {
        out.push(info_item(
            "installer-page",
            2,
            trf("Release {} needs installer {} or newer.", &[&rel, &m.installer_min]),
            tr("Download the new installer from its release page."),
            tr("Open the page"),
            true,
            false,
        ));
    }
    match &app.load {
        Load::Offline => out.push(info_item(
            "retry",
            3,
            tr("Can't reach GitHub."),
            tr("Check the connection. The places still show what they hold."),
            tr("Try again"),
            false,
            false,
        )),
        Load::Broken(e) => {
            out.push(info_item("retry", 3, tr("The release can't be read."), e.clone(), tr("Try again"), false, false))
        }
        _ => {}
    }
    if let Some(m) = &app.manifest
        && !app.notice_dismissed
        && (0..app.places.len()).any(|i| {
            ticked(app, i)
                && act(app, i) == Act::Update
                && record_of(app, i).is_some_and(|r| r.monsters().count() < m.monsters().count())
        })
    {
        out.push(info_item(
            "notice",
            0,
            tr("Everything comes together now."),
            tr("The mod now installs whole: every monster, map and quest. A place that held only some monsters gets the rest."),
            String::new(),
            false,
            true,
        ));
    }
    if let Some(i) = &app.info {
        let label = i.action.as_ref().map_or_else(String::new, |a| a.0.clone());
        out.push(info_item("info", i.tone, i.title.clone(), i.text.clone(), label, false, true));
    }
    out
}

/// The footer: what the button does, and the button.
struct Foot {
    icon: i32,
    title: String,
    sub: String,
    warn: String,
    action: String,
    primary: bool,
    enabled: bool,
}

fn foot(icon: i32, title: String, sub: String, action: String, primary: bool, enabled: bool) -> Foot {
    Foot { icon, title, sub, warn: String::new(), action, primary, enabled }
}

fn footer(app: &App, ui: &AppWindow) {
    let f = footer_of(app, ui);
    ui.set_foot_icon(f.icon);
    ui.set_foot_title(f.title.into());
    ui.set_foot_sub(f.sub.into());
    ui.set_foot_warn(f.warn.into());
    ui.set_foot_action(f.action.into());
    ui.set_foot_primary(f.primary);
    ui.set_foot_enabled(f.enabled);
}

fn footer_of(app: &App, ui: &AppWindow) -> Foot {
    if let Some(b) = &app.busy {
        let name = |k: usize| b.places.get(k).map_or_else(String::new, |&i| app.places[i].full_name());
        let n = b.places.len();
        let of = |t: String| if n > 1 { trf("{} ({} of {})", &[&t, &(b.k + 1), &n]) } else { t };
        let v = app.manifest.as_ref().map_or_else(String::new, |m| m.release.clone());
        let (title, sub, f) = match (b.job, b.stage) {
            (Job::Verify, _) => (
                of(trf("Verifying {}", &[&name(b.k)])),
                tr("Each file checked against its checksum in the install record"),
                (b.k as f32 + b.frac) / n as f32,
            ),
            (_, Stage::Download) => {
                let secs = b.started.elapsed().as_secs_f64().max(0.1);
                let speed = b.bytes as f64 / secs;
                let left = b.total.saturating_sub(b.bytes) as f64 / speed.max(1.0);
                let eta = if b.bytes == 0 {
                    String::new()
                } else if left < 1.5 {
                    tr("almost done")
                } else {
                    trf("about {} s left", &[&(left.ceil() as u64)])
                };
                let mbs = format!("{:.1}", speed / 1e6).replace('.', &tr("."));
                (
                    trf("Downloading release {}", &[&v]),
                    trf("{} of {} · {} MB/s · {}", &[&human(b.bytes), &human(b.total), &mbs, &eta]),
                    if b.total > 0 { b.bytes as f32 / b.total as f32 * 0.85 } else { 0.0 },
                )
            }
            (Job::Remove, _) => (trf("Removing the mod from {}", &[&name(b.k)]), tr("Deleting its files"), b.frac),
            (_, Stage::Install) => {
                let (from, span) = if b.skip_download { (0.0, 0.97) } else { (0.85, 0.12) };
                (
                    of(trf("Installing into {}", &[&name(b.k)])),
                    tr("Checking every file, then swapping the folder in"),
                    from + span * (b.k as f32 + b.frac) / n as f32,
                )
            }
            (_, Stage::Saves) => (
                trf("Updating the save · {}", &[&b.save.2]),
                tr("A backup was made first"),
                0.97 + 0.03 * b.save.0 as f32 / b.save.1.max(1) as f32,
            ),
        };
        ui.set_foot_progress(f.clamp(0.0, 1.0));
        return foot(0, title, sub, String::new(), false, true);
    }
    let found: Vec<usize> = (0..app.places.len()).filter(|&i| app.places[i].found()).collect();
    let tick: Vec<usize> = found.iter().copied().filter(|&i| ticked(app, i)).collect();
    let act = acting(app);
    let verb_now = if act.is_empty() { tr("Install") } else { verb(app, &act) };
    let Some(m) = &app.manifest else {
        return match &app.load {
            Load::Loading => foot(3, tr("Looking for the latest release…"), tr("Asking GitHub"), verb_now, true, false),
            _ => foot(0, tr("Waiting for the release"), tr("The mod downloads from GitHub."), verb_now, true, false),
        };
    };
    if too_new(app) {
        let sub = trf("Release {} needs installer {} or newer.", &[&m.release, &m.installer_min]);
        return foot(0, tr("Update the installer first"), sub, verb_now, true, false);
    }
    if found.is_empty() {
        let sub = tr("Add a folder, or insert the SD card and look again.");
        return foot(0, tr("Nowhere to install yet"), sub, verb_now, true, false);
    }
    if tick.is_empty() {
        return foot(0, tr("Tick where to install"), tr("Nothing is ticked."), verb_now, true, false);
    }
    if act.is_empty() {
        let sub = trf("Release {} in {}.", &[&m.release, &names(&full_names(app, &tick))]);
        let can = tick.iter().any(|&i| verifiable(app, i));
        return foot(1, tr("Everything is up to date"), sub, tr("Verify files"), false, can);
    }
    let run: BTreeSet<String> = act.iter().filter(|&&i| running(app, i)).map(|&i| app.places[i].name.clone()).collect();
    if !run.is_empty() {
        let run: Vec<String> = run.into_iter().collect();
        let sub = tr("The game must not run while its files change. The button wakes up when it closes.");
        return foot(2, trf("Close {} to go on", &[&names(&run)]), sub, verb_now, true, false);
    }
    let by = |acts: &[Act]| -> Vec<String> {
        act.iter().filter(|&&i| acts.contains(&self::act(app, i))).map(|&i| app.places[i].full_name()).collect()
    };
    let mut parts = vec![];
    let installs = by(&[Act::Install, Act::Replace]);
    if !installs.is_empty() {
        parts.push(trf("Install into {}", &[&names(&installs)]));
    }
    let updates = by(&[Act::Update]);
    if !updates.is_empty() {
        parts.push(trf("Update {} to {}", &[&names(&updates), &m.release]));
    }
    let adds = by(&[Act::Hd(true)]);
    if !adds.is_empty() {
        parts.push(trf("Add the HD textures to {}", &[&names(&adds)]));
    }
    let takes = by(&[Act::Hd(false)]);
    if !takes.is_empty() {
        parts.push(trf("Remove the HD textures from {}", &[&names(&takes)]));
    }
    let repairs = by(&[Act::Repair]);
    if !repairs.is_empty() {
        parts.push(trf("Repair {}", &[&names(&repairs)]));
    }
    let size = download_size(app, &act);
    let mut sub =
        vec![if size == 0 { tr("Nothing to download (in the cache)") } else { trf("{} to download", &[&human(size)]) }];
    let sv = save_jobs(app, &act).len();
    sub.push(if sv > 0 {
        trn("{} save updated, backed up first", "{} saves updated, backed up first", sv)
    } else {
        tr("saves untouched")
    });
    let mut warn = vec![];
    let bl = blocked_saves(app, &act).len();
    if bl > 0 {
        warn.push(trn("{} save left as it is", "{} saves left as they are", bl));
    }
    if m.prerelease {
        warn.push(tr("pre-release"));
    }
    let mut f = foot(0, parts.join(" · "), sub.join(" · "), verb(app, &act), true, true);
    if !warn.is_empty() {
        f.warn = format!(" · {}", warn.join(" · "));
    }
    f
}

fn refresh(app: &App, ui: &AppWindow) {
    ui.set_places(model(place_items(app)));
    ui.set_busy(app.busy.is_some());
    ui.set_looking(app.looking);
    ui.set_infobars(model(infobars(app)));
    ui.set_hd_shown(app.manifest.as_ref().is_some_and(|m| m.hd.is_some()));
    ui.set_hd_on(app.settings.hd_textures);
    footer(app, ui);
}

fn refresh_all(app: &App, ui: &AppWindow) {
    refresh_release(app, ui);
    refresh(app, ui);
}

// ------------------------------------------------------------------------------------------ dialogs

#[derive(Default)]
struct Spec {
    title: String,
    lead: String,
    secs: Vec<(Sec, Option<Do>)>,
    text: String,
    steps: Vec<String>,
    details: String,
    report: bool,
    ok: String,
    ok_disabled: bool,
    cancel: String,
    hero: bool,
}

fn open_dialog(app: &mut App, ui: &AppWindow, d: Dlg, s: Spec) {
    app.dlg = d;
    app.dlg_links = s.secs.iter().map(|(_, l)| l.clone()).collect();
    ui.set_dlg_title(s.title.into());
    ui.set_dlg_lead(s.lead.into());
    ui.set_dlg_secs(model(s.secs.into_iter().map(|(x, _)| x).collect()));
    ui.set_dlg_text(s.text.into());
    ui.set_dlg_steps(strings(s.steps));
    ui.set_dlg_details(s.details.into());
    ui.set_dlg_report(s.report);
    ui.set_dlg_ok(s.ok.into());
    ui.set_dlg_ok_enabled(!s.ok_disabled);
    ui.set_dlg_cancel(s.cancel.into());
    ui.set_dlg_hero(s.hero);
    ui.set_copied(false);
    ui.set_dialog(1);
}

fn close_dialog(app: &mut App, ui: &AppWindow) {
    app.dlg = Dlg::Close;
    ui.set_dialog(0);
}

/// "Install 4.0.0?": only when more than the mod's files change (saves, a copy by hand, the old folder, a
/// pre-release, the release's own warnings) or a recomp is too old for the mod.
fn confirm(app: &mut App, ui: &AppWindow) {
    let act = acting(app);
    let Some(m) = app.manifest.clone() else { return };
    if act.is_empty() {
        return;
    }
    let v = m.release.clone();
    let mut secs = vec![];
    let sv = save_jobs(app, &act);
    if !sv.is_empty() {
        let mut lines: Vec<String> = sv
            .iter()
            .map(|(i, f)| {
                trf("{} · {}: its items and gear move to {}'s IDs.", &[&app.places[*i].full_name(), &f.label, &v])
            })
            .collect();
        lines.push(tr("A copy of each save is made first."));
        let title = trn("{} save is updated", "{} saves are updated", sv.len());
        secs.push((sec(2, 1, title, lines, tr("Open the backups folder")), Some(Do::Backups)));
    }
    let bl = blocked_saves(app, &act);
    if !bl.is_empty() {
        let lines = bl
            .iter()
            .map(|(i, l, why)| {
                trf("{} · {}: {}. Its ported items and gear may break.", &[&app.places[*i].full_name(), l, why])
            })
            .collect();
        let title = trn("{} save is left as it is", "{} saves are left as they are", bl.len());
        secs.push((sec(1, 2, title, lines, String::new()), None));
    }
    for &i in &act {
        let name = app.places[i].full_name();
        if act_is(app, i, Act::Replace) {
            let t = trf("{}: a copy extracted by hand", &[&name]);
            secs.push((
                sec(1, 2, t, vec![tr("It is deleted, then the release is installed clean.")], String::new()),
                None,
            ));
        }
        let (old, hd) = old_folders(app, i);
        if old {
            let t = trf("{}: the old “MH4U Port” folder", &[&name]);
            let l = tr("The mod's name before 2.0.0. It is deleted, or the game would load the mod twice.");
            secs.push((sec(1, 2, t, vec![l], String::new()), None));
        }
        if hd {
            let t = trf("{}: HD textures extracted by hand", &[&name]);
            let l = trf("Their folder, “{}”, is deleted: they now come inside the mod's own.", &[&m.hd_folder()]);
            secs.push((sec(1, 2, t, vec![l], String::new()), None));
        }
        if let Some(old) = app.places[i].old_recomp() {
            let min = places::RECOMP_MIN.map(|n| n.to_string()).join(".");
            let t = trf("{}: version {} is too old", &[&name, &old]);
            let l =
                trf("The mod needs MHGU PC Recomp {} or later: update it, or parts of the mod will not work.", &[&min]);
            secs.push((sec(1, 2, t, vec![l], String::new()), None));
        }
    }
    if m.prerelease {
        let l = tr(
            "A test build of the next release: it may contain bugs, and it can change the save in ways a later release does not.",
        );
        secs.push((sec(1, 2, tr("A pre-release"), vec![l], String::new()), None));
    }
    let w = m.shown_warnings();
    if !w.is_empty() {
        secs.push((sec(1, 2, trf("About release {}", &[&v]), w, String::new()), None));
    }
    let acts: Vec<Act> = act.iter().map(|&i| self::act(app, i)).collect();
    let title = if acts.iter().any(|x| matches!(x, Act::Install | Act::Replace)) {
        trf("Install {}?", &[&v])
    } else if acts.iter().any(|a| matches!(a, Act::Update | Act::Hd(_))) {
        trf("Update to {}?", &[&v])
    } else {
        tr("Repair the mod?")
    };
    let size = download_size(app, &act);
    let dl = if size == 0 { tr("nothing to download") } else { trf("{} to download", &[&human(size)]) };
    let lead = format!("{} · {dl}", names(&full_names(app, &act)));
    let ok = verb(app, &act);
    open_dialog(app, ui, Dlg::Confirm, Spec { title, lead, secs, ok, cancel: tr("Cancel"), ..Default::default() });
}

fn act_is(app: &App, i: usize, a: Act) -> bool {
    act(app, i) == a
}

/// The button: install, update or repair the ticked places, or verify them when all are up to date.
fn go(app: &mut App, ui: &AppWindow) {
    if app.busy.is_some() || app.manifest.is_none() {
        return;
    }
    let act = acting(app);
    if act.is_empty() {
        let list: Vec<usize> = (0..app.places.len()).filter(|&i| ticked(app, i) && verifiable(app, i)).collect();
        if !list.is_empty() {
            start_verify(app, ui, list);
        }
        return;
    }
    if act.iter().any(|&i| running(app, i)) {
        return;
    }
    let bl = blocked_saves(app, &act);
    // a save that cannot be updated: the first press only says so, the next goes on without it
    if !bl.is_empty() && !app.warned_blocked {
        app.warned_blocked = true;
        let n = bl.len();
        let secs = bl
            .iter()
            .map(|(i, l, why)| {
                (sec(1, 2, format!("{} · {l}", app.places[*i].full_name()), vec![why.clone()], String::new()), None)
            })
            .collect();
        let text = trn(
            "Going on leaves it as it is, which may break its ported items and gear. Check it first (another tool's data, a newer release, the game running), then press the button again to go on without it.",
            "Going on leaves them as they are, which may break their ported items and gear. Check them first (another tool's data, a newer release, the game running), then press the button again to go on without them.",
            n,
        );
        let title = trn("A save can't be updated", "{} saves can't be updated", n);
        open_dialog(app, ui, Dlg::Close, Spec { title, secs, text, ok: tr("Close"), ..Default::default() });
        refresh(app, ui);
        return;
    }
    let m = app.manifest.as_ref().expect("checked above");
    let ask = !bl.is_empty()
        || !save_jobs(app, &act).is_empty()
        || act
            .iter()
            .any(|&i| {
                act_is(app, i, Act::Replace)
                    || old_folders(app, i) != (false, false)
                    || app.places[i].old_recomp().is_some()
            })
        // a place that has this release already took its warnings: not again for the HD textures
        || (m.prerelease || !m.shown_warnings().is_empty())
            && !act.iter().all(|&i| matches!(self::act(app, i), Act::Hd(_)));
    if ask { confirm(app, ui) } else { start_install(app, ui, None) }
}

fn ready_dialog(app: &mut App, ui: &AppWindow, list: &[(String, places::Kind, String)]) {
    let v = app.manifest.as_ref().map_or_else(String::new, |m| m.release.clone());
    let all: Vec<String> = list.iter().map(|d| d.0.clone()).collect();
    // the emulators by name ("Ryujinx" twice is one)
    let emus: Vec<String> = list
        .iter()
        .filter(|d| d.1 != places::Kind::SdCard)
        .map(|d| d.2.clone())
        .collect::<BTreeSet<_>>()
        .into_iter()
        .collect();
    let mut steps = vec![];
    if !emus.is_empty() {
        steps.push(trf("Start MHGU in {}. The mod loads by itself.", &[&names(&emus)]));
    }
    if list.iter().any(|d| d.1 == places::Kind::SdCard) {
        steps.push(tr("Put the SD card back in the Switch and start MHGU through Atmosphère."));
    }
    steps.push(tr("The new quests wait on the quest boards."));
    steps.push(trf("Online, everyone in the group needs release {}.", &[&v]));
    let lead = trf("MHGU Definitive Edition {} is in {}.", &[&v, &names(&all)]);
    let s = Spec { title: tr("Ready to hunt!"), lead, steps, ok: tr("Done"), hero: true, ..Default::default() };
    open_dialog(app, ui, Dlg::Close, s);
}

/// Where the mod's files are in a place.
fn mod_dir(app: &App, p: &Place) -> PathBuf {
    let mod_folder = app.manifest.as_ref().map_or(MOD_FOLDER, |m| &m.mod_folder);
    p.record_path(mod_folder).parent().map_or_else(|| p.root.clone(), Path::to_path_buf)
}

fn remove_dialog(app: &mut App, ui: &AppWindow, i: usize) {
    let Some(p) = app.places.get(i).cloned() else { return };
    let mut what = mod_dir(app, &p).display().to_string();
    if p.kind == places::Kind::SdCard {
        what += &tr(" (only the mod's own files: other mods stay)");
    }
    let mut secs = vec![(sec(3, 0, tr("Deleted"), vec![what], String::new()), None)];
    if !app.saves[i].is_empty() {
        let l = tr(
            "It is plain MHGU already. What the mod added waits in its own save files (mhgu_de_1.bin …) for a reinstall.",
        );
        secs.push((sec(5, 3, tr("The save stays playable"), vec![l], String::new()), None));
    }
    let run = running(app, i);
    if run {
        secs.push((sec(1, 2, trf("{} is running", &[&p.name]), vec![tr("Close it first.")], String::new()), None));
    }
    let title = trf("Remove the mod from {}?", &[&p.full_name()]);
    let s = Spec { title, secs, ok: tr("Remove"), ok_disabled: run, cancel: tr("Cancel"), ..Default::default() };
    open_dialog(app, ui, Dlg::Remove(i), s);
}

fn fail_dialog(app: &mut App, ui: &AppWindow, what: &str, e: &str, reached: bool) {
    app.last_error = format!("{what}: {e}");
    let text = if reached {
        tr(
            "The places done before are installed; the one it stopped in keeps its old files. Try again later, or report it.",
        )
    } else {
        tr("Nothing was changed: no place had been reached yet. Try again later, or report it.")
    };
    let s = Spec {
        title: tr("The install failed"),
        secs: vec![(sec(4, 4, what.to_string(), vec![e.to_string()], String::new()), None)],
        text,
        details: report::scrub(&app.last_error),
        report: true,
        ok: tr("Close"),
        ..Default::default()
    };
    open_dialog(app, ui, Dlg::Close, s);
}

fn open_settings(app: &mut App, ui: &AppWindow) {
    ui.set_version(mhgu_de_core::VERSION.into());
    ui.set_set_prereleases(app.settings.prereleases);
    ui.set_set_check_updates(app.settings.check_updates);
    let mut langs = vec![tr("System language")];
    langs.extend(i18n::LANGS.iter().map(|(_, n)| n.to_string()));
    ui.set_languages(strings(langs));
    ui.set_language_index(if app.settings.language.is_empty() {
        0
    } else {
        i18n::index_of(&app.settings.language) as i32 + 1
    });
    let scales = SCALES.iter().map(|&s| if s == 100 { tr("100 % (the system's)") } else { format!("{s} %") }).collect();
    ui.set_scales(strings(scales));
    ui.set_scale_index(SCALES.iter().position(|&s| s == app.settings.ui_scale).unwrap_or(1) as i32);
    app.dlg = Dlg::Close;
    ui.set_dialog(2);
}

// ------------------------------------------------------------------------------------------ jobs

fn new_busy(job: Job, places: Vec<usize>, stage: Stage, total: u64, first: bool) -> Busy {
    Busy {
        job,
        places,
        k: 0,
        stage,
        frac: 0.0,
        bytes: 0,
        total,
        started: Instant::now(),
        skip_download: stage != Stage::Download,
        save: (0, 0, String::new()),
        bad: HashMap::new(),
        first,
    }
}

/// A progress callback that reaches the window at most once per 1/200 of the way: `f` gets the share done.
fn throttled(f: impl Fn(f32)) -> impl Fn(u64, u64) {
    let last = AtomicU32::new(u32::MAX);
    move |done, total| {
        let share = if total > 0 { done as f32 / total as f32 } else { 0.0 };
        let step = (share * 200.0) as u32;
        if last.swap(step, Ordering::Relaxed) != step {
            f(share);
        }
    }
}

/// Install the release into the acting places, or with `remove` take the mod out of that place.
fn start_install(app: &mut App, ui: &AppWindow, remove: Option<usize>) {
    let (Some(m), Some(rel)) = (app.manifest.clone(), app.release.clone()) else { return };
    let list = match remove {
        Some(i) => vec![i],
        None => acting(app),
    };
    if app.busy.is_some() || list.is_empty() || list.iter().any(|&i| running(app, i)) {
        return;
    }
    let wanted = m.whole(app.settings.hd_textures);
    // planned again: the files may have changed since the window last looked
    let jobs: Vec<(Place, State, PlacePlan)> = list
        .iter()
        .map(|&i| {
            let p = app.places[i].clone();
            let damaged = app.damaged.get(&p.id()).map(|d| d.0.clone()).unwrap_or_default();
            let (s, plan) = apply::plan_for(&p, &m, &wanted, remove.is_some(), &damaged);
            (p, s, plan)
        })
        .collect();
    let save_list: Vec<(String, Found)> = if remove.is_some() {
        vec![]
    } else {
        save_jobs(app, &list)
            .into_iter()
            .map(|(i, f)| (format!("{} · {}", app.places[i].full_name(), f.label), f))
            .collect()
    };
    let need: BTreeSet<String> = jobs.iter().flat_map(|(_, _, p)| p.from_zip.iter().cloned()).collect();
    let zips = apply::zips_for(&m, &need, &settings::cache_dir());
    let total = zips.iter().map(|z| z.size).sum();
    let skip = zips.iter().all(|z| apply::cached(&m, z, &settings::cache_dir()));
    let first = remove.is_none() && list.iter().any(|&i| matches!(act(app, i), Act::Install | Act::Replace));
    let job = if remove.is_some() { Job::Remove } else { Job::Install };
    app.busy = Some(new_busy(job, list, if skip { Stage::Install } else { Stage::Download }, total, first));
    app.info = None;
    app.cancel.store(false, Ordering::Relaxed);
    close_dialog(app, ui);
    refresh(app, ui);
    let (src, cancel) = (app.source.clone(), app.cancel.clone());
    std::thread::spawn(move || {
        let reached = AtomicBool::new(false);
        let res = (|| -> Result<(usize, Vec<String>), (String, String)> {
            // the window hears of it once per 1/200 of the download
            let step = throttled(|f| {
                let all = (f as f64 * total as f64) as u64;
                later(move |app, ui| {
                    if let Some(b) = &mut app.busy {
                        b.bytes = all;
                    }
                    footer(app, ui);
                });
            });
            let zip = if zips.is_empty() {
                None
            } else {
                let z =
                    apply::fetch(&src, &rel, &m, &zips, &settings::cache_dir(), &|done, _| step(done, total), &cancel);
                Some(z.map_err(|e| (trf("Downloading release {}", &[&m.release]), e))?)
            };
            for (k, (place, state, plan)) in jobs.iter().enumerate() {
                later(move |app, ui| {
                    if let Some(b) = &mut app.busy {
                        (b.stage, b.k, b.frac) = (Stage::Install, k, 0.0);
                    }
                    refresh(app, ui);
                });
                reached.store(true, Ordering::Relaxed);
                let step = throttled(|f| {
                    later(move |app, ui| {
                        if let Some(b) = &mut app.busy {
                            b.frac = f;
                        }
                        refresh(app, ui);
                    })
                });
                apply::install(place, &m, state, plan, zip.as_deref(), &|_, d, t| step(d, t), &cancel)
                    .map_err(|e| (trf("Installing into {}", &[&place.full_name()]), e))?;
            }
            // the zips of other releases are not needed any more
            apply::prune_cache(&settings::cache_dir(), &m.release);
            // the saves, once the files of their release are in place; one failing does not stop the others
            let steps = saves::steps(&m).unwrap_or_default();
            let fmt = saves::format(&m);
            let (mut updated, mut errors) = (0, vec![]);
            let n = save_list.len();
            for (k, (label, f)) in save_list.iter().enumerate() {
                let l = label.clone();
                later(move |app, ui| {
                    if let Some(b) = &mut app.busy {
                        (b.stage, b.save) = (Stage::Saves, (k, n, l));
                    }
                    footer(app, ui);
                });
                match saves::apply(f, &steps, None, &saves::backup_dir(), &m.release, fmt.as_deref()) {
                    Ok(_) => updated += 1,
                    Err(e) => errors.push(trf("{}: {}", &[label, &e])),
                }
            }
            Ok((updated, errors))
        })();
        let reached = reached.load(Ordering::Relaxed);
        later(move |app, ui| finished(app, ui, res, reached));
    });
}

fn finished(app: &mut App, ui: &AppWindow, res: Result<(usize, Vec<String>), (String, String)>, reached: bool) {
    let Some(b) = app.busy.take() else { return };
    if app.quit_when_done {
        let _ = slint::quit_event_loop();
        return;
    }
    // (shown name, kind, emulator name, id): the places are read again below
    let done: Vec<(String, places::Kind, String, String)> = b
        .places
        .iter()
        .map(|&i| {
            let p = &app.places[i];
            (p.full_name(), p.kind, p.name.clone(), p.id())
        })
        .collect();
    let shown: Vec<String> = done.iter().map(|d| d.0.clone()).collect();
    match res {
        Ok((updated, errors)) => {
            app.warned_blocked = false;
            app.notice_dismissed = true;
            for d in &done {
                app.damaged.remove(&d.3);
            }
            let v = app.manifest.as_ref().map_or_else(String::new, |m| m.release.clone());
            if b.job == Job::Remove {
                app.settings.ticked.retain(|t| !done.iter().any(|d| d.3 == *t));
                let _ = settings::save(&app.settings);
                app.info = Some(Info {
                    tone: 1,
                    title: trf("Removed from {}.", &[&names(&shown)]),
                    text: tr("It is unticked, so the next install leaves it alone."),
                    action: None,
                });
            } else if !errors.is_empty() {
                let text = format!(
                    "{} · {}",
                    errors.join(" · "),
                    tr("The mod is installed; these saves were left as they were.")
                );
                app.info = Some(Info {
                    tone: 2,
                    title: tr("Some saves could not be updated."),
                    text,
                    action: Some((tr("Open backups"), Do::Backups)),
                });
            } else if !b.first {
                // a repair finds its zips in the cache and touches no save; so does taking the HD textures out
                let hd = b.places.iter().any(|&i| matches!(act(app, i), Act::Hd(_)));
                let repaired = b.skip_download && updated == 0 && !hd;
                let title = if repaired { tr("Repaired.") } else { trf("Updated to {}.", &[&v]) };
                let saves = if updated > 0 {
                    format!(
                        " · {}",
                        trn("{} save updated, the backup kept", "{} saves updated, the backup kept", updated)
                    )
                } else {
                    String::new()
                };
                let action = (updated > 0).then(|| (tr("Open backups"), Do::Backups));
                app.info = Some(Info { tone: 1, title, text: format!("{}{saves}.", names(&shown)), action });
            }
            reread_places(app);
            if b.job == Job::Install && b.first && errors.is_empty() {
                let list: Vec<(String, places::Kind, String)> =
                    done.iter().map(|d| (d.0.clone(), d.1, d.2.clone())).collect();
                ready_dialog(app, ui, &list);
            }
        }
        Err((what, e)) => {
            reread_places(app);
            if e == tr("Cancelled") {
                let text = if reached {
                    tr("The places not reached yet are unchanged; the one being installed keeps its old files.")
                } else {
                    tr("Nothing was changed.")
                };
                app.info = Some(Info { tone: 0, title: tr("Cancelled."), text, action: None });
            } else {
                fail_dialog(app, ui, &what, &e, reached);
            }
        }
    }
    refresh_all(app, ui);
}

fn start_verify(app: &mut App, ui: &AppWindow, list: Vec<usize>) {
    let mod_folder = app.manifest.as_ref().map_or(MOD_FOLDER, |m| &m.mod_folder).to_string();
    let jobs: Vec<(usize, Place, Record)> =
        list.iter().filter_map(|&i| record_of(app, i).map(|r| (i, app.places[i].clone(), r.clone()))).collect();
    if jobs.is_empty() {
        return;
    }
    app.busy = Some(new_busy(Job::Verify, jobs.iter().map(|j| j.0).collect(), Stage::Install, 0, false));
    app.info = None;
    app.cancel.store(false, Ordering::Relaxed);
    refresh(app, ui);
    let cancel = app.cancel.clone();
    std::thread::spawn(move || {
        let mut out = vec![];
        for (k, (i, place, r)) in jobs.into_iter().enumerate() {
            later(move |app, ui| {
                if let Some(b) = &mut app.busy {
                    (b.k, b.frac) = (k, 0.0);
                }
                refresh(app, ui);
            });
            let step = throttled(|f| {
                later(move |app, ui| {
                    if let Some(b) = &mut app.busy {
                        b.frac = f;
                    }
                    refresh(app, ui);
                })
            });
            match apply::verify(&place, &mod_folder, &r, &step, &cancel) {
                Ok(bad) => {
                    let n: usize = bad.values().sum();
                    later(move |app, _| {
                        if let Some(b) = &mut app.busy {
                            b.bad.insert(i, n);
                        }
                    });
                    out.push((place.id(), place.full_name(), bad));
                }
                Err(e) => {
                    later(move |app, ui| verified(app, ui, Err(e)));
                    return;
                }
            }
        }
        later(move |app, ui| verified(app, ui, Ok(out)));
    });
}

/// Per place checked: its id, its name, its damaged files per package.
type Verified = Vec<(String, String, BTreeMap<String, usize>)>;

fn verified(app: &mut App, ui: &AppWindow, res: Result<Verified, String>) {
    app.busy = None;
    if app.quit_when_done {
        let _ = slint::quit_event_loop();
        return;
    }
    match res {
        Ok(list) => {
            for (id, _, bad) in &list {
                if bad.is_empty() {
                    app.damaged.remove(id);
                } else {
                    app.damaged.insert(id.clone(), (bad.keys().cloned().collect(), bad.values().sum()));
                }
            }
            let bad: Vec<String> = list
                .iter()
                .filter(|(_, _, b)| !b.is_empty())
                .map(|(_, n, b)| {
                    let k: usize = b.values().sum();
                    trf("{}: {}", &[n, &trn("{} file damaged or missing.", "{} files damaged or missing.", k)])
                })
                .collect();
            app.info = Some(if bad.is_empty() {
                let shown: Vec<String> = list.iter().map(|x| x.1.clone()).collect();
                Info {
                    tone: 1,
                    title: tr("All files are intact."),
                    text: trf("{}: checked against the install record.", &[&names(&shown)]),
                    action: None,
                }
            } else {
                let (text, action) = match &app.manifest {
                    Some(m) if !too_new(app) => {
                        (trf("Repair puts them back from release {}.", &[&m.release]), Some((tr("Repair"), Do::Repair)))
                    }
                    _ => (tr("Repair needs the release: try again once online."), None),
                };
                Info { tone: 2, title: bad.join(" "), text, action }
            });
        }
        Err(e) if e == tr("Cancelled") => {
            app.info = Some(Info { tone: 0, title: tr("Cancelled."), text: tr("Nothing was changed."), action: None })
        }
        Err(e) => {
            app.last_error = trf("Verifying: {}", &[&e]);
            app.info = Some(Info { tone: 3, title: tr("The files could not be verified."), text: e, action: None });
        }
    }
    replan(app);
    refresh(app, ui);
}

fn update_now(app: &mut App, ui: &AppWindow) {
    let Some(u) = app.update.clone() else { return };
    if app.updating.is_some() {
        return;
    }
    let Some(old) = selfupdate::target() else {
        app.info = Some(Info {
            tone: 0,
            title: tr("This copy cannot replace itself."),
            text: tr("Download the new installer from its release page."),
            action: None,
        });
        open_url(&u.release.page);
        refresh(app, ui);
        return;
    };
    app.updating = Some(0.0);
    refresh(app, ui);
    let (src, cancel) = (app.installer_source.clone(), app.cancel.clone());
    std::thread::spawn(move || {
        let step = throttled(|f| {
            later(move |app, ui| {
                app.updating = Some(f);
                refresh(app, ui);
            })
        });
        let r = selfupdate::install(&src, &u, &old, &step, &cancel);
        let ver = u.version.to_string();
        later(move |app, ui| {
            app.updating = None;
            match r {
                Ok(done) => {
                    app.settings.update_leftover = done.aside.clone();
                    let _ = settings::save(&app.settings);
                    // the menu entry names the new file before this one quits
                    desktop::moved(&old, &done.file, &ver);
                    if selfupdate::restart(&done.file).is_ok() {
                        app.updating = Some(1.0);
                        refresh(app, ui);
                        let _ = slint::quit_event_loop();
                        return;
                    }
                    app.info = Some(Info {
                        tone: 1,
                        title: trf("Installer {} is installed.", &[&ver]),
                        text: trf("Start {}", &[&done.file.display()]),
                        action: None,
                    });
                }
                Err(e) => {
                    app.last_error = trf("Updating the installer: {}", &[&e]);
                    app.info =
                        Some(Info { tone: 3, title: tr("The installer could not be updated."), text: e, action: None });
                }
            }
            refresh(app, ui);
        });
    });
}

fn look_again(app: &mut App, ui: &AppWindow) {
    if app.busy.is_some() || app.looking {
        return;
    }
    app.looking = true;
    refresh(app, ui);
    let (custom, m) = (app.settings.custom.clone(), app.manifest.clone());
    std::thread::spawn(move || {
        let s = scan(&custom, m.as_ref());
        later(move |app, ui| {
            app.looking = false;
            take_scan(app, s);
            refresh_all(app, ui);
        });
    });
}

fn add_folder(app: &mut App, ui: &AppWindow) {
    let Some(dir) = rfd::FileDialog::new().set_title(tr("Where to install")).pick_folder() else { return };
    let c = places::folder_place(&dir);
    if !app.settings.custom.contains(&c) {
        app.settings.custom.push(c.clone());
    }
    let id = Place { kind: c.kind, name: String::new(), chip: String::new(), root: c.path.clone(), custom: true }.id();
    if !app.settings.ticked.contains(&id) {
        app.settings.ticked.push(id);
    }
    let _ = settings::save(&app.settings);
    reread_places(app);
    refresh_all(app, ui);
}

/// Which emulators run, on a worker: listing the processes takes a moment.
fn watch_running() {
    std::thread::spawn(|| {
        let r = places::running_emulators();
        later(move |app, ui| {
            if app.running != r {
                app.running = r;
                refresh(app, ui);
            }
        });
    });
}

// ------------------------------------------------------------------------------------------ report a problem

/// The places a game problem can come from: those holding the mod.
fn report_places(app: &App) -> Vec<usize> {
    (0..app.places.len())
        .filter(|&i| app.places[i].found() && matches!(app.states[i], State::Recorded(_) | State::HandInstalled))
        .collect()
}

/// What the report sends besides the player's words, in English (the maintainer reads it), the user name left out.
fn report_details(app: &App) -> String {
    let mut lines = vec![format!("Installer {} · {}", mhgu_de_core::VERSION, report::system())];
    lines.push(match &app.manifest {
        Some(m) => format!("Release {} ({})", m.release, if m.prerelease { "pre-release" } else { "Latest" }),
        None => "Release unknown (offline)".to_string(),
    });
    for i in (0..app.places.len()).filter(|&i| app.places[i].found()) {
        let p = &app.places[i];
        let held = match &app.states[i] {
            State::Recorded(r) => match app.damaged.get(&p.id()) {
                Some((_, n)) => format!("{}, {n} files damaged", r.release),
                None => r.release.clone(),
            },
            State::HandInstalled => "copied by hand".into(),
            State::Unreadable(_) => "unreadable install record".into(),
            State::Empty => "not installed".into(),
        };
        let tick = if ticked(app, i) { "" } else { ", not ticked" };
        lines.push(format!("{} · {} · {held}{tick}", p.full_name(), p.root.display()));
    }
    if !app.last_error.is_empty() {
        lines.push(format!("Last problem: {}", app.last_error));
    }
    report::scrub(&lines.join("\n"))
}

/// The indices of the form's fields the dialog shows: all but the details field, which the window fills.
fn shown_fields(app: &App) -> Vec<usize> {
    let Some(form) = &app.report.form else { return vec![] };
    let skip = form.details_field();
    (0..form.fields.len()).filter(|k| Some(*k) != skip).collect()
}

fn report_fields(app: &App) -> Vec<Field> {
    let Some(form) = &app.report.form else { return vec![] };
    shown_fields(app)
        .into_iter()
        .map(|k| {
            let f = &form.fields[k];
            Field {
                kind: f.kind,
                label: f.label.clone().into(),
                description: f.description.clone().into(),
                placeholder: f.placeholder.clone().into(),
                options: strings(f.options.clone()),
                value: app.report.values[k].clone().into(),
                index: app.report.indices[k],
                required: f.required,
            }
        })
        .collect()
}

/// Fill what the window knows: the release and how it was installed, where the game runs. What it does not know
/// stays as the player set it.
fn report_prefill(app: &mut App) {
    let Some(form) = app.report.form.clone() else { return };
    let place = if app.report.game { report_places(app).get(app.report.place).copied() } else { None };
    // a hand-copied install's release is the player's to say
    let (release, by_hand) = match place.map(|i| &app.states[i]) {
        Some(State::Recorded(r)) => (Some(r.release.clone()), false),
        Some(State::HandInstalled) => (None, true),
        _ => (app.manifest.as_ref().map(|m| m.release.clone()), false),
    };
    if let Some(k) = form.dropdown("release")
        && let Some(o) = release.and_then(|r| form.fields[k].options.iter().position(|o| *o == r))
    {
        app.report.indices[k] = o as i32;
    }
    if let Some(k) = form.dropdown("install")
        && let Some(o) = report::install_option(&form.fields[k].options, by_hand)
    {
        app.report.indices[k] = o as i32;
    }
    if let (Some(k), Some(i)) = (form.dropdown("platform"), place)
        && let Some(o) = report::platform_option(&form.fields[k].options, &app.places[i])
    {
        app.report.indices[k] = o as i32;
    }
}

/// Take `form`, keeping what the player wrote in the fields it shares with the previous one.
fn report_take_form(app: &mut App, form: report::Form) {
    let old = app.report.form.take();
    let mut values = vec![String::new(); form.fields.len()];
    let mut indices = vec![-1; form.fields.len()];
    if let Some(old) = &old {
        for (k, f) in form.fields.iter().enumerate() {
            if let Some(j) = old.fields.iter().position(|o| o.id == f.id && o.kind == f.kind) {
                values[k] = app.report.values[j].clone();
                indices[k] = if f.options == old.fields[j].options { app.report.indices[j] } else { -1 };
            }
        }
    }
    app.report.form = Some(form);
    app.report.values = values;
    app.report.indices = indices;
    report_prefill(app);
}

fn report_ready(app: &App) -> bool {
    let Some(form) = &app.report.form else { return false };
    shown_fields(app).into_iter().filter(|&k| form.fields[k].required).all(|k| {
        if form.fields[k].kind == 3 { app.report.indices[k] >= 0 } else { !app.report.values[k].trim().is_empty() }
    })
}

fn report_log(app: &App) -> Option<PathBuf> {
    let i = *report_places(app).get(app.report.place)?;
    app.places[i].newest_log()
}

fn refresh_report(app: &App, ui: &AppWindow) {
    let rp = report_places(app);
    ui.set_report_game(app.report.game);
    ui.set_report_places(strings(rp.iter().map(|&i| app.places[i].full_name()).collect()));
    ui.set_report_place_index(app.report.place as i32);
    let log = report_log(app).map(|log| {
        let size = std::fs::metadata(&log).map_or(0, |m| m.len());
        trf(
            "{} · {}. It shows what the mod did just before the problem.",
            &[&report::scrub(&log.display().to_string()), &human(size)],
        )
    });
    ui.set_report_log(log.unwrap_or_default().into());
    let sd = rp.get(app.report.place).is_some_and(|&i| app.places[i].kind == places::Kind::SdCard);
    let no_log = if sd { tr("A Switch keeps no log the installer can read.") } else { tr("No game log here.") };
    ui.set_report_no_log(no_log.into());
    ui.set_report_log_on(app.report.log_on);
    let note =
        app.report.form.as_ref().map_or_else(String::new, |f| f.notes.join("\n").replace("**", "").replace('`', ""));
    ui.set_report_note(note.into());
    ui.set_report_fields(model(report_fields(app)));
    ui.set_report_ready(report_ready(app));
    ui.set_report_details(report_details(app).into());
}

/// The report dialog; `game`: which kind (else the game's when the mod is installed somewhere). The form is read
/// from GitHub meanwhile, in case it changed.
fn open_report(app: &mut App, ui: &AppWindow, game: Option<bool>, show_details: bool) {
    let rp = report_places(app);
    app.report.game = game.unwrap_or(!rp.is_empty());
    if app.report.place >= rp.len() {
        app.report.place = 0;
    }
    app.report.log_on = true;
    if app.report.form.is_none() {
        report_take_form(app, report::built_in());
    }
    report_prefill(app);
    refresh_report(app, ui);
    ui.set_report_show(show_details);
    ui.set_dialog(3);
    std::thread::spawn(|| {
        if let Some(form) = report::fetch() {
            later(move |app, ui| {
                if app.report.form.as_ref() != Some(&form) {
                    report_take_form(app, form);
                    if ui.get_dialog() == 3 {
                        refresh_report(app, ui);
                    }
                }
            });
        }
    });
}

fn send_report(app: &mut App, ui: &AppWindow) {
    let Some(form) = app.report.form.clone() else { return };
    let zip = if app.report.game && app.report.log_on { report_log(app).map(|l| report::zip_log(&l)) } else { None };
    let details = form.details_field();
    let values: Vec<(String, String)> = form
        .fields
        .iter()
        .enumerate()
        .map(|(k, f)| {
            let v = if Some(k) == details {
                report_details(app)
            } else if f.kind == 3 {
                usize::try_from(app.report.indices[k]).ok().and_then(|o| f.options.get(o)).cloned().unwrap_or_default()
            } else {
                app.report.values[k].clone()
            };
            (f.id.clone(), v)
        })
        .collect();
    open_url(&report::issue_url(&values));
    // the words went with the issue: the next report starts empty
    for (k, f) in form.fields.iter().enumerate() {
        if f.kind == 2 {
            app.report.values[k].clear();
        }
    }
    app.info = Some(match zip {
        Some(Ok(z)) => {
            let name = z.file_name().unwrap_or_default().to_string_lossy().into_owned();
            Info {
                tone: 1,
                title: tr("GitHub is open in the browser."),
                text: trf("Drag {} into the issue: it holds the game's log.", &[&name]),
                action: Some((tr("Show the file"), Do::Show(z))),
            }
        }
        Some(Err(e)) => Info {
            tone: 2,
            title: tr("GitHub is open in the browser."),
            text: trf("The log could not be zipped ({}): attach it by hand.", &[&e]),
            action: None,
        },
        None => Info {
            tone: 1,
            title: tr("GitHub is open in the browser."),
            text: tr("Your words and the details are already in the new issue."),
            action: None,
        },
    });
    ui.set_dialog(0);
    refresh(app, ui);
}

// ------------------------------------------------------------------------------------------ start

fn main() {
    let mut s = settings::load();
    if let Some(p) = s.update_leftover.clone()
        && selfupdate::cleanup(&p)
    {
        s.update_leftover = None;
        let _ = settings::save(&s);
    }
    if std::env::args().any(|a| a == "--version") {
        println!("{}", mhgu_de_core::VERSION);
        return;
    }
    // the bundled fonts when the system has none (src/fonts.rs): before the window and any thread
    #[cfg(target_os = "linux")]
    fonts::fallback(i18n::LANGS[i18n::index_of(&s.language)].0);
    // the system's menu: the AppImage's desktop entry, the .exe's Start Menu shortcut (CI's Windows job checks it)
    desktop::install();
    // Wayland app id / X11 class, the entry's StartupWMClass: the desktop matches the window to its icon. Before
    // any window.
    #[cfg(all(unix, not(target_os = "macos")))]
    let _ = slint::set_xdg_app_id(desktop::NAME);
    // the window fits a small screen (src/fit.rs). Where winit cannot start, AppWindow::new() below says why
    let _ = slint::BackendSelector::new().with_winit_custom_application_handler(fit::Fit).select();
    let ui = AppWindow::new().expect("the window opens");
    i18n::set(i18n::index_of(&s.language));
    fit::set_scale(s.ui_scale);
    // CI (.github/workflows/installer.yml): the window opens, then closes by itself (--smoke); MHGU_DE_SNAPSHOT=<png>
    // also draws it into that file first (a crash, a hang or no picture fails the job)
    let snapshot = std::env::var_os("MHGU_DE_SNAPSHOT").filter(|v| !v.is_empty());
    if snapshot.is_some() || std::env::args().any(|a| a == "--smoke") {
        let weak = ui.as_weak();
        slint::Timer::single_shot(std::time::Duration::from_secs(3), move || {
            if let (Some(path), Some(ui)) = (&snapshot, weak.upgrade())
                && let Ok(px) = ui.window().take_snapshot()
            {
                let _ =
                    image::save_buffer(path, px.as_bytes(), px.width(), px.height(), image::ExtendedColorType::Rgba8);
            }
            let _ = slint::quit_event_loop();
        });
    }
    UI.with_borrow_mut(|w| *w = Some(ui.as_weak()));
    STATE.with_borrow_mut(|st| {
        *st = Some(App {
            settings: s,
            source: Source::mods(),
            installer_source: Source::installer(),
            places: vec![],
            states: vec![],
            saves: vec![],
            planned: vec![],
            start: HashMap::new(),
            damaged: HashMap::new(),
            running: vec![],
            installer_releases: vec![],
            releases: vec![],
            release: None,
            manifest: None,
            icons: HashMap::new(),
            load: Load::Loading,
            update: None,
            updating: None,
            update_dismissed: false,
            notice_dismissed: false,
            info: None,
            dlg: Dlg::Close,
            dlg_links: vec![],
            warned_blocked: false,
            busy: None,
            cancel: Arc::new(AtomicBool::new(false)),
            quit_when_done: false,
            looking: false,
            last_error: String::new(),
            report: ReportState::default(),
        })
    });
    with(|app, ui| {
        reread_places(app);
        // first start: tick every emulator found (not SD cards, not folders)
        if app.settings.ticked.is_empty() {
            app.settings.ticked = app
                .places
                .iter()
                .filter(|p| matches!(p.kind, places::Kind::Ryujinx | places::Kind::Yuzu | places::Kind::Recomp))
                .map(Place::id)
                .collect();
        }
        start_loading(app, ui)
    });
    watch_running();
    let watch = slint::Timer::default();
    watch.start(slint::TimerMode::Repeated, std::time::Duration::from_secs(2), watch_running);

    ui.on_toggle_place(|i| {
        with(|app, ui| {
            let Some(p) = app.places.get(i as usize) else { return };
            if app.busy.is_some() || !p.found() {
                return;
            }
            let id = p.id();
            if let Some(k) = app.settings.ticked.iter().position(|t| *t == id) {
                app.settings.ticked.remove(k);
            } else {
                app.settings.ticked.push(id);
            }
            app.warned_blocked = false;
            let _ = settings::save(&app.settings);
            // what is new counts from the ticked places
            refresh_all(app, ui);
        });
    });
    ui.on_toggle_hd(|| {
        with(|app, ui| {
            app.settings.hd_textures = !app.settings.hd_textures;
            app.warned_blocked = false;
            let _ = settings::save(&app.settings);
            replan(app);
            refresh(app, ui);
        });
    });
    ui.on_verify_place(|i| {
        with(|app, ui| {
            if app.busy.is_none() && verifiable(app, i as usize) {
                start_verify(app, ui, vec![i as usize]);
            }
        });
    });
    ui.on_open_place(|i| {
        with(|app, _| {
            let Some(p) = app.places.get(i as usize) else { return };
            let dir = if matches!(app.states[i as usize], State::Empty) { p.root.clone() } else { mod_dir(app, p) };
            open_url(&dir.display().to_string());
        });
    });
    ui.on_remove_place(|i| {
        with(|app, ui| remove_dialog(app, ui, i as usize));
    });
    ui.on_forget_place(|i| {
        with(|app, ui| {
            let Some(p) = app.places.get(i as usize).cloned() else { return };
            app.settings.custom.retain(|c| !(c.kind == p.kind && c.path == p.root));
            app.settings.ticked.retain(|t| *t != p.id());
            let _ = settings::save(&app.settings);
            reread_places(app);
            refresh_all(app, ui);
        });
    });
    ui.on_add_folder(|| {
        with(add_folder);
    });
    ui.on_look_again(|| {
        with(look_again);
    });
    ui.on_open_report(|| {
        with(|app, ui| open_report(app, ui, None, false));
    });
    ui.on_open_settings(|| {
        with(open_settings);
    });
    ui.on_act(|| {
        with(go);
    });
    ui.on_cancel(|| {
        with(|app, _| app.cancel.store(true, Ordering::Relaxed));
    });
    ui.on_info_action(|id| {
        with(|app, ui| match id.as_str() {
            "update" => update_now(app, ui),
            "installer-page" => open_url(&format!("https://github.com/{}/releases", mhgu_de_core::REPO)),
            "retry" => start_loading(app, ui),
            "info" => match app.info.as_ref().and_then(|i| i.action.clone()).map(|a| a.1) {
                Some(Do::Repair) => {
                    app.info = None;
                    go(app, ui);
                    refresh(app, ui);
                }
                Some(Do::Backups) => open_backups(),
                Some(Do::Show(f)) => show_file(&f),
                None => {}
            },
            _ => {}
        });
    });
    ui.on_info_close(|id| {
        with(|app, ui| {
            match id.as_str() {
                "update" => app.update_dismissed = true,
                "notice" => app.notice_dismissed = true,
                _ => app.info = None,
            }
            refresh(app, ui);
        });
    });
    ui.on_notes_page_open(|| {
        with(|app, _| {
            if let Some(r) = &app.release {
                open_url(&r.page);
            }
        });
    });
    ui.on_dialog_ok(|| {
        with(|app, ui| match app.dlg {
            Dlg::Confirm => start_install(app, ui, None),
            Dlg::Remove(i) => start_install(app, ui, Some(i)),
            Dlg::Pre => {
                app.settings.prereleases = true;
                let _ = settings::save(&app.settings);
                open_settings(app, ui);
                start_loading(app, ui);
            }
            Dlg::Close => close_dialog(app, ui),
        });
    });
    ui.on_dialog_cancel(|| {
        with(|app, ui| {
            if app.dlg == Dlg::Pre {
                open_settings(app, ui);
            } else {
                close_dialog(app, ui);
            }
        });
    });
    ui.on_dialog_link(|i| {
        with(|app, _| {
            if let Some(Some(Do::Backups)) = app.dlg_links.get(i as usize) {
                open_backups();
            }
        });
    });
    ui.on_report_from_dialog(|| {
        with(|app, ui| open_report(app, ui, Some(false), true));
    });
    ui.on_toggle_prereleases(|| {
        with(|app, ui| {
            if app.settings.prereleases {
                app.settings.prereleases = false;
                let _ = settings::save(&app.settings);
                ui.set_set_prereleases(false);
                start_loading(app, ui);
                return;
            }
            let l = tr("Pre-releases are test builds of the next release. They may contain bugs, and they can change the save in ways a later release does not: use them at your own discretion.");
            let s = Spec {
                title: tr("Offer pre-releases?"),
                secs: vec![(sec(1, 2, tr("Test builds"), vec![l], String::new()), None)],
                text: tr("While this is on, the installer installs the newest pre-release when there is one."),
                ok: tr("Offer pre-releases"),
                cancel: tr("Cancel"),
                ..Default::default()
            };
            open_dialog(app, ui, Dlg::Pre, s);
        });
    });
    ui.on_toggle_check_updates(|| {
        with(|app, ui| {
            app.settings.check_updates = !app.settings.check_updates;
            app.update = if app.settings.check_updates || too_new(app) {
                selfupdate::available(&app.installer_releases, mhgu_de_core::VERSION)
            } else {
                None
            };
            let _ = settings::save(&app.settings);
            ui.set_set_check_updates(app.settings.check_updates);
            refresh(app, ui);
        });
    });
    ui.on_set_language(|i| {
        with(|app, ui| {
            app.settings.language = if i <= 0 {
                String::new()
            } else {
                i18n::LANGS[(i as usize - 1).min(i18n::LANGS.len() - 1)].0.to_string()
            };
            let _ = settings::save(&app.settings);
            i18n::set(i18n::index_of(&app.settings.language));
            open_settings(app, ui);
            refresh_all(app, ui);
        });
    });
    ui.on_set_scale(|i| {
        with(|app, ui| {
            app.settings.ui_scale = SCALES.get(i as usize).copied().unwrap_or(100);
            let _ = settings::save(&app.settings);
            fit::set_scale(app.settings.ui_scale);
            fit::show_scale(ui);
        });
    });
    ui.on_open_backups(open_backups);
    ui.on_open_source(|| open_url(&format!("https://github.com/{}", mhgu_de_core::REPO)));
    ui.on_open_licenses(open_licenses);
    ui.on_open_discord(|| open_url("https://discord.gg/9J4H4x8Fzc"));
    ui.on_report_kind(|game| {
        with(|app, ui| {
            app.report.game = game;
            report_prefill(app);
            refresh_report(app, ui);
        });
    });
    ui.on_report_place(|i| {
        with(|app, ui| {
            app.report.place = i.max(0) as usize;
            report_prefill(app);
            refresh_report(app, ui);
        });
    });
    ui.on_report_toggle_log(|| {
        with(|app, ui| {
            app.report.log_on = !app.report.log_on;
            ui.set_report_log_on(app.report.log_on);
        });
    });
    // the text stays in its field: the fields' model is not set again while the player types
    ui.on_report_text(|i, t| {
        with(|app, ui| {
            if let Some(&k) = shown_fields(app).get(i as usize) {
                app.report.values[k] = t.to_string();
                ui.set_report_ready(report_ready(app));
            }
        });
    });
    ui.on_report_choice(|i, o| {
        with(|app, ui| {
            if let Some(&k) = shown_fields(app).get(i as usize) {
                app.report.indices[k] = o;
                ui.set_report_ready(report_ready(app));
            }
        });
    });
    ui.on_report_send(|| {
        with(send_report);
    });
    ui.window().on_close_requested(|| {
        let busy = with(|app, _| {
            if app.busy.is_some() || app.updating.is_some() {
                app.cancel.store(true, Ordering::Relaxed);
                app.quit_when_done = true;
                return true;
            }
            false
        });
        if busy == Some(true) {
            slint::CloseRequestResponse::KeepWindowShown
        } else {
            slint::CloseRequestResponse::HideWindow
        }
    });
    ui.run().expect("the event loop runs");
}
