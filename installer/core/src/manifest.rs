//! `manifest.json`, the release asset tools/release.py writes (schema 4: the core's `mod.json`): the
//! release, its zips (every package's files: name, size, sha256), its update zips (4.0.3 on: the files changed since
//! an earlier release), every package (core, monsters, maps, shared utility packages) with its requirements and every
//! file it installs, and the HD texture pack (`hd`) with its own zip.

use crate::i18n::{tr, trf};
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, BTreeSet, HashMap};

/// The newest manifest schema this installer reads; a newer one asks for an installer update. 3: the release's zips
/// (`zips`: the whole mod, in one zip or in parts) instead of one per package; 4: the core's `MOD_JSON`, a file outside
/// `exefs/` and `romfs/` that older installers refuse.
pub const SCHEMA: u32 = 4;

/// The dreamSort manifest (github.com/RTHKKona/dreamSort, MANIFEST.md) at the mod folder's root, beside `romfs/`:
/// that mod manager reads it there.
pub const MOD_JSON: &str = "mod.json";

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Kind {
    /// The module and every monster's data file: always installed.
    Core,
    /// A monster the player ticks.
    Monster,
    /// A ported arena, installed with the monsters that require it.
    Map,
    /// A package the player ticks like a monster, with no files of its own: what it brings is its `requires` (the
    /// Harvest Tours: every map with tours). Shown after the monsters, without its maps under it. An installer that
    /// does not know the kind reads it as Utility.
    Bundle,
    /// The HD texture pack (`Hd`): installed while the player's box for it is ticked.
    Hd,
    /// Any other package (the shared utilities: frenzy, Apex Deviants, Palico gear): always installed, with what it
    /// requires, as the whole mod ships.
    #[serde(other)]
    Utility,
}

#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct FileEntry {
    /// Below the mod folder: `exefs/...` or `romfs/...`
    pub path: String,
    pub size: u64,
    pub sha256: String,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Package {
    pub name: String,
    pub kind: Kind,
    pub title: String,
    #[serde(default)]
    pub subtitle: String,
    /// Its name per installer language as the game shows it (release 2.1.0 on; `title` without one).
    #[serde(default)]
    pub titles: BTreeMap<String, String>,
    /// A monster's class per installer language, GU's own name: its subtitle (`subtitle` without one).
    #[serde(default)]
    pub class: BTreeMap<String, String>,
    /// The package's other monsters (Dalamadur's Shah Dalamadur), each per installer language.
    #[serde(default)]
    pub with: Vec<BTreeMap<String, String>>,
    pub version: String,
    /// The release that first shipped it (release 4.0.0 on): new to a place on an older one.
    #[serde(default)]
    pub since: String,
    #[serde(default)]
    pub requires: Vec<String>,
    #[serde(default)]
    pub requires_core: Option<String>,
    /// A map's stage folder (m<folder>).
    #[serde(default)]
    pub folder: Option<u32>,
    /// A monster package's allocations.toml entries (Dalamadur: four).
    #[serde(default)]
    pub entries: Vec<String>,
    /// Its picture in the release's icons zip.
    #[serde(default)]
    pub icon: Option<String>,
    /// A shared package the player sees like a monster (the frenzy package): shown with the monsters.
    #[serde(default)]
    pub card: bool,
    /// A map without a card in the map list (Everwood's: it is fought on one monster's quests, whose cards name it).
    #[serde(default)]
    pub unlisted: bool,
    /// The quests it brings, a map's Harvest Tours (releases after 3.1.1).
    #[serde(default)]
    pub quests: Vec<Quest>,
    pub files: Vec<FileEntry>,
}

/// A quest of a package (tools/release.py quest_list).
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Quest {
    /// `village` or `hub`
    pub board: String,
    /// questData's stars: the Village's count; the Hub's 1 - 3 Low Rank, 4 - 7 High Rank, 11 on G Rank 1 on
    pub star: u32,
    /// Its name per installer language.
    pub titles: BTreeMap<String, String>,
}

impl Quest {
    /// Its rank (0 Village, 1 Low Rank, 2 High Rank, 3 G Rank) and its stars there.
    pub fn rank(&self) -> (u8, u32) {
        match (self.board.as_str(), self.star) {
            ("village", s) => (0, s),
            (_, s @ 0..=3) => (1, s),
            (_, s @ 4..=10) => (2, s),
            (_, s) => (3, s - 10),
        }
    }

    pub fn shown_title(&self) -> String {
        in_lang(&self.titles, "")
    }
}

/// The text of `names` in the window's language, else its English one, else `fallback`.
fn in_lang(names: &BTreeMap<String, String>, fallback: &str) -> String {
    let get = |l: &str| names.get(l).filter(|s| !s.is_empty());
    get(&crate::i18n::lang()).or_else(|| get("en")).map_or_else(|| fallback.to_string(), |s| s.clone())
}

impl Manifest {
    /// The release's warnings in the window's language.
    pub fn shown_warnings(&self) -> Vec<String> {
        if self.warnings_i18n.is_empty() {
            self.warnings.clone()
        } else {
            self.warnings_i18n.iter().map(|w| in_lang(w, "")).collect()
        }
    }
}

impl Package {
    /// Its name on screen, in the window's language.
    pub fn shown_title(&self) -> String {
        in_lang(&self.titles, &self.title)
    }

    /// Its subtitle on screen: a monster's class, with the package's other monsters, in the window's language.
    pub fn shown_subtitle(&self) -> String {
        if self.class.is_empty() {
            return self.subtitle.clone();
        }
        self.with.iter().fold(in_lang(&self.class, ""), |s, w| trf("{}, with {}", &[&s, &in_lang(w, "")]))
    }
}

/// One zip of the release (a release asset).
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Zip {
    pub name: String,
    pub size: u64,
    pub sha256: String,
}

/// An update zip of the release (4.0.3 on, tools/release.py write_updates): the files that changed since an earlier
/// release, so a place holding that release downloads only it. The installer's alone: it lacks the files that stayed.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Update {
    #[serde(flatten)]
    pub zip: Zip,
    /// Its files, paths below the mod folder.
    pub files: BTreeSet<String>,
}

/// The HD texture pack: a package beside `packages`, where installers that do not know it (up to 6.1.0-pre.2) would
/// install it always and look for its files in the release's zips. `parse` adds it to `packages`.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Hd {
    /// Its files under `Manifest::hd_folder`, the mod folder of its own that players extract by hand.
    pub zip: Zip,
    pub package: Package,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Manifest {
    pub schema: u32,
    pub release: String,
    #[serde(default)]
    pub prerelease: bool,
    pub installer_min: String,
    pub title_id: String,
    pub mod_folder: String,
    #[serde(default)]
    pub icons: Option<String>,
    /// The release's zips, every package's files: one zip, or parts (`<name>.partN.zip`, each a whole zip of whole
    /// files) when one zip would pass GitHub's 2 GiB per release file.
    pub zips: Vec<Zip>,
    /// Its update zips, one per earlier release they start from (older installers ignore them).
    #[serde(default)]
    pub updates: Vec<Update>,
    #[serde(default)]
    pub hd: Option<Hd>,
    pub packages: Vec<Package>,
    /// Save migration steps (filled once the installer migrates saves).
    #[serde(default)]
    pub migrations: Vec<serde_json::Value>,
    /// Per package: its item / gear IDs, for the save cleaning on removal.
    #[serde(default)]
    pub cleaning: serde_json::Map<String, serde_json::Value>,
    /// The mod's own save files (core 3.0.0, schema 2): `{"version": 1, "quests": [[list index, quest ID], ...]}`, the
    /// quest list entries that are the mod's (saves.rs `format`, modsave.rs). Absent before 3.0.0.
    #[serde(default)]
    pub save_format: Option<serde_json::Value>,
    /// Release-specific warnings, shown in the review popup (English; `warnings_i18n` from release 2.1.0).
    #[serde(default)]
    pub warnings: Vec<String>,
    /// The same warnings per installer language.
    #[serde(default)]
    pub warnings_i18n: Vec<BTreeMap<String, String>>,
}

/// A path the installer may write: `MOD_JSON`, or relative, below `exefs/` or `romfs/`, plain components only.
pub fn safe_path(p: &str) -> bool {
    if p == MOD_JSON {
        return true;
    }
    let mut parts = p.split('/');
    matches!(parts.next(), Some("exefs") | Some("romfs"))
        && !p.contains('\\')
        && !p.contains(':')
        && p.split('/').count() >= 2
        && p.split('/').all(|c| !c.is_empty() && c != "." && c != ".." && !c.chars().any(|ch| ch.is_control()))
}

fn safe_name(s: &str) -> bool {
    !s.is_empty()
        && s != "."
        && s != ".."
        && !s.chars().any(|c| matches!(c, '/' | '\\' | ':' | '*' | '?' | '"' | '<' | '>' | '|') || c.is_control())
}

impl Manifest {
    /// The release's size: its zips, the update zips aside.
    pub fn size(&self) -> u64 {
        self.zips.iter().map(|z| z.size).sum()
    }

    /// Parse and check a manifest (`validate`).
    pub fn parse(bytes: &[u8]) -> Result<Manifest, String> {
        let probe: serde_json::Value =
            serde_json::from_slice(bytes).map_err(|e| trf("Unreadable manifest ({})", &[&e]))?;
        if probe.get("schema").and_then(|s| s.as_u64()).is_some_and(|s| s > SCHEMA as u64) {
            return Err(tr("This release needs a newer installer: update the installer first"));
        }
        let mut m: Manifest = serde_json::from_value(probe).map_err(|e| trf("Unreadable manifest ({})", &[&e]))?;
        m.packages.extend(m.hd.iter().map(|h| h.package.clone()));
        m.validate()?;
        Ok(m)
    }

    pub fn validate(&self) -> Result<(), String> {
        let err = |what: String| Err(trf("Invalid manifest: {}", &[&what]));
        if self.packages.iter().filter(|p| p.kind == Kind::Core).count() != 1 {
            return err(tr("one core package"));
        }
        if !safe_name(&self.mod_folder)
            || self.zips.is_empty()
            || !self
                .zips
                .iter()
                .chain(self.updates.iter().map(|u| &u.zip))
                .chain(self.hd.iter().map(|h| &h.zip))
                .all(|z| safe_name(&z.name))
            || self.title_id.len() != 16
            || !self.title_id.chars().all(|c| c.is_ascii_hexdigit())
        {
            return err(tr("mod folder or title ID"));
        }
        let names: BTreeSet<&str> = self.packages.iter().map(|p| p.name.as_str()).collect();
        if names.len() != self.packages.len() {
            return err(tr("two packages with one name"));
        }
        let mut owner: HashMap<&str, &str> = HashMap::new();
        for p in &self.packages {
            if !safe_name(&p.name) {
                return err(trf("package name {}", &[&format!("{:?}", p.name)]));
            }
            for r in &p.requires {
                match self.package(r) {
                    Some(q) if !matches!(q.kind, Kind::Core | Kind::Monster | Kind::Bundle) => {}
                    _ => return err(trf("{} requires {}", &[&p.name, r])),
                }
            }
            for f in &p.files {
                if !safe_path(&f.path) {
                    return err(trf("unsafe path {} in {}", &[&format!("{:?}", f.path), &p.name]));
                }
                if let Some(o) = owner.insert(f.path.as_str(), p.name.as_str()) {
                    return err(trf("{} in both {} and {}", &[&f.path, &o, &p.name]));
                }
            }
        }
        Ok(())
    }

    pub fn package(&self, name: &str) -> Option<&Package> {
        self.packages.iter().find(|p| p.name == name)
    }

    pub fn core(&self) -> &Package {
        self.packages.iter().find(|p| p.kind == Kind::Core).expect("validated: one core")
    }

    pub fn monsters(&self) -> impl Iterator<Item = &Package> {
        self.packages.iter().filter(|p| p.kind == Kind::Monster)
    }

    /// The whole mod, what the window installs: every package, the HD textures only with `hd`.
    pub fn whole(&self, hd: bool) -> BTreeSet<String> {
        self.packages.iter().filter(|p| hd || p.kind != Kind::Hd).map(|p| p.name.clone()).collect()
    }

    /// The mod folder the HD zip makes when extracted by hand (tools/release.py HD_FOLDER).
    pub fn hd_folder(&self) -> String {
        format!("{} HD", self.mod_folder)
    }

    /// What the player ticks: the monsters, then the bundles.
    pub fn tickable(&self) -> impl Iterator<Item = &Package> {
        self.monsters().chain(self.packages.iter().filter(|p| p.kind == Kind::Bundle))
    }

    /// Every package that `wanted` (package names) needs, and every Utility package, the core first, then the
    /// dependencies before what needs them; unknown names are left out.
    pub fn closure(&self, wanted: &BTreeSet<String>) -> Vec<String> {
        fn add(m: &Manifest, n: &str, out: &mut Vec<String>) {
            let Some(p) = m.package(n) else { return };
            if out.iter().any(|o| o == n) {
                return;
            }
            for r in &p.requires {
                add(m, r, out);
            }
            out.push(n.to_string());
        }
        let mut out = vec![self.core().name.clone()];
        let rest = self.packages.iter().filter(|p| !matches!(p.kind, Kind::Monster | Kind::Bundle));
        for p in self.tickable().chain(rest).filter(|p| wanted.contains(&p.name) || p.kind == Kind::Utility) {
            add(self, &p.name, &mut out);
        }
        out
    }

    /// The packages that require package `name` (a map: the monsters fought there, the Harvest Tours, frenzy; frenzy:
    /// the Apex Deviants).
    pub fn needed_by(&self, name: &str) -> Vec<&Package> {
        self.packages.iter().filter(|p| p.requires.iter().any(|r| r == name)).collect()
    }
}

#[cfg(test)]
pub(crate) mod tests {
    use super::*;

    pub fn file(path: &str) -> FileEntry {
        FileEntry { path: path.into(), size: 1, sha256: "00".into() }
    }

    pub fn pkg(name: &str, kind: Kind, requires: &[&str], files: &[&str]) -> Package {
        Package {
            name: name.into(),
            kind,
            title: name.into(),
            subtitle: String::new(),
            titles: BTreeMap::new(),
            class: BTreeMap::new(),
            with: vec![],
            version: "1.0.0".into(),
            since: "1.10.0".into(),
            requires: requires.iter().map(|s| s.to_string()).collect(),
            requires_core: None,
            folder: None,
            entries: vec![],
            icon: None,
            card: false,
            unlisted: false,
            quests: vec![],
            files: files.iter().map(|f| file(f)).collect(),
        }
    }

    pub fn sample() -> Manifest {
        Manifest {
            schema: SCHEMA,
            release: "1.10.0".into(),
            prerelease: false,
            installer_min: "1.0.0".into(),
            title_id: "0100770008DD8000".into(),
            mod_folder: "MHGU Definitive Edition".into(),
            icons: None,
            zips: vec![Zip {
                name: "MHGU-Definitive-Edition-1.10.0-all-in-one.zip".into(),
                size: 1,
                sha256: "00".into(),
            }],
            updates: vec![],
            hd: None,
            packages: vec![
                pkg("core", Kind::Core, &[], &["exefs/subsdk1", "exefs/FB08.ips", "romfs/nativeNX/mhgu_de/a.bin"]),
                pkg("gogmazios", Kind::Monster, &["battlequarters"], &["romfs/nativeNX/arc/enemy/em089_00.arc"]),
                pkg("dalamadur", Kind::Monster, &["speartip_crag"], &["romfs/nativeNX/arc/enemy/em090_00.arc"]),
                pkg("shah", Kind::Monster, &["speartip_crag"], &["romfs/nativeNX/arc/enemy/em090_01.arc"]),
                pkg("monoblos", Kind::Monster, &[], &["romfs/nativeNX/arc/enemy/em007_01.arc"]),
                pkg("battlequarters", Kind::Map, &[], &["romfs/nativeNX/arc/stage/m28d/m28d.arc"]),
                pkg("speartip_crag", Kind::Map, &[], &["romfs/nativeNX/arc/stage/m29d/m29d.arc"]),
            ],
            migrations: vec![],
            cleaning: Default::default(),
            save_format: None,
            warnings: vec![],
            warnings_i18n: vec![],
        }
    }

    #[test]
    fn a_release_manifest_parses() {
        let json = serde_json::to_vec(&sample()).unwrap();
        let m = Manifest::parse(&json).unwrap();
        assert_eq!(m.core().name, "core");
        assert_eq!(m.monsters().count(), 4);
        // a kind this installer does not know is a dependency package
        let j = String::from_utf8(json).unwrap().replace("\"kind\":\"map\"", "\"kind\":\"shared\"");
        let m = Manifest::parse(j.as_bytes()).unwrap();
        assert_eq!(m.package("battlequarters").unwrap().kind, Kind::Utility);
    }

    #[test]
    fn names_follow_the_window_language_with_english_behind() {
        // a 2.0.0 manifest has none of titles / class / with: the English title and subtitle
        let mut v = serde_json::to_value(sample()).unwrap();
        for p in v["packages"].as_array_mut().unwrap() {
            for k in ["titles", "class", "with"] {
                p.as_object_mut().unwrap().remove(k);
            }
        }
        v["packages"][2]["subtitle"] = "Elder Dragon, with Shah Dalamadur".into();
        let old = Manifest::parse(v.to_string().as_bytes()).unwrap();
        let d = old.package("dalamadur").unwrap();
        assert_eq!(
            (d.shown_title(), d.shown_subtitle()),
            ("dalamadur".into(), "Elder Dragon, with Shah Dalamadur".into())
        );
        // 2.1.0 on: the names per language; a language the manifest lacks shows English
        let names = |en: &str, fr: &str| [("en", en), ("fr", fr)].map(|(l, s)| (l.to_string(), s.to_string())).into();
        v["packages"][2]["titles"] = serde_json::to_value::<BTreeMap<_, _>>(names("Dalamadur", "Dalamadur")).unwrap();
        v["packages"][2]["class"] =
            serde_json::to_value::<BTreeMap<_, _>>(names("Elder Dragon", "Dragon ancien")).unwrap();
        v["packages"][2]["with"] = serde_json::to_value(vec![names("Shah Dalamadur", "Shah Dalamadur F")]).unwrap();
        let m = Manifest::parse(v.to_string().as_bytes()).unwrap();
        let d = m.package("dalamadur").unwrap();
        crate::i18n::set_lang("fr");
        assert_eq!(d.shown_subtitle(), "Dragon ancien, with Shah Dalamadur F");
        crate::i18n::set_lang("zh_CN");
        assert_eq!(
            (d.shown_title(), d.shown_subtitle()),
            ("Dalamadur".into(), "Elder Dragon, with Shah Dalamadur".into())
        );
        crate::i18n::set_lang("");
    }

    #[test]
    fn a_newer_schema_asks_for_an_update() {
        let mut m = serde_json::to_value(sample()).unwrap();
        m["schema"] = (SCHEMA + 1).into();
        assert!(Manifest::parse(m.to_string().as_bytes()).unwrap_err().contains("newer installer"));
    }

    #[test]
    fn unsafe_paths_are_refused() {
        for p in [
            "../x",
            "romfs/../../x",
            "/romfs/x",
            "romfs\\x",
            "C:/x",
            "romfs",
            "romfs//x",
            "save/x",
            "exefs/./x",
            "x.json",
        ] {
            assert!(!safe_path(p), "{p}");
        }
        assert!(
            safe_path("romfs/nativeNX/arc/stage/m28d/m28d.arc") && safe_path("exefs/subsdk1") && safe_path(MOD_JSON)
        );
        let mut m = sample();
        m.packages[1].files.push(file("romfs/../../../.bashrc"));
        assert!(m.validate().is_err());
    }

    #[test]
    fn a_path_in_two_packages_or_a_missing_requirement_is_refused() {
        let mut m = sample();
        m.packages[4].files.push(file("romfs/nativeNX/arc/enemy/em089_00.arc"));
        assert!(m.validate().unwrap_err().contains("in both"));
        let mut m = sample();
        m.packages[1].requires.push("nowhere".into());
        assert!(m.validate().is_err());
        let mut m = sample();
        m.packages[1].requires = vec!["monoblos".into()];
        assert!(m.validate().is_err(), "a monster is not a requirement");
    }

    #[test]
    fn the_closure_brings_core_and_maps_once() {
        let m = sample();
        let w = |n: &[&str]| n.iter().map(|s| s.to_string()).collect::<BTreeSet<_>>();
        assert_eq!(m.closure(&w(&[])), ["core"]);
        assert_eq!(m.closure(&w(&["dalamadur", "shah", "nobody"])), ["core", "speartip_crag", "dalamadur", "shah"]);
        assert_eq!(m.needed_by("speartip_crag").len(), 2);
    }

    #[test]
    fn a_bundle_is_ticked_after_the_monsters_and_brings_its_maps() {
        let mut m = sample();
        m.packages.insert(1, pkg("harvest_tours", Kind::Bundle, &["speartip_crag", "battlequarters"], &[]));
        m.validate().unwrap();
        let w = |n: &[&str]| n.iter().map(|s| s.to_string()).collect::<BTreeSet<_>>();
        assert_eq!(m.tickable().last().unwrap().name, "harvest_tours");
        assert_eq!(m.monsters().count(), 4, "a bundle is no monster");
        assert_eq!(m.closure(&w(&["harvest_tours"])), ["core", "speartip_crag", "battlequarters", "harvest_tours"]);
        assert_eq!(
            m.closure(&w(&["dalamadur", "harvest_tours"])),
            ["core", "speartip_crag", "dalamadur", "battlequarters", "harvest_tours"]
        );
        assert_eq!(m.needed_by("battlequarters").len(), 2, "gogmazios and the bundle");
        m.packages[2].requires = vec!["harvest_tours".into()];
        assert!(m.validate().is_err(), "a bundle is not a requirement");
        // an installer that does not know the kind: a Utility, installed with the rest of the mod
        let json =
            serde_json::to_string(&sample_with_bundle()).unwrap().replace("\"kind\":\"bundle\"", "\"kind\":\"later\"");
        let old = Manifest::parse(json.as_bytes()).unwrap();
        assert_eq!(old.package("harvest_tours").unwrap().kind, Kind::Utility);
        assert_eq!(old.closure(&w(&["gogmazios"])), ["core", "battlequarters", "gogmazios", "harvest_tours"]);
    }

    #[test]
    fn utilities_always_come_and_list_what_needs_them() {
        let mut m = sample();
        m.packages.push(pkg("frenzy", Kind::Utility, &["battlequarters"], &["romfs/nativeNX/quest/q1.arc"]));
        m.packages.push(pkg("apex_deviants", Kind::Utility, &["frenzy"], &["romfs/nativeNX/quest/q2.arc"]));
        m.packages.push(pkg("palico", Kind::Utility, &[], &["romfs/nativeNX/arc/otomo/a.arc"]));
        m.validate().unwrap();
        let w = |n: &[&str]| n.iter().map(|s| s.to_string()).collect::<BTreeSet<_>>();
        assert_eq!(
            m.closure(&w(&["monoblos"])),
            ["core", "monoblos", "battlequarters", "frenzy", "apex_deviants", "palico"]
        );
        let names = |v: Vec<&Package>| v.iter().map(|p| p.name.clone()).collect::<Vec<_>>();
        assert_eq!(names(m.needed_by("frenzy")), ["apex_deviants"]);
        assert_eq!(names(m.needed_by("battlequarters")), ["gogmazios", "frenzy"]);
    }

    #[test]
    fn the_hd_textures_come_only_when_wanted() {
        let mut m = sample();
        m.hd = Some(Hd {
            zip: Zip { name: "hd.zip".into(), size: 1, sha256: "00".into() },
            package: pkg("hd_textures", Kind::Hd, &[], &["romfs/nativeNX/mhgu_de/hd_files.lst"]),
        });
        let m = Manifest::parse(&serde_json::to_vec(&m).unwrap()).unwrap();
        assert_eq!(m.closure(&m.whole(true)).last().unwrap(), "hd_textures");
        assert!(!m.closure(&m.whole(false)).contains(&"hd_textures".to_string()));
        assert_eq!(m.closure(&m.whole(false)).len(), sample().packages.len());
    }

    fn sample_with_bundle() -> Manifest {
        let mut m = sample();
        m.packages.push(pkg("harvest_tours", Kind::Bundle, &["battlequarters"], &[]));
        m
    }
}
