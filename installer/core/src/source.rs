//! Where releases come from: GitHub releases, or a local folder (tests, offline use: a `releases.json` in the GitHub
//! API's shape whose download URLs are paths relative to it). One release (`v4.0.0`, `v4.1.0-pre.1`) on REPO holds
//! the installer's files and the mod's zip with its manifest; the tests may give the mod's
//! (`MHGU_DE_RELEASES=<folder>`) and the installer's (`MHGU_DE_INSTALLER_RELEASES=<folder>`) apart. One list call per
//! repository and start (GitHub allows 60 unauthenticated API calls an hour per address; asset downloads do not
//! count).

use crate::i18n::{tr, trf};
use crate::version::Version;
use serde::Deserialize;
use sha2::{Digest, Sha256};
use std::io::{Read, Write};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicBool, Ordering};
use std::time::Duration;

#[derive(Clone, Debug, Deserialize)]
pub struct Asset {
    pub name: String,
    #[serde(rename = "browser_download_url")]
    pub url: String,
    pub size: u64,
}

#[derive(Clone, Debug, Deserialize)]
pub struct Release {
    #[serde(rename = "tag_name")]
    pub tag: String,
    #[serde(default, rename = "html_url")]
    pub page: String,
    #[serde(default, rename = "published_at")]
    pub date: String,
    #[serde(default)]
    pub draft: bool,
    #[serde(default)]
    pub prerelease: bool,
    #[serde(default)]
    pub assets: Vec<Asset>,
    /// Its text on GitHub (tools/release.py NOTES.md); GitHub sends null for an empty one.
    #[serde(default)]
    pub body: Option<String>,
}

impl Release {
    pub fn asset(&self, name: &str) -> Option<&Asset> {
        self.assets.iter().find(|a| a.name == name)
    }

    pub fn version(&self) -> Option<Version> {
        Version::parse(&self.tag)
    }

    /// Published, "2026-11-09" (UTC); empty when unknown.
    pub fn day(&self) -> &str {
        self.date.get(..10).unwrap_or_default()
    }

    /// The "What's new" part of its text.
    pub fn notes(&self) -> Vec<Notes> {
        whats_new(self.body.as_deref().unwrap_or_default())
    }
}

/// One group of a release's notes: its title ("New", "Fixed") and its items.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Notes {
    pub title: String,
    pub items: Vec<String>,
}

/// The `## What's new` section of a release's text (tools/release.py NOTES.md): its groups (a `**New**` line) and
/// their items (a `- ` line and the lines that continue it), the inline markdown left out (bold, italics, code, links).
pub fn whats_new(body: &str) -> Vec<Notes> {
    let mut out: Vec<Notes> = vec![];
    let mut inside = false;
    for line in body.lines() {
        let s = line.trim();
        if let Some(h) = s.strip_prefix("## ") {
            inside = h.trim().replace('\u{2019}', "'").eq_ignore_ascii_case("what's new");
            continue;
        }
        if !inside || s.is_empty() {
            continue;
        }
        if s.len() > 4 && s.starts_with("**") && s.ends_with("**") {
            out.push(Notes { title: plain(&s[2..s.len() - 2]), items: vec![] });
        } else if let Some(item) = s.strip_prefix("- ").or_else(|| s.strip_prefix("* ")) {
            if out.is_empty() {
                out.push(Notes { title: String::new(), items: vec![] });
            }
            out.last_mut().expect("one group").items.push(item.to_string());
        } else if let Some(last) = out.last_mut().and_then(|g| g.items.last_mut()) {
            last.push(' ');
            last.push_str(s);
        }
    }
    for g in &mut out {
        for i in &mut g.items {
            *i = plain(i);
        }
    }
    out.retain(|g| !g.items.is_empty());
    out
}

/// Markdown text as plain text: a link's text without its address, no `*` or `` ` ``, single spaces.
fn plain(s: &str) -> String {
    let mut out = String::with_capacity(s.len());
    let mut rest = s;
    while let Some(i) = rest.find('[') {
        out.push_str(&rest[..i]);
        let after = &rest[i + 1..];
        match after.find("](").and_then(|j| after[j + 2..].find(')').map(|k| (j, j + 2 + k))) {
            Some((j, end)) => {
                out.push_str(&after[..j]);
                rest = &after[end + 1..];
            }
            None => {
                out.push('[');
                rest = after;
            }
        }
    }
    out.push_str(rest);
    out.replace(['*', '`'], "").split_whitespace().collect::<Vec<_>>().join(" ")
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Source {
    GitHub(String),
    Local(PathBuf),
}

/// The mod's releases, newest first: tag `v<version>` from FIRST_NOTES on (their texts tell what is new);
/// pre-releases only when asked.
pub fn mod_releases(all: &[Release], prereleases: bool) -> Vec<Release> {
    let first = Version::parse(crate::FIRST_NOTES);
    let mut v: Vec<Release> = all
        .iter()
        .filter(|r| r.tag.starts_with('v') && !r.draft && (prereleases || !r.prerelease))
        .filter(|r| r.version().is_some() && r.version() >= first)
        .cloned()
        .collect();
    v.sort_by_key(|r| std::cmp::Reverse(r.version()));
    v
}

/// Those of `releases` (mod_releases) this installer can install, newest first: from FIRST_RELEASE on, with a
/// manifest.
pub fn installable(releases: &[Release]) -> impl Iterator<Item = &Release> {
    let first = Version::parse(crate::FIRST_RELEASE);
    releases.iter().filter(move |r| r.version() >= first && r.asset("manifest.json").is_some())
}

/// The file name every installer build starts with (installer/packaging/build.py NAME).
pub const INSTALLER_ASSET: &str = "MHGU-Definitive-Edition-Installer-";

/// The installer's own releases, newest first: tag `v<version>` with an installer file (REPO's v1.x releases are the
/// mod's, from before the split); its pre-releases are left out.
pub fn installer_releases(all: &[Release]) -> Vec<Release> {
    let mut v: Vec<Release> = all
        .iter()
        .filter(|r| r.tag.starts_with('v') && !r.draft && !r.prerelease && r.version().is_some())
        .filter(|r| r.assets.iter().any(|a| a.name.starts_with(INSTALLER_ASSET)))
        .cloned()
        .collect();
    v.sort_by_key(|r| std::cmp::Reverse(r.version()));
    v
}

fn agent() -> ureq::Agent {
    ureq::Agent::config_builder()
        .https_only(true)
        .timeout_connect(Some(Duration::from_secs(15)))
        .timeout_recv_response(Some(Duration::from_secs(30)))
        // a stalled download fails instead of waiting forever (Cancel also leaves)
        .timeout_recv_body(Some(Duration::from_secs(30 * 60)))
        .user_agent(format!("mhgu-de-installer/{}", crate::VERSION))
        .build()
        .into()
}

fn http(url: &str) -> Result<Box<dyn Read + Send>, String> {
    let req = agent().get(url).header("Accept", "application/vnd.github+json");
    match req.call() {
        Ok(r) => Ok(Box::new(r.into_body().into_reader())),
        Err(ureq::Error::StatusCode(403 | 429)) => {
            Err(tr("GitHub refused the request (too many in the last hour), try later"))
        }
        Err(ureq::Error::StatusCode(c)) => Err(trf("GitHub answered HTTP {}", &[&c])),
        Err(e) => Err(trf("Could not reach GitHub ({})", &[&e])),
    }
}

impl Source {
    /// The mod's releases: `MHGU_DE_RELEASES=<folder>` when set (tests), else REPO.
    pub fn mods() -> Source {
        Source::from_env("MHGU_DE_RELEASES", crate::REPO)
    }

    /// The installer's releases: `MHGU_DE_INSTALLER_RELEASES=<folder>` when set (tests), else REPO.
    pub fn installer() -> Source {
        Source::from_env("MHGU_DE_INSTALLER_RELEASES", crate::REPO)
    }

    fn from_env(var: &str, repo: &str) -> Source {
        match std::env::var_os(var).filter(|v| !v.is_empty()) {
            Some(d) => Source::Local(PathBuf::from(d)),
            None => Source::GitHub(repo.to_string()),
        }
    }

    fn open(&self, url: &str) -> Result<Box<dyn Read + Send>, String> {
        match self {
            Source::GitHub(_) => http(url),
            Source::Local(dir) => {
                let p = dir.join(url);
                std::fs::File::open(&p)
                    .map(|f| Box::new(f) as Box<dyn Read + Send>)
                    .map_err(|e| trf("Could not read {} ({})", &[&p.display(), &e]))
            }
        }
    }

    /// Every release (drafts left out by GitHub for anyone but the owner, and here too).
    pub fn releases(&self) -> Result<Vec<Release>, String> {
        let url = match self {
            Source::GitHub(repo) => format!("https://api.github.com/repos/{repo}/releases?per_page=100"),
            Source::Local(_) => "releases.json".to_string(),
        };
        let all: Vec<Release> =
            serde_json::from_reader(self.open(&url)?).map_err(|e| trf("Unexpected answer from GitHub ({})", &[&e]))?;
        Ok(all.into_iter().filter(|r| !r.draft).collect())
    }

    /// A small asset (manifest, icons, checksums), whole.
    pub fn bytes(&self, a: &Asset) -> Result<Vec<u8>, String> {
        let mut out = Vec::with_capacity(a.size as usize);
        self.open(&a.url)?
            .take(a.size.max(1) * 2 + 1024)
            .read_to_end(&mut out)
            .map_err(|e| trf("Download failed ({})", &[&e]))?;
        Ok(out)
    }

    /// Download `a` into `to` (through `<to>.part`), with `progress(done, total)`; returns its sha256 (hex).
    pub fn download(
        &self,
        a: &Asset,
        to: &Path,
        progress: &dyn Fn(u64, u64),
        cancel: &AtomicBool,
    ) -> Result<String, String> {
        let part =
            to.with_file_name(format!("{}.part", to.file_name().map(|n| n.to_string_lossy()).unwrap_or_default()));
        let err = |e: std::io::Error| trf("Could not write {} ({})", &[&part.display(), &e]);
        if let Some(d) = to.parent() {
            std::fs::create_dir_all(d).map_err(err)?;
        }
        let res = (|| {
            let mut body = self.open(&a.url)?;
            let mut out = std::fs::File::create(&part).map_err(err)?;
            let mut hash = Sha256::new();
            let mut buf = vec![0; 64 * 1024];
            let mut done = 0;
            loop {
                if cancel.load(Ordering::Relaxed) {
                    return Err(tr("Cancelled"));
                }
                let n = body.read(&mut buf).map_err(|e| trf("Download failed ({})", &[&e]))?;
                if n == 0 {
                    break;
                }
                hash.update(&buf[..n]);
                out.write_all(&buf[..n]).map_err(err)?;
                done += n as u64;
                progress(done, a.size);
            }
            out.sync_all().map_err(err)?;
            drop(out);
            std::fs::rename(&part, to).map_err(err)?;
            Ok(hex(&hash.finalize()))
        })();
        if res.is_err() {
            let _ = std::fs::remove_file(&part);
        }
        res
    }
}

/// A small file at `url` (https), whole: the issue template the report form follows.
pub fn get(url: &str) -> Result<Vec<u8>, String> {
    let mut out = vec![];
    http(url)?.take(1 << 20).read_to_end(&mut out).map_err(|e| trf("Download failed ({})", &[&e]))?;
    Ok(out)
}

pub fn hex(b: &[u8]) -> String {
    b.iter().map(|x| format!("{x:02x}")).collect()
}

pub fn sha256_file(p: &Path) -> std::io::Result<String> {
    let mut f = std::fs::File::open(p)?;
    let mut h = Sha256::new();
    let mut buf = vec![0; 256 * 1024];
    loop {
        let n = f.read(&mut buf)?;
        if n == 0 {
            break;
        }
        h.update(&buf[..n]);
    }
    Ok(hex(&h.finalize()))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn rel(tag: &str, pre: bool, assets: &[&str]) -> Release {
        Release {
            tag: tag.into(),
            page: String::new(),
            date: "2026-11-09T10:00:00Z".into(),
            draft: false,
            prerelease: pre,
            assets: assets.iter().map(|n| Asset { name: n.to_string(), url: n.to_string(), size: 1 }).collect(),
            body: None,
        }
    }

    #[test]
    fn the_installable_release_has_a_manifest() {
        let repo = [
            rel("v3.1.1", false, &["MHGU-Definitive-Edition-Installer-3.1.1-x86_64.exe"]),
            rel("v4.0.0", false, &["manifest.json", "MHGU-Definitive-Edition-4.0.0-all-in-one.zip"]),
            rel("v4.1.0-pre.1", true, &["manifest.json"]),
            rel("v1.10.0", false, &["core-1.10.0.zip"]),
        ];
        let tags = |v: &[Release]| v.iter().map(|r| r.tag.clone()).collect::<Vec<_>>();
        let rels = mod_releases(&repo, false);
        assert_eq!(tags(&rels), ["v4.0.0", "v3.1.1"], "1.10.0 is MH4U Port's");
        assert_eq!(installable(&rels).next().unwrap().tag, "v4.0.0");
        assert_eq!(installable(&mod_releases(&repo, true)).next().unwrap().tag, "v4.1.0-pre.1");
        assert!(installable(&rels[1..]).next().is_none(), "3.1.1's zips were on the packages repository");
        assert_eq!(repo[0].day(), "2026-11-09");
    }

    #[test]
    fn the_notes_are_the_whats_new_section() {
        let body = "## What's new\r\n**New**\r\n- Crimson Fatalis, as *Crimson Fatalis (4U)*, with `mhgu_de_1.bin`\r\n  and [the\r\n  installer](https://x/y).\r\n\r\n**Fixed**\r\n- Faster towns.\r\n\r\n## Install\r\n- Download.\r\n";
        let n = whats_new(body);
        assert_eq!(n.len(), 2);
        assert_eq!(n[0].title, "New");
        assert_eq!(n[0].items, ["Crimson Fatalis, as Crimson Fatalis (4U), with mhgu_de_1.bin and the installer."]);
        assert_eq!((n[1].title.as_str(), n[1].items.len()), ("Fixed", 1), "the Install section left out");
        let r: Release = serde_json::from_str(r#"{"tag_name":"v1.0.0","body":null}"#).unwrap();
        assert!(r.notes().is_empty());
    }

    #[test]
    fn installer_releases_are_those_with_an_installer() {
        let repo = [
            rel("v2.1.0", false, &["MHGU-Definitive-Edition-Installer-2.1.0-x86_64.exe", "SHA256SUMS-2.1.0"]),
            rel("v2.2.0-pre.1", true, &["MHGU-Definitive-Edition-Installer-2.2.0-pre.1-x86_64.exe"]),
            rel("v1.9.0", false, &["core-1.9.0.zip", "gogmazios-1.1.7.zip"]),
            rel("v2.0.0", false, &["MHGU-Definitive-Edition-Installer-2.0.0-x86_64.AppImage"]),
        ];
        let tags = |v: Vec<Release>| v.into_iter().map(|r| r.tag).collect::<Vec<_>>();
        assert_eq!(tags(installer_releases(&repo)), ["v2.1.0", "v2.0.0"], "the mod's v1.x and pre-releases left out");
    }

    #[test]
    fn a_local_folder_serves_releases_and_downloads() {
        let d = std::env::temp_dir().join(format!("mhgu-de-source-{}", std::process::id()));
        std::fs::create_dir_all(d.join("v1.10.0")).unwrap();
        std::fs::write(d.join("v1.10.0/core-1.10.0.zip"), b"zipdata").unwrap();
        std::fs::write(
            d.join("releases.json"),
            r#"[{"tag_name":"v1.10.0","assets":[{"name":"core-1.10.0.zip","browser_download_url":"v1.10.0/core-1.10.0.zip","size":7}]}]"#,
        )
        .unwrap();
        let s = Source::Local(d.clone());
        let r = s.releases().unwrap();
        let a = r[0].asset("core-1.10.0.zip").unwrap();
        assert_eq!(s.bytes(a).unwrap(), b"zipdata");
        let to = d.join("cache/core-1.10.0.zip");
        let sum = s.download(a, &to, &|_, _| {}, &AtomicBool::new(false)).unwrap();
        assert_eq!(sum, sha256_file(&to).unwrap());
        assert!(s.download(a, &to, &|_, _| {}, &AtomicBool::new(true)).is_err(), "cancelled");
        std::fs::remove_dir_all(&d).unwrap();
    }
}
