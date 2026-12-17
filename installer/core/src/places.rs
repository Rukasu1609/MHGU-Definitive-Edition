//! Install places: Ryujinx, the yuzu family (yuzu, suyu, sudachi, citron, eden, torzu), MHGU PC Recomp, Atmosphère SD
//! cards and any folder. Each knows where the mod goes and where its install record is kept.
//!
//! - Ryujinx: `<data>/mods/contents/0100770008dd8000/MHGU Definitive Edition`, data = `<config>/Ryujinx` (Linux
//!   ~/.config, Windows %APPDATA%), its Flatpaks, or a folder picked by the player (a portable Ryujinx: its
//!   `portable/` folder).
//! - yuzu family: `<load>/0100770008DD8000/MHGU Definitive Edition`, load = `<data>/load` (Linux ~/.local/share/<name>,
//!   Windows %APPDATA%\<name>, Flatpaks `~/.var/app/*/data/<name>`, a portable one's `user/` folder) unless
//!   qt-config.ini names another load folder.
//! - MHGU PC Recomp: `<folder>/mods/MHGU Definitive Edition` (or $MHGU_MODS_DIR), folder = its player folder on Linux
//!   (~/.local/share/MHGURecomp: mods, saves, log.txt), else the folder of mhgurecomp picked by the player; a new mod
//!   folder loads, enabled, unless mods/load_order.txt marks it `# off:` (morerokk/MHGURecomp runtime/mods.c).
//! - Atmosphère SD card: `atmosphere/contents/0100770008DD8000/{exefs,romfs}`, the IPS in
//!   `atmosphere/exefs_patches/MHGU Definitive Edition/` (other mods share contents/<title>: only our files are
//!   touched).
//! - Folder: `<folder>/MHGU Definitive Edition`.
//!
//! Before 2.0.0 the mod was called MH4U Port: a v1.x release extracted by hand left a `MH4U Port` folder (SD card:
//! `romfs/nativeNX/mh4uport`, `exefs_patches/MH4U Port`). It counts as a hand install and goes with the next install
//! or removal (Place::legacy), or the emulator would load the module twice.

use crate::i18n::{tr, trf};
use serde::{Deserialize, Serialize};
use std::path::{Path, PathBuf};

pub const TITLE_ID: &str = "0100770008DD8000";
/// The mod's data folder (module/port.c DATA_DIR), below the mod folder.
pub const DATA_DIR: &str = "romfs/nativeNX/mhgu_de";
/// The mod folder of the releases before 2.0.0, and their data folder.
pub const LEGACY_FOLDER: &str = "MH4U Port";
pub const LEGACY_DATA_DIR: &str = "romfs/nativeNX/mh4uport";

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Kind {
    Ryujinx,
    Yuzu,
    Recomp,
    SdCard,
    Folder,
}

impl Kind {
    pub fn key(self) -> &'static str {
        match self {
            Kind::Ryujinx => "ryujinx",
            Kind::Yuzu => "yuzu",
            Kind::Recomp => "recomp",
            Kind::SdCard => "sdcard",
            Kind::Folder => "folder",
        }
    }

    pub fn from_key(k: &str) -> Option<Kind> {
        [Kind::Ryujinx, Kind::Yuzu, Kind::Recomp, Kind::SdCard, Kind::Folder].into_iter().find(|x| x.key() == k)
    }
}

/// A place the player added by hand (Settings, or the folder picker): kept in the settings.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Custom {
    pub kind: Kind,
    pub path: PathBuf,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Place {
    pub kind: Kind,
    /// Shown: "Ryujinx", "Eden", "SD card (E:\)"…
    pub name: String,
    /// What tells it from a place of the same name: "Flatpak", "Portable", "Folder" ("" for none).
    pub chip: String,
    /// Ryujinx / yuzu: the emulator's data folder; recomp: the folder of mhgurecomp; SD card: the card's root;
    /// folder: the folder that receives `MHGU Definitive Edition`.
    pub root: PathBuf,
    /// Added by the player (kept in the settings), not found by itself.
    pub custom: bool,
}

/// Where a place's files go.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Layout {
    /// Everything in one folder `<dir>/{exefs,romfs}`, swapped whole on install.
    ModFolder(PathBuf),
    /// Atmosphère: file by file in the card's shared folders.
    Atmosphere(PathBuf),
}

impl Place {
    pub fn id(&self) -> String {
        format!("{}:{}", self.kind.key(), self.root.display())
    }

    pub fn found(&self) -> bool {
        self.root.is_dir()
    }

    /// Its name with its chip, "Ryujinx (Flatpak)": where a line names it alone (save labels, reports).
    pub fn full_name(&self) -> String {
        if self.chip.is_empty() { self.name.clone() } else { format!("{} ({})", self.name, self.chip) }
    }

    /// Whether one of `running` (running_emulators) is this place's emulator; an SD card's or a folder's game does not
    /// run here.
    pub fn is_running(&self, running: &[String]) -> bool {
        let keys: Vec<&str> = match self.kind {
            Kind::Ryujinx => vec!["ryujinx", "ryubing"],
            Kind::Yuzu => {
                let fork: Vec<&str> =
                    YUZU_FORKS.iter().filter(|(_, n)| n.eq_ignore_ascii_case(&self.name)).map(|(k, _)| *k).collect();
                if fork.is_empty() { YUZU_FORKS.iter().map(|(k, _)| *k).collect() } else { fork }
            }
            Kind::Recomp => vec!["mhgurecomp"],
            Kind::SdCard | Kind::Folder => vec![],
        };
        running.iter().any(|r| keys.iter().any(|k| r.to_lowercase().starts_with(k)))
    }

    /// The emulator's newest log: Ryujinx `Logs/*.log`, the yuzu family's `log/*.txt`, the recomp's `log.txt`.
    pub fn newest_log(&self) -> Option<PathBuf> {
        let newest = |dir: PathBuf, ext: &str| {
            std::fs::read_dir(dir)
                .into_iter()
                .flatten()
                .flatten()
                .map(|e| e.path())
                .filter(|p| p.is_file() && p.extension().is_some_and(|x| x == ext))
                .max_by_key(|p| p.metadata().and_then(|m| m.modified()).ok())
        };
        match self.kind {
            Kind::Ryujinx => newest(self.root.join("Logs"), "log"),
            Kind::Yuzu => newest(self.root.join("log"), "txt"),
            Kind::Recomp => Some(self.root.join("log.txt")).filter(|p| p.is_file()),
            Kind::SdCard | Kind::Folder => None,
        }
    }

    /// The recomp's version from its last run (`log.txt`'s first line, "[time] MHGU Recomp 0.22.4"), when it is
    /// older than `RECOMP_MIN`; None for another kind, no log, or a version it cannot read.
    pub fn old_recomp(&self) -> Option<String> {
        if self.kind != Kind::Recomp {
            return None;
        }
        let text = std::fs::read_to_string(self.newest_log()?).ok()?;
        let v = text.lines().next()?.split_once("MHGU Recomp ")?.1.trim().to_string();
        let n: Vec<u32> = v.split('.').map(|x| x.parse().ok()).collect::<Option<_>>()?;
        (n.len() == 3 && n[..] < RECOMP_MIN[..]).then_some(v)
    }

    pub fn layout(&self, mod_folder: &str) -> Layout {
        match self.kind {
            Kind::SdCard => Layout::Atmosphere(self.root.clone()),
            Kind::Ryujinx => {
                Layout::ModFolder(self.root.join("mods/contents").join(TITLE_ID.to_lowercase()).join(mod_folder))
            }
            Kind::Yuzu => Layout::ModFolder(yuzu_load_dir(&self.root).join(TITLE_ID).join(mod_folder)),
            Kind::Recomp => Layout::ModFolder(recomp_mods_dir(&self.root).join(mod_folder)),
            Kind::Folder => Layout::ModFolder(self.root.join(mod_folder)),
        }
    }

    /// The install record (record.rs): in the mod folder, on an SD card in `contents/<title>`.
    pub fn record_path(&self, mod_folder: &str) -> PathBuf {
        match self.layout(mod_folder) {
            Layout::ModFolder(d) => d.join(crate::record::FILE),
            Layout::Atmosphere(r) => r.join("atmosphere/contents").join(TITLE_ID).join(crate::record::FILE),
        }
    }

    /// Where a manifest file (`exefs/...`, `romfs/...`) lands.
    pub fn target(&self, mod_folder: &str, rel: &str) -> PathBuf {
        match self.layout(mod_folder) {
            Layout::ModFolder(d) => d.join(rel),
            Layout::Atmosphere(r) => atmosphere_target(&r, mod_folder, rel),
        }
    }

    /// What a release before 2.0.0 left here (LEGACY_FOLDER): its mod folder; on an SD card its data folder and IPS
    /// folder (its exefs files have the same names as ours and are replaced). Empty when `mod_folder` is that name.
    pub fn legacy(&self, mod_folder: &str) -> Vec<PathBuf> {
        if mod_folder == LEGACY_FOLDER {
            return vec![];
        }
        let found = match self.layout(LEGACY_FOLDER) {
            Layout::ModFolder(d) => vec![d],
            Layout::Atmosphere(r) => vec![
                r.join("atmosphere/contents").join(TITLE_ID).join(LEGACY_DATA_DIR),
                r.join("atmosphere/exefs_patches").join(LEGACY_FOLDER),
            ],
        };
        found.into_iter().filter(|p| p.exists()).collect()
    }
}

/// SD card: `exefs/<id>.ips` -> `atmosphere/exefs_patches/<mod>/<id>.ips`, other exefs files ->
/// `atmosphere/contents/<title>/exefs/`, `romfs/...` -> `atmosphere/contents/<title>/romfs/...`, `mod.json` -> our data
/// folder (every mod shares `contents/<title>`).
pub fn atmosphere_target(root: &Path, mod_folder: &str, rel: &str) -> PathBuf {
    let a = root.join("atmosphere");
    if rel == crate::manifest::MOD_JSON {
        return a.join("contents").join(TITLE_ID).join(DATA_DIR).join(rel);
    }
    match rel.strip_prefix("exefs/") {
        Some(f) if f.to_ascii_lowercase().ends_with(".ips") => a.join("exefs_patches").join(mod_folder).join(f),
        _ => a.join("contents").join(TITLE_ID).join(rel),
    }
}

/// The yuzu family's load folder: qt-config.ini's `load_directory` when it is not the default, else `<data>/load`.
pub fn yuzu_load_dir(root: &Path) -> PathBuf {
    let name = root.file_name().map(|n| n.to_os_string()).unwrap_or_default();
    let mut ini = vec![root.join("config/qt-config.ini")];
    if let Some(base) = root.parent().and_then(|d| d.parent())
        && root.parent().and_then(|d| d.file_name()).is_some_and(|d| d == "data")
    {
        ini.push(base.join("config").join(&name).join("qt-config.ini")); // a Flatpak's ~/.var/app/<id>/config
    }
    if let Some(c) = dirs::config_dir() {
        ini.push(c.join(&name).join("qt-config.ini"));
    }
    for p in ini {
        let Ok(t) = std::fs::read_to_string(&p) else { continue };
        let value = |k: &str| t.lines().find_map(|l| l.trim().strip_prefix(k).map(|v| v.trim().to_string()));
        if value("load_directory\\default=").as_deref() == Some("false")
            && let Some(v) = value("load_directory=").filter(|v| !v.is_empty())
        {
            return PathBuf::from(v);
        }
        break;
    }
    root.join("load")
}

/// MHGU PC Recomp's mods folder: $MHGU_MODS_DIR when set, else `<folder>/mods`.
pub fn recomp_mods_dir(root: &Path) -> PathBuf {
    std::env::var_os("MHGU_MODS_DIR").filter(|v| !v.is_empty()).map(PathBuf::from).unwrap_or_else(|| root.join("mods"))
}

/// A folder holding the recomp's executable.
pub fn is_recomp_folder(p: &Path) -> bool {
    p.join("mhgurecomp.exe").is_file() || p.join("mhgurecomp").is_file()
}

pub const RECOMP: &str = "MHGU PC Recomp";
/// The oldest recomp the mod runs on whole: older ones interpret at most 512 GU functions, and the mod patches more.
pub const RECOMP_MIN: [u32; 3] = [0, 22, 4];

/// The yuzu family: data folder name, name shown.
pub const YUZU_FORKS: [(&str, &str); 6] = [
    ("yuzu", "yuzu"),
    ("suyu", "suyu"),
    ("sudachi", "Sudachi"),
    ("citron", "Citron"),
    ("eden", "Eden"),
    ("torzu", "torzu"),
];

fn sorted_dirs(p: &Path) -> Vec<PathBuf> {
    let Ok(rd) = std::fs::read_dir(p) else { return vec![] };
    let mut v: Vec<PathBuf> = rd.flatten().map(|e| e.path()).filter(|p| p.is_dir()).collect();
    v.sort();
    v
}

/// Mounted removable drives: Windows D:..Z:, Linux /run/media/$USER/*, /media/$USER/*, /media/*, /mnt/*.
fn drive_roots() -> Vec<PathBuf> {
    let mut v = vec![];
    if cfg!(windows) {
        v.extend((b'D'..=b'Z').map(|d| PathBuf::from(format!("{}:\\", d as char))).filter(|p| p.is_dir()));
    } else {
        let user = std::env::var("USER").unwrap_or_default();
        for m in [format!("/run/media/{user}"), format!("/media/{user}"), "/media".into(), "/mnt".into()] {
            v.extend(sorted_dirs(Path::new(&m)));
        }
    }
    v
}

/// The places found on this computer, then the custom ones (`custom`, from the settings; kept even when missing so
/// the player can see and remove them).
pub fn detect(custom: &[Custom]) -> Vec<Place> {
    fn push(out: &mut Vec<Place>, p: Place) {
        if !out.iter().any(|o| o.kind == p.kind && o.root == p.root) {
            out.push(p);
        }
    }
    let mut out: Vec<Place> = vec![];
    let found =
        |kind, name: &str, chip: &str, root| Place { kind, name: name.into(), chip: chip.into(), root, custom: false };
    if let Some(c) = dirs::config_dir() {
        push(&mut out, found(Kind::Ryujinx, "Ryujinx", "", c.join("Ryujinx")));
    }
    let home = dirs::home_dir();
    if let Some(h) = &home {
        for id in ["io.github.ryubing.Ryujinx", "org.ryujinx.Ryujinx"] {
            push(
                &mut out,
                found(Kind::Ryujinx, "Ryujinx", "Flatpak", h.join(".var/app").join(id).join("config/Ryujinx")),
            );
        }
    }
    if let Some(d) = dirs::data_dir() {
        for (n, shown) in YUZU_FORKS {
            push(&mut out, found(Kind::Yuzu, shown, "", d.join(n)));
        }
        // on Windows the recomp keeps its mods beside its .exe, wherever that is: the player adds that folder
        if !cfg!(windows) {
            push(&mut out, found(Kind::Recomp, RECOMP, "", d.join("MHGURecomp")));
        }
    }
    if let Some(h) = &home {
        for app in sorted_dirs(&h.join(".var/app")) {
            for (n, shown) in YUZU_FORKS {
                push(&mut out, found(Kind::Yuzu, shown, "Flatpak", app.join("data").join(n)));
            }
        }
    }
    for d in drive_roots().into_iter().filter(|d| d.join("atmosphere").is_dir()) {
        let label = d.file_name().map(|n| n.to_string_lossy().into_owned()).unwrap_or_else(|| d.display().to_string());
        push(&mut out, found(Kind::SdCard, &trf("SD card ({})", &[&label]), "", d));
    }
    out.retain(Place::found);
    for c in custom {
        let base = c.path.file_name().map(|n| n.to_string_lossy().into_owned());
        let portable =
            if matches!(base.as_deref(), Some("portable" | "user")) { tr("Portable") } else { String::new() };
        let (name, chip) = match c.kind {
            Kind::Ryujinx => ("Ryujinx".to_string(), portable),
            Kind::Yuzu => (yuzu_name(&c.path), portable),
            Kind::Recomp => (RECOMP.to_string(), String::new()),
            Kind::SdCard => (trf("SD card ({})", &[&c.path.display()]), String::new()),
            Kind::Folder => (base.unwrap_or_else(|| c.path.display().to_string()), tr("Folder")),
        };
        push(&mut out, Place { kind: c.kind, name, chip, root: c.path.clone(), custom: true });
    }
    out
}

/// The emulator of a yuzu-family folder the player added: the fork named by the folder, or for a portable one (its
/// `user/` folder) by the folder above it or a file there (its executable), else "yuzu".
fn yuzu_name(root: &Path) -> String {
    let lower = |p: &Path| p.file_name().map(|n| n.to_string_lossy().to_lowercase()).unwrap_or_default();
    let mut names = vec![lower(root)];
    if let Some(up) = root.parent().filter(|_| names[0] == "user") {
        names.push(lower(up));
        names.extend(std::fs::read_dir(up).into_iter().flatten().flatten().map(|e| lower(&e.path())));
    }
    YUZU_FORKS
        .iter()
        .find(|(k, _)| names.iter().any(|n| n.starts_with(k)))
        .map_or("yuzu", |(_, shown)| shown)
        .to_string()
}

/// The place a folder picked by the player is: an SD card (`atmosphere/`), the recomp's folder, a Ryujinx data folder
/// (`Config.json`, or `bis/` + `mods/`) or a portable Ryujinx (its `portable/` folder), a yuzu-family data folder
/// (`nand/` or `load/`) or a portable one (its `user/` folder holding them), else a plain folder.
pub fn folder_place(p: &Path) -> Custom {
    let ryujinx = |d: &Path| d.join("Config.json").is_file() || (d.join("bis").is_dir() && d.join("mods").is_dir());
    let yuzu = |d: &Path| d.join("nand").is_dir() || d.join("load").is_dir();
    let (kind, path) = if p.join("atmosphere").is_dir() {
        (Kind::SdCard, p.to_path_buf())
    } else if is_recomp_folder(p) {
        (Kind::Recomp, p.to_path_buf())
    } else if ryujinx(p) {
        (Kind::Ryujinx, p.to_path_buf())
    } else if p.join("portable").is_dir() {
        // Ryujinx runs portable when that folder is beside it, empty until its first start
        (Kind::Ryujinx, p.join("portable"))
    } else if yuzu(p) {
        (Kind::Yuzu, p.to_path_buf())
    } else if yuzu(&p.join("user")) {
        (Kind::Yuzu, p.join("user"))
    } else {
        (Kind::Folder, p.to_path_buf())
    };
    Custom { kind, path }
}

/// Process names of the Switch emulators and the recomp (lower case prefixes).
pub const EMULATORS: [&str; 9] =
    ["ryujinx", "ryubing", "yuzu", "suyu", "sudachi", "citron", "eden", "torzu", "mhgurecomp"];

/// The emulators running now (their process names): the game must be closed while its files change.
pub fn running_emulators() -> Vec<String> {
    use sysinfo::{ProcessRefreshKind, RefreshKind, System};
    let sys = System::new_with_specifics(RefreshKind::nothing().with_processes(ProcessRefreshKind::nothing()));
    let mut found: Vec<String> = sys
        .processes()
        .values()
        .map(|p| p.name().to_string_lossy().into_owned())
        .filter(|n| EMULATORS.iter().any(|e| n.to_lowercase().starts_with(e)))
        .collect();
    found.sort();
    found.dedup();
    found
}

#[cfg(test)]
mod tests {
    use super::*;

    fn place(kind: Kind, root: &str) -> Place {
        Place { kind, name: String::new(), chip: String::new(), root: PathBuf::from(root), custom: true }
    }

    #[test]
    fn each_place_has_its_mod_folder() {
        let m = "MHGU Definitive Edition";
        assert_eq!(
            place(Kind::Ryujinx, "/r").layout(m),
            Layout::ModFolder(PathBuf::from("/r/mods/contents/0100770008dd8000/MHGU Definitive Edition"))
        );
        assert_eq!(
            place(Kind::Folder, "/f").record_path(m),
            PathBuf::from("/f/MHGU Definitive Edition/mhgu-de-install.json")
        );
        // a yuzu folder without qt-config.ini: <data>/load
        let d = std::env::temp_dir().join(format!("mhgu-de-places-{}", std::process::id()));
        let y = d.join("eden-mhgu-de-test"); // no such folder in ~/.config: only its own qt-config.ini counts
        std::fs::create_dir_all(y.join("config")).unwrap();
        assert_eq!(
            place(Kind::Yuzu, y.to_str().unwrap()).layout(m),
            Layout::ModFolder(y.join("load/0100770008DD8000/MHGU Definitive Edition"))
        );
        std::fs::write(
            y.join("config/qt-config.ini"),
            "[Data%20Storage]\nload_directory\\default=false\nload_directory=/games/load\n",
        )
        .unwrap();
        assert_eq!(
            place(Kind::Yuzu, y.to_str().unwrap()).layout(m),
            Layout::ModFolder(PathBuf::from("/games/load/0100770008DD8000/MHGU Definitive Edition"))
        );
        std::fs::remove_dir_all(&d).unwrap();
    }

    #[test]
    fn a_recomp_older_than_the_mod_needs_is_named() {
        let d = std::env::temp_dir().join(format!("mhgu-de-recomp-{}", std::process::id()));
        std::fs::create_dir_all(&d).unwrap();
        let p = place(Kind::Recomp, d.to_str().unwrap());
        assert_eq!(p.old_recomp(), None, "no log yet");
        let log = |v: &str| std::fs::write(d.join("log.txt"), format!("[23:37:09.777] MHGU Recomp {v}\n[ui] SDL\n"));
        log("0.22.3").unwrap();
        assert_eq!(p.old_recomp().as_deref(), Some("0.22.3"));
        for v in ["0.22.4", "0.23.0", "1.0.0", "0.22.4-pre"] {
            log(v).unwrap();
            assert_eq!(p.old_recomp(), None, "{v}");
        }
        assert_eq!(place(Kind::Ryujinx, d.to_str().unwrap()).old_recomp(), None);
        std::fs::remove_dir_all(&d).unwrap();
    }

    #[test]
    fn sd_card_files_go_to_atmosphere_folders() {
        let p = place(Kind::SdCard, "/sd");
        let m = "MHGU Definitive Edition";
        assert_eq!(
            p.target(m, "exefs/subsdk1"),
            PathBuf::from("/sd/atmosphere/contents/0100770008DD8000/exefs/subsdk1")
        );
        assert_eq!(
            p.target(m, "exefs/FB08F1D2.ips"),
            PathBuf::from("/sd/atmosphere/exefs_patches/MHGU Definitive Edition/FB08F1D2.ips")
        );
        assert_eq!(
            p.target(m, "romfs/nativeNX/mhgu_de/a.bin"),
            PathBuf::from("/sd/atmosphere/contents/0100770008DD8000/romfs/nativeNX/mhgu_de/a.bin")
        );
        assert_eq!(
            p.target(m, "mod.json"),
            PathBuf::from("/sd/atmosphere/contents/0100770008DD8000/romfs/nativeNX/mhgu_de/mod.json")
        );
        assert_eq!(p.record_path(m), PathBuf::from("/sd/atmosphere/contents/0100770008DD8000/mhgu-de-install.json"));
    }

    #[test]
    fn a_picked_folder_is_recognised() {
        let d = std::env::temp_dir().join(format!("mhgu-de-kind-{}", std::process::id()));
        for (sub, kind, root) in [
            ("atmosphere", Kind::SdCard, ""),
            ("nand", Kind::Yuzu, ""),
            ("bis", Kind::Folder, ""),
            ("portable", Kind::Ryujinx, "portable"),
            ("user/nand", Kind::Yuzu, "user"),
        ] {
            let f = d.join(sub.replace('/', "-") + "-case");
            std::fs::create_dir_all(f.join(sub)).unwrap();
            assert_eq!(folder_place(&f), Custom { kind, path: f.join(root) }, "{sub}");
        }
        std::fs::write(d.join("user-nand-case/suyu.exe"), "").unwrap();
        assert_eq!(yuzu_name(&d.join("user-nand-case/user")), "suyu");
        let f = d.join("recomp");
        std::fs::create_dir_all(&f).unwrap();
        std::fs::write(f.join("mhgurecomp"), "").unwrap();
        assert_eq!(folder_place(&f).kind, Kind::Recomp);
        std::fs::remove_dir_all(&d).unwrap();
    }

    #[test]
    fn a_running_emulator_is_its_places() {
        let mut eden = place(Kind::Yuzu, "/e");
        eden.name = "Eden".into();
        let running = ["eden.exe".to_string()];
        assert!(eden.is_running(&running) && !place(Kind::Ryujinx, "/r").is_running(&running));
        eden.name = "suyu".into();
        assert!(!eden.is_running(&running));
        assert!(place(Kind::Ryujinx, "/r").is_running(&["Ryujinx".into()]));
    }
}
