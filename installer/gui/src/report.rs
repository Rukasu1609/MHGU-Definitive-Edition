//! "Report a problem": the repository's bug report form (.github/ISSUE_TEMPLATE/bug_report.yml), read from GitHub each
//! time the dialog opens so a changed form is followed, else the copy built in; the issue it opens on GitHub, its
//! fields filled from the URL (issue forms take `?<field id>=<value>`); the game's log zipped beside it. The player's
//! user name is left out of both: paths are where it shows.

use mhgu_de_core::places::{Kind, Place};
use std::path::{Path, PathBuf};
use yaml_rust2::{Yaml, YamlLoader};

const FORM: &str = "bug_report.yml";
pub const FORM_URL: &str =
    "https://raw.githubusercontent.com/Scrimas/MHGU-Definitive-Edition/main/.github/ISSUE_TEMPLATE/bug_report.yml";
const BUILT_IN: &str = include_str!("../../../.github/ISSUE_TEMPLATE/bug_report.yml");

/// A field of the form: 1 input, 2 textarea, 3 dropdown (checkboxes are left to GitHub's page).
#[derive(Clone, Debug, PartialEq)]
pub struct Field {
    pub id: String,
    pub kind: i32,
    pub label: String,
    pub description: String,
    pub placeholder: String,
    pub options: Vec<String>,
    pub required: bool,
}

#[derive(Clone, Debug, PartialEq)]
pub struct Form {
    /// its markdown blocks, shown as they are
    pub notes: Vec<String>,
    pub fields: Vec<Field>,
}

impl Form {
    /// The field that gets the report's details: `log`, else the last text area.
    pub fn details_field(&self) -> Option<usize> {
        self.fields.iter().position(|f| f.id == "log").or_else(|| self.fields.iter().rposition(|f| f.kind == 2))
    }

    /// The dropdown `id`: `release`, `install` (how the mod was installed), `platform` (where the game runs).
    pub fn dropdown(&self, id: &str) -> Option<usize> {
        self.fields.iter().position(|f| f.id == id && f.kind == 3)
    }
}

/// The form in `text` (GitHub's issue form YAML); None when it has no field the window can show.
pub fn parse(text: &str) -> Option<Form> {
    let docs = YamlLoader::load_from_str(text).ok()?;
    let body = docs.first()?["body"].as_vec()?;
    let s = |y: &Yaml| y.as_str().unwrap_or_default().trim().to_string();
    let mut form = Form { notes: vec![], fields: vec![] };
    for b in body {
        let a = &b["attributes"];
        let kind = match b["type"].as_str() {
            Some("markdown") => {
                form.notes.push(s(&a["value"]));
                continue;
            }
            Some("input") => 1,
            Some("textarea") => 2,
            Some("dropdown") => 3,
            _ => continue,
        };
        // a field without an id cannot be filled from the URL
        let Some(id) = b["id"].as_str() else { continue };
        form.fields.push(Field {
            id: id.to_string(),
            kind,
            label: s(&a["label"]),
            description: s(&a["description"]),
            placeholder: s(&a["placeholder"]),
            options: a["options"].as_vec().map(|o| o.iter().map(s).collect()).unwrap_or_default(),
            required: b["validations"]["required"].as_bool().unwrap_or(false),
        });
    }
    (!form.fields.is_empty()).then_some(form)
}

/// The form built into this installer (the repository's at its build).
pub fn built_in() -> Form {
    parse(BUILT_IN).expect("the repository's bug report form parses")
}

/// The form on GitHub now; None offline or when it no longer parses.
pub fn fetch() -> Option<Form> {
    mhgu_de_core::source::get(FORM_URL).ok().and_then(|b| parse(&String::from_utf8_lossy(&b)))
}

/// The option of the platform dropdown that matches `place`, by its words.
pub fn platform_option(options: &[String], place: &Place) -> Option<usize> {
    let keys: Vec<String> = match place.kind {
        Kind::Ryujinx => vec!["ryujinx".into()],
        Kind::Yuzu => vec![place.name.to_lowercase(), "yuzu".into()],
        Kind::SdCard => vec!["switch".into(), "atmos".into()],
        Kind::Recomp => vec!["recomp".into()],
        Kind::Folder => vec!["other".into()],
    };
    keys.iter().find_map(|k| options.iter().position(|o| o.to_lowercase().contains(k.as_str())))
}

/// The option of the install dropdown that matches: the installer's, or by hand.
pub fn install_option(options: &[String], by_hand: bool) -> Option<usize> {
    let key = if by_hand { "hand" } else { "installer" };
    options.iter().position(|o| o.to_lowercase().contains(key))
}

/// The new issue's address on GitHub, the form's fields filled with `values` (field id, value).
pub fn issue_url(values: &[(String, String)]) -> String {
    let mut url = format!("https://github.com/{}/issues/new?template={FORM}", mhgu_de_core::REPO);
    for (id, v) in values.iter().filter(|(_, v)| !v.is_empty()) {
        url += &format!("&{}={}", encode(id), encode(v));
    }
    url
}

fn encode(s: &str) -> String {
    s.bytes()
        .map(|b| match b {
            b'A'..=b'Z' | b'a'..=b'z' | b'0'..=b'9' | b'-' | b'_' | b'.' | b'~' => (b as char).to_string(),
            _ => format!("%{b:02X}"),
        })
        .collect()
}

/// The player's user name out of `text`: the home folder becomes `~`, the name in any other path `<user>`.
pub fn scrub(text: &str) -> String {
    let mut out = text.to_string();
    if let Some(home) = dirs::home_dir() {
        let h = home.display().to_string();
        for v in [h.clone(), h.replace('\\', "/"), h.replace('/', "\\")] {
            if v.len() > 1 {
                out = out.replace(&v, "~");
            }
        }
    }
    let user = std::env::var("USER")
        .or_else(|_| std::env::var("USERNAME"))
        .ok()
        .or_else(|| dirs::home_dir().and_then(|h| h.file_name().map(|n| n.to_string_lossy().into_owned())));
    if let Some(u) = user.filter(|u| u.len() > 1) {
        for (a, b) in [("/", "/"), ("\\", "\\")] {
            out = out.replace(&format!("{a}{u}{b}"), &format!("{a}<user>{b}"));
        }
    }
    out
}

/// The game's log `log` zipped (its user name left out) into the Downloads folder, for the player to attach.
pub fn zip_log(log: &Path) -> Result<PathBuf, String> {
    let text = std::fs::read(log).map_err(|e| format!("{}: {e}", log.display()))?;
    let text = scrub(&String::from_utf8_lossy(&text));
    let name = log.file_name().map_or_else(|| "log.txt".into(), |n| n.to_string_lossy().into_owned());
    let zip = mhgu_de_core::zipread::write(&[(&name, text.as_bytes())]);
    let dir = dirs::download_dir().or_else(dirs::home_dir).ok_or("no Downloads folder")?;
    let day = mhgu_de_core::saves::stamp();
    let out = dir.join(format!("mhgu-de-report-{}.zip", day.get(..10).unwrap_or(&day)));
    std::fs::write(&out, zip).map_err(|e| format!("{}: {e}", out.display()))?;
    Ok(out)
}

/// The system, as the report names it: "Linux x86_64 (AppImage)".
pub fn system() -> String {
    let os = match std::env::consts::OS {
        "linux" => "Linux",
        "windows" => "Windows",
        "macos" => "macOS",
        o => o,
    };
    let how = if std::env::var_os("APPIMAGE").is_some() {
        " (AppImage)"
    } else if cfg!(windows) {
        " (.exe)"
    } else {
        ""
    };
    format!("{os} {}{how}", std::env::consts::ARCH)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_repository_form_is_read() {
        let f = built_in();
        let ids: Vec<&str> = f.fields.iter().map(|f| f.id.as_str()).collect();
        assert_eq!(
            ids,
            ["release", "install", "platform", "recomp_result", "mode", "steps", "human_note", "log", "ai_notes"]
        );
        assert!(f.fields.iter().all(|f| f.required == (f.id != "ai_notes")) && f.notes.len() == 1);
        assert_eq!(f.details_field(), Some(7));
        let install = &f.fields[f.dropdown("install").unwrap()].options;
        assert_eq!((install_option(install, false), install_option(install, true)), (Some(0), Some(1)));
        let p = |kind, name: &str| Place {
            kind,
            name: name.into(),
            chip: String::new(),
            root: PathBuf::new(),
            custom: false,
        };
        let opts = &f.fields[f.dropdown("platform").unwrap()].options;
        assert_eq!(platform_option(opts, &p(Kind::Yuzu, "Eden")), Some(1));
        assert_eq!(platform_option(opts, &p(Kind::SdCard, "SD card (E:)")), Some(2));
        assert_eq!(platform_option(opts, &p(Kind::Recomp, "MHGU PC Recomp")), Some(3));
    }

    #[test]
    fn the_url_carries_the_fields() {
        let u = issue_url(&[("steps".into(), "a b/é".into()), ("mode".into(), String::new())]);
        assert!(u.ends_with("?template=bug_report.yml&steps=a%20b%2F%C3%A9"), "{u}");
    }
}
