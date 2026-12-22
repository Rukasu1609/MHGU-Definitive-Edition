//! Doing a plan: download the release's zips, or the smallest update zip holding every file the places lack (cache,
//! size + sha256 against the manifest), then per place
//! - mod folder (emulators, recomp, folders): the new `MHGU Definitive Edition` is built beside the old one
//!   (`.MHGU Definitive Edition.new`: the files it holds already hard-linked or copied from the old folder, the others
//!   extracted), then swapped in by rename; the old folder stays until the swap worked, so a place is never half
//!   installed;
//! - SD card: our old files that changed or leave deleted, the new ones written, the record last (other mods share
//!   contents/<title>).
//!   Every extracted file is checked against the manifest (path, size, sha256); a zip member outside every package's
//!   files is refused. What a release before 2.0.0 left (the `MH4U Port` folder, places.rs legacy) goes too, and so
//!   does the HD pack's own mod folder (extracted by hand) when the install brings the HD textures.

use crate::i18n::{tr, trf};
use crate::manifest::{FileEntry, Kind, Manifest, Zip};
use crate::places::{Layout, Place, TITLE_ID};
use crate::plan::{Action, PlacePlan, plan};
use crate::record::{self, State};
use crate::source::{Release, Source, hex, sha256_file};
use crate::zipread;
use sha2::{Digest, Sha256};
use std::collections::{BTreeSet, HashMap, HashSet};
use std::path::{Path, PathBuf};
use std::sync::Mutex;
use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering};

/// The plan of one place for `wanted`, with its state; a recorded package whose files are missing or changed size,
/// or that `damaged` names (verify), is planned as an update to the same version (a repair).
pub fn plan_for(
    place: &Place,
    m: &Manifest,
    wanted: &BTreeSet<String>,
    remove_all: bool,
    damaged: &BTreeSet<String>,
) -> (State, PlacePlan) {
    let mut state = record::read(place, &m.mod_folder);
    if let State::Recorded(r) = &mut state {
        for (n, i) in r.packages.iter_mut() {
            let ok = !damaged.contains(n)
                && i.files.iter().all(|f| {
                    std::fs::metadata(place.target(&m.mod_folder, &f.path))
                        .is_ok_and(|md| md.is_file() && md.len() == f.size)
                });
            if !ok {
                i.files.clear();
            }
        }
    }
    let mut p = plan(m, wanted, &state, remove_all);
    p.legacy = place.legacy(&m.mod_folder);
    // the HD textures extracted by hand, a mod folder of their own: beside ours, the folders' order would pick a copy
    if p.keep.iter().any(|n| m.package(n).is_some_and(|p| p.kind == Kind::Hd))
        && let Layout::ModFolder(d) = place.layout(&m.hd_folder())
        && d.exists()
    {
        p.legacy.push(d);
    }
    (state, p)
}

/// Every file of a place's install record checked against it (size, sha256), with `progress(bytes done, total)`:
/// the packages with a file missing or changed, and how many such files each has. Needs no release: works offline.
/// One file per core at a time: a CPU without SHA extensions hashes slower than a disk reads.
pub fn verify(
    place: &Place,
    mod_folder: &str,
    r: &record::Record,
    progress: &(dyn Fn(u64, u64) + Sync),
    cancel: &AtomicBool,
) -> Result<std::collections::BTreeMap<String, usize>, String> {
    let files: Vec<(&String, &FileEntry)> =
        r.packages.iter().flat_map(|(n, i)| i.files.iter().map(move |f| (n, f))).collect();
    let total: u64 = files.iter().map(|(_, f)| f.size).sum();
    let next = AtomicUsize::new(0);
    // counted and reported under one lock, so the bytes done never go back
    let done = Mutex::new(0);
    let threads = std::thread::available_parallelism().map_or(1, |n| n.get());
    let bad: Vec<&String> = std::thread::scope(|s| {
        let workers: Vec<_> = (0..threads)
            .map(|_| {
                s.spawn(|| {
                    let mut bad = vec![];
                    while let Some(&(n, f)) = files.get(next.fetch_add(1, Ordering::Relaxed)) {
                        if cancel.load(Ordering::Relaxed) {
                            break;
                        }
                        let p = place.target(mod_folder, &f.path);
                        let same = std::fs::metadata(&p).is_ok_and(|md| md.is_file() && md.len() == f.size)
                            && sha256_file(&p).is_ok_and(|h| h == f.sha256);
                        if !same {
                            bad.push(n);
                        }
                        let mut d = done.lock().unwrap();
                        *d += f.size;
                        progress(*d, total);
                    }
                    bad
                })
            })
            .collect();
        workers.into_iter().flat_map(|w| w.join().unwrap()).collect()
    });
    cancelled(cancel)?;
    let mut out = std::collections::BTreeMap::new();
    for n in bad {
        *out.entry(n.clone()).or_insert(0) += 1;
    }
    Ok(out)
}

fn cancelled(cancel: &AtomicBool) -> Result<(), String> {
    if cancel.load(Ordering::Relaxed) { Err(tr("Cancelled")) } else { Ok(()) }
}

/// Whether zip `z` of release `m` is in the download cache, `cache/<release>/<zip>` (its size: fetch() checks its
/// sha256).
pub fn cached(m: &Manifest, z: &Zip, cache: &Path) -> bool {
    std::fs::metadata(cache.join(&m.release).join(&z.name)).is_ok_and(|md| md.len() == z.size)
}

/// What fetch() takes for `need`, the files the places take from a zip (their plans' from_zip): the HD zip for a file
/// of the HD textures, and for the others mod_zips().
pub fn zips_for(m: &Manifest, need: &BTreeSet<String>, cache: &Path) -> Vec<Zip> {
    let Some(hd) = &m.hd else { return mod_zips(m, need, cache) };
    let files: HashSet<&str> = hd.package.files.iter().map(|f| f.path.as_str()).collect();
    let (textures, need): (BTreeSet<String>, _) = need.iter().cloned().partition(|p| files.contains(p.as_str()));
    let mut zips = mod_zips(m, &need, cache);
    zips.extend((!textures.is_empty()).then(|| hd.zip.clone()));
    zips
}

/// The zips for `need`, files of the mod: nothing for none; the release's zips when they are in the cache; else the
/// smallest update zip holding all of `need` (a cached one first); else the release's zips.
fn mod_zips(m: &Manifest, need: &BTreeSet<String>, cache: &Path) -> Vec<Zip> {
    if need.is_empty() {
        return vec![];
    }
    if m.zips.iter().all(|z| cached(m, z, cache)) {
        return m.zips.clone();
    }
    m.updates
        .iter()
        .filter(|u| need.is_subset(&u.files))
        .map(|u| &u.zip)
        .min_by_key(|z| if cached(m, z, cache) { 0 } else { z.size })
        .map_or_else(|| m.zips.clone(), |z| vec![z.clone()])
}

/// `zips` (zips_for()), each downloaded into the cache unless already there with the right size and sha256;
/// `progress(done, total)` over all of them.
pub fn fetch(
    src: &Source,
    rel: &Release,
    m: &Manifest,
    zips: &[Zip],
    cache: &Path,
    progress: &dyn Fn(u64, u64),
    cancel: &AtomicBool,
) -> Result<Vec<PathBuf>, String> {
    let (total, mut before) = (zips.iter().map(|z| z.size).sum(), 0);
    let tos: Vec<PathBuf> = zips.iter().map(|z| cache.join(&m.release).join(&z.name)).collect();
    for (z, to) in zips.iter().zip(&tos) {
        let cached =
            std::fs::metadata(to).is_ok_and(|md| md.len() == z.size) && sha256_file(to).is_ok_and(|h| h == z.sha256);
        if !cached {
            cancelled(cancel)?;
            let a = rel.asset(&z.name).ok_or_else(|| trf("The release has no {}", &[&z.name]))?;
            let got = src.download(a, to, &|done, _| progress(before + done, total), cancel)?;
            if got != z.sha256 || std::fs::metadata(to).map(|m| m.len()).unwrap_or(0) != z.size {
                let _ = std::fs::remove_file(to);
                return Err(trf("The download of {} does not match the release's checksum", &[&z.name]));
            }
        }
        before += z.size;
        progress(before, total);
    }
    Ok(tos)
}

/// The release's zip names, for messages.
fn zip_names(m: &Manifest) -> String {
    m.zips.iter().map(|z| z.name.as_str()).collect::<Vec<_>>().join(", ")
}

/// After a successful install: delete the cache folders of every other release (`cache/<release>/`), keeping `keep`'s
/// (its zip serves another place later); only folders named like a release version are touched. Returns the bytes
/// freed.
pub fn prune_cache(cache: &Path, keep: &str) -> u64 {
    fn size(p: &Path) -> u64 {
        std::fs::read_dir(p)
            .into_iter()
            .flatten()
            .flatten()
            .map(|e| if e.path().is_dir() { size(&e.path()) } else { e.metadata().map(|m| m.len()).unwrap_or(0) })
            .sum()
    }
    let mut freed = 0;
    for e in std::fs::read_dir(cache).into_iter().flatten().flatten() {
        let name = e.file_name().to_string_lossy().into_owned();
        if name != keep && e.path().is_dir() && crate::version::Version::parse(&name).is_some() {
            let n = size(&e.path());
            if std::fs::remove_dir_all(e.path()).is_ok() {
                freed += n;
            }
        }
    }
    freed
}

fn write_file(to: &Path, data: &[u8]) -> Result<(), String> {
    let err = |e: std::io::Error| trf("Could not write {} ({})", &[&to.display(), &e]);
    if let Some(d) = to.parent() {
        std::fs::create_dir_all(d).map_err(err)?;
    }
    let tmp = to.with_file_name(format!(".{}.part", to.file_name().map(|n| n.to_string_lossy()).unwrap_or_default()));
    std::fs::write(&tmp, data).map_err(err)?;
    std::fs::rename(&tmp, to).map_err(|e| {
        let _ = std::fs::remove_file(&tmp);
        err(e)
    })
}

/// The zips fetch() gave, open (name, file): their members by path below the mod folder, with the zip that holds each.
struct Archive {
    zips: Vec<(String, std::fs::File)>,
    members: HashMap<String, (usize, zipread::Entry)>,
}

impl Archive {
    /// `paths`: fetch()'s. Every member must be a file of one of the manifest's packages.
    fn open(m: &Manifest, paths: &[PathBuf]) -> Result<Archive, String> {
        let listed: HashSet<&str> = m.packages.iter().flat_map(|p| p.files.iter().map(|f| f.path.as_str())).collect();
        let folders = [format!("{}/", m.mod_folder), format!("{}/", m.hd_folder())];
        let (mut zips, mut members) = (vec![], HashMap::new());
        for (k, path) in paths.iter().enumerate() {
            let name = path.file_name().map(|n| n.to_string_lossy().into_owned()).unwrap_or_default();
            let mut file =
                std::fs::File::open(path).map_err(|e| trf("Could not read {} ({})", &[&path.display(), &e]))?;
            for e in zipread::entries(&mut file)? {
                if e.name.ends_with('/') {
                    continue;
                }
                let rel = folders.iter().find_map(|f| e.name.strip_prefix(f)).filter(|r| listed.contains(r));
                let rel = rel.ok_or_else(|| trf("{} holds {}, which its release does not list", &[&name, &e.name]))?;
                members.insert(rel.to_string(), (k, e));
            }
            zips.push((name, file));
        }
        Ok(Archive { zips, members })
    }

    /// File `f`, checked against the manifest (size, sha256), written to `to`.
    fn extract(&mut self, f: &FileEntry, to: &Path) -> Result<(), String> {
        let Some((k, e)) = self.members.get(&f.path) else {
            let names: Vec<&str> = self.zips.iter().map(|(n, _)| n.as_str()).collect();
            return Err(trf("{} lacks {}", &[&names.join(", "), &f.path]));
        };
        let (name, file) = &mut self.zips[*k];
        if e.size != f.size {
            return Err(trf("{} in {} does not match the release", &[&f.path, name]));
        }
        let data = zipread::read(file, e)?;
        if hex(&Sha256::digest(&data)) != f.sha256 {
            return Err(trf("{} in {} does not match the release", &[&f.path, name]));
        }
        write_file(to, &data)
    }
}

/// The downloaded zips open when `plan` takes files from them (fetch() gave `zips`).
fn archive(m: &Manifest, plan: &PlacePlan, zips: Option<&[PathBuf]>) -> Result<Option<Archive>, String> {
    if plan.from_zip.is_empty() {
        return Ok(None);
    }
    let zips = zips.ok_or_else(|| trf("{} was not downloaded", &[&zip_names(m)]))?;
    Archive::open(m, zips).map(Some)
}

/// Do `plan` in `place` (planned from `state`) with the zips from fetch() (None when the plan takes no file from a
/// zip); `progress(package, done, total)` counts the packages of this place.
pub fn install(
    place: &Place,
    m: &Manifest,
    state: &State,
    plan: &PlacePlan,
    zip: Option<&[PathBuf]>,
    progress: &dyn Fn(&str, u64, u64),
    cancel: &AtomicBool,
) -> Result<(), String> {
    if let State::Unreadable(why) = state {
        return Err(why.clone());
    }
    match place.layout(&m.mod_folder) {
        Layout::ModFolder(dir) => install_folder(&dir, m, plan, zip, progress, cancel)?,
        Layout::Atmosphere(root) => install_sd(place, &root, m, state, plan, zip, progress, cancel)?,
    }
    // the release before the rename, last: it stays when the install failed
    for p in &plan.legacy {
        remove_tree(p)?;
    }
    Ok(())
}

fn link_or_copy(from: &Path, to: &Path) -> Result<(), String> {
    let err = |e: std::io::Error| trf("Could not copy {} ({})", &[&from.display(), &e]);
    if let Some(d) = to.parent() {
        std::fs::create_dir_all(d).map_err(err)?;
    }
    if std::fs::hard_link(from, to).is_ok() {
        return Ok(());
    }
    std::fs::copy(from, to).map(drop).map_err(err)
}

fn remove_tree(p: &Path) -> Result<(), String> {
    match std::fs::remove_dir_all(p) {
        Err(e) if e.kind() != std::io::ErrorKind::NotFound => Err(trf("Could not remove {} ({})", &[&p.display(), &e])),
        _ => Ok(()),
    }
}

fn install_folder(
    dir: &Path,
    m: &Manifest,
    plan: &PlacePlan,
    zip: Option<&[PathBuf]>,
    progress: &dyn Fn(&str, u64, u64),
    cancel: &AtomicBool,
) -> Result<(), String> {
    let parent = dir.parent().ok_or_else(|| tr("The mod folder has no parent folder"))?;
    let name = dir.file_name().map(|n| n.to_string_lossy().into_owned()).unwrap_or_default();
    let (staging, old) = (parent.join(format!(".{name}.new")), parent.join(format!(".{name}.old")));
    if plan.keep.is_empty() {
        // everything leaves: aside first (a file in use fails before anything is lost), then deleted
        if dir.exists() {
            remove_tree(&old)?;
            std::fs::rename(dir, &old).map_err(|e| trf("Could not remove {} ({})", &[&dir.display(), &e]))?;
            remove_tree(&old)?;
        }
        return Ok(());
    }
    remove_tree(&staging)?;
    let res = (|| {
        let mut zip = archive(m, plan, zip)?;
        let total = plan.keep.len() as u64;
        for (k, n) in plan.keep.iter().enumerate() {
            let p = m.package(n).ok_or_else(|| trf("{} is not in this release", &[n]))?;
            progress(n, k as u64, total);
            for f in &p.files {
                cancelled(cancel)?;
                if plan.from_zip.contains(&f.path) {
                    let z = zip.as_mut().expect("archive(): open when the plan takes files from a zip");
                    z.extract(f, &staging.join(&f.path))?;
                } else {
                    link_or_copy(&dir.join(&f.path), &staging.join(&f.path))?;
                }
            }
        }
        record::write(&staging.join(record::FILE), &record::of(m, &plan.keep))?;
        cancelled(cancel)?;
        // the swap: old aside, new in, old deleted
        remove_tree(&old)?;
        let had = dir.exists();
        if had {
            std::fs::rename(dir, &old).map_err(|e| trf("Could not replace {} ({})", &[&dir.display(), &e]))?;
        }
        if let Err(e) = std::fs::rename(&staging, dir) {
            if had {
                let _ = std::fs::rename(&old, dir);
            }
            return Err(trf("Could not replace {} ({})", &[&dir.display(), &e]));
        }
        progress("", total, total);
        Ok(())
    })();
    if res.is_err() {
        let _ = std::fs::remove_dir_all(&staging);
    }
    let _ = std::fs::remove_dir_all(&old);
    res
}

/// Delete a file and the folders it leaves empty, up to (not including) `stop`.
fn delete_pruning(f: &Path, stop: &Path) -> Result<(), String> {
    match std::fs::remove_file(f) {
        Err(e) if e.kind() != std::io::ErrorKind::NotFound => {
            return Err(trf("Could not remove {} ({})", &[&f.display(), &e]));
        }
        _ => {}
    }
    let mut d = f.parent();
    while let Some(p) = d {
        if p == stop || !p.starts_with(stop) || std::fs::remove_dir(p).is_err() {
            break;
        }
        d = p.parent();
    }
    Ok(())
}

#[allow(clippy::too_many_arguments)]
fn install_sd(
    place: &Place,
    root: &Path,
    m: &Manifest,
    state: &State,
    plan: &PlacePlan,
    zip: Option<&[PathBuf]>,
    progress: &dyn Fn(&str, u64, u64),
    cancel: &AtomicBool,
) -> Result<(), String> {
    let mf = &m.mod_folder;
    // opened before anything is deleted: a zip that does not match leaves the card as it was
    let mut zip = archive(m, plan, zip)?;
    let stop = root.join("atmosphere");
    let contents = stop.join("contents").join(TITLE_ID);
    // 1. our old files leave, but those the place keeps as they are
    let mut old: Vec<String> = vec![];
    if plan.replace_hand_install {
        old.extend(m.packages.iter().flat_map(|p| p.files.iter().map(|f| f.path.clone())));
        remove_tree(&contents.join(crate::places::DATA_DIR))?;
        remove_tree(&stop.join("exefs_patches").join(mf))?;
    } else if let Some(r) = state.record() {
        let stays: HashSet<&str> = plan
            .keep
            .iter()
            .filter_map(|n| m.package(n))
            .flat_map(|p| &p.files)
            .map(|f| f.path.as_str())
            .filter(|f| !plan.from_zip.contains(*f))
            .collect();
        for c in plan.changes.iter().filter(|c| !matches!(c.action, Action::Add)) {
            if let Some(i) = r.packages.get(&c.package) {
                old.extend(i.files.iter().map(|f| f.path.clone()).filter(|f| !stays.contains(f.as_str())));
            }
        }
    }
    for rel in &old {
        cancelled(cancel)?;
        delete_pruning(&place.target(mf, rel), &stop)?;
    }
    // 2. the new ones
    let todo = plan.to_extract();
    let total = todo.len() as u64;
    for (k, n) in todo.iter().enumerate() {
        progress(n, k as u64, total);
        let p = m.package(n).ok_or_else(|| trf("{} is not in this release", &[n]))?;
        for f in p.files.iter().filter(|f| plan.from_zip.contains(&f.path)) {
            cancelled(cancel)?;
            let z = zip.as_mut().ok_or_else(|| trf("{} was not downloaded", &[&zip_names(m)]))?;
            z.extract(f, &place.target(mf, &f.path))?;
        }
    }
    // 3. the record, last
    let rp = place.record_path(mf);
    if plan.keep.is_empty() {
        delete_pruning(&rp, &stop)?;
    } else {
        record::write(&rp, &record::of(m, &plan.keep))?;
    }
    progress("", total, total);
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::manifest::FileEntry;
    use crate::places::Kind as PlaceKind;

    /// A fake release: each package's files hold their own path, all in one zip as tools/release.py makes it.
    pub fn fake(dir: &Path) -> Manifest {
        fake_parts(dir, 1)
    }

    /// The same in `n` zips (tools/release.py's parts: contiguous runs of the sorted members).
    fn fake_parts(dir: &Path, n: usize) -> Manifest {
        let mut m = crate::manifest::tests::sample();
        std::fs::create_dir_all(dir).unwrap();
        let mut members: Vec<(String, Vec<u8>)> = vec![];
        for p in &mut m.packages {
            for f in &mut p.files {
                let data = format!("{} {}", p.name, f.path).into_bytes();
                *f = FileEntry { path: f.path.clone(), size: data.len() as u64, sha256: hex(&Sha256::digest(&data)) };
                members.push((format!("MHGU Definitive Edition/{}", f.path), data));
            }
        }
        members.sort();
        let base = m.zips[0].name.trim_end_matches(".zip").to_string();
        m.zips.clear();
        for (k, part) in members.chunks(members.len().div_ceil(n)).enumerate() {
            let refs: Vec<(&str, &[u8])> = part.iter().map(|(n, d)| (n.as_str(), d.as_slice())).collect();
            let z = zipread::write(&refs);
            let name = if n == 1 { format!("{base}.zip") } else { format!("{base}.part{}.zip", k + 1) };
            std::fs::write(dir.join(&name), &z).unwrap();
            m.zips.push(crate::manifest::Zip { name, size: z.len() as u64, sha256: hex(&Sha256::digest(&z)) });
        }
        m
    }

    fn zip_paths(m: &Manifest, dir: &Path) -> Vec<PathBuf> {
        m.zips.iter().map(|z| dir.join(&z.name)).collect()
    }

    /// A local release (Source::Local) of the zips fake() wrote into `root/v<release>/`.
    fn releases_json(m: &Manifest, root: &Path) {
        let assets: Vec<String> = m
            .zips
            .iter()
            .map(|z| {
                format!(r#"{{"name":"{0}","browser_download_url":"v{1}/{0}","size":{2}}}"#, z.name, m.release, z.size)
            })
            .collect();
        let json = format!(r#"[{{"tag_name":"v{}","assets":[{}]}}]"#, m.release, assets.join(","));
        std::fs::write(root.join("releases.json"), json).unwrap();
    }

    fn tmp(tag: &str) -> PathBuf {
        let d = std::env::temp_dir().join(format!("mhgu-de-apply-{tag}-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&d);
        std::fs::create_dir_all(&d).unwrap();
        d
    }

    fn set(n: &[&str]) -> BTreeSet<String> {
        n.iter().map(|s| s.to_string()).collect()
    }

    fn actions_of(p: &PlacePlan) -> Vec<String> {
        p.changes.iter().map(|c| c.package.clone()).collect()
    }

    fn run(place: &Place, m: &Manifest, zips: &Path, wanted: &[&str], all: bool) -> PlacePlan {
        let (state, p) = plan_for(place, m, &set(wanted), all, &BTreeSet::new());
        install(place, m, &state, &p, Some(&zip_paths(m, zips)), &|_, _, _| {}, &AtomicBool::new(false)).unwrap();
        p
    }

    fn files(d: &Path) -> Vec<String> {
        let mut out = vec![];
        let mut stack = vec![d.to_path_buf()];
        while let Some(x) = stack.pop() {
            for e in std::fs::read_dir(&x).into_iter().flatten().flatten() {
                if e.path().is_dir() {
                    stack.push(e.path());
                } else {
                    out.push(e.path().strip_prefix(d).unwrap().to_string_lossy().replace('\\', "/"));
                }
            }
        }
        out.sort();
        out
    }

    #[test]
    fn a_folder_place_installs_updates_and_removes() {
        let d = tmp("folder");
        let m = fake(&d.join("zips"));
        let place = Place {
            kind: PlaceKind::Folder,
            name: String::new(),
            chip: String::new(),
            root: d.join("mods"),
            custom: true,
        };
        run(&place, &m, &d.join("zips"), &["gogmazios"], false);
        let got = files(&d.join("mods/MHGU Definitive Edition"));
        assert!(got.contains(&"romfs/nativeNX/arc/stage/m28d/m28d.arc".to_string()), "the map came along");
        assert!(got.contains(&"mhgu-de-install.json".to_string()));
        assert_eq!(files(&d.join("mods")).iter().filter(|f| f.starts_with('.')).count(), 0, "no staging left");
        // swap Gogmazios for Monoblos: his map leaves with him
        let p = run(&place, &m, &d.join("zips"), &["monoblos"], false);
        assert_eq!(p.to_extract(), ["monoblos"]);
        let got = files(&d.join("mods/MHGU Definitive Edition"));
        assert!(!got.iter().any(|f| f.contains("m28d") || f.contains("em089")));
        assert!(got.contains(&"romfs/nativeNX/arc/enemy/em007_01.arc".to_string()));
        // a deleted file is repaired
        std::fs::remove_file(d.join("mods/MHGU Definitive Edition/romfs/nativeNX/arc/enemy/em007_01.arc")).unwrap();
        let p = run(&place, &m, &d.join("zips"), &["monoblos"], false);
        assert_eq!(p.changes[0].action, Action::Update { from: "1.0.0".into() });
        assert!(d.join("mods/MHGU Definitive Edition/romfs/nativeNX/arc/enemy/em007_01.arc").is_file());
        assert!(plan_for(&place, &m, &set(&["monoblos"]), false, &BTreeSet::new()).1.is_empty());
        // a file changed in place (same size): verify finds it, the plan repairs its package
        let r = record::read(&place, &m.mod_folder).record().unwrap().clone();
        let never = AtomicBool::new(false);
        assert!(verify(&place, &m.mod_folder, &r, &|_, _| {}, &never).unwrap().is_empty());
        let f = d.join("mods/MHGU Definitive Edition/romfs/nativeNX/arc/enemy/em007_01.arc");
        let mut b = std::fs::read(&f).unwrap();
        b[0] ^= 1;
        std::fs::write(&f, b).unwrap();
        let bad = verify(&place, &m.mod_folder, &r, &|_, _| {}, &never).unwrap();
        assert_eq!(bad.into_iter().collect::<Vec<_>>(), [("monoblos".to_string(), 1)]);
        let (_, p) = plan_for(&place, &m, &set(&["monoblos"]), false, &set(&["monoblos"]));
        assert_eq!(actions_of(&p), ["monoblos"]);
        run(&place, &m, &d.join("zips"), &[], true);
        assert!(!d.join("mods/MHGU Definitive Edition").exists());
        std::fs::remove_dir_all(&d).unwrap();
    }

    #[test]
    fn an_update_takes_only_the_changed_files_from_its_update_zip() {
        let d = tmp("update");
        let m = fake(&d.join("zips"));
        let place =
            |kind, dir: &str| Place { kind, name: String::new(), chip: String::new(), root: d.join(dir), custom: true };
        let places = [place(PlaceKind::Folder, "mods"), place(PlaceKind::SdCard, "sd")];
        for p in &places {
            run(p, &m, &d.join("zips"), &["gogmazios"], false);
        }
        // the next release changes one core file; its update zip holds that file alone, its whole zip is not there
        let mut next = m.clone();
        next.release = "1.11.0".into();
        let data = b"core 1.11.0 exefs/subsdk1";
        let f = &mut next.packages[0].files[0];
        (f.size, f.sha256) = (data.len() as u64, hex(&Sha256::digest(data)));
        let z = zipread::write(&[("MHGU Definitive Edition/exefs/subsdk1", data)]);
        std::fs::write(d.join("update.zip"), &z).unwrap();
        let zip = Zip { name: "update.zip".into(), size: z.len() as u64, sha256: hex(&Sha256::digest(&z)) };
        next.updates = vec![crate::manifest::Update { zip, files: set(&["exefs/subsdk1"]) }];
        let never = AtomicBool::new(false);
        for p in &places {
            let (state, plan) = plan_for(p, &next, &set(&["gogmazios"]), false, &BTreeSet::new());
            assert_eq!(plan.from_zip, set(&["exefs/subsdk1"]));
            let zs = zips_for(&next, &plan.from_zip, &d.join("cache"));
            assert_eq!(zs.iter().map(|z| z.name.as_str()).collect::<Vec<_>>(), ["update.zip"]);
            install(p, &next, &state, &plan, Some(&[d.join("update.zip")]), &|_, _, _| {}, &never).unwrap();
            let r = record::read(p, &next.mod_folder).record().unwrap().clone();
            assert_eq!(r.release, "1.11.0");
            assert!(
                verify(p, &next.mod_folder, &r, &|_, _| {}, &never).unwrap().is_empty(),
                "every file the release's"
            );
        }
        // a file the update zip lacks (a place further behind, a repair): the whole zip
        let zs = zips_for(&next, &set(&["exefs/subsdk1", "exefs/FB08.ips"]), &d.join("cache"));
        assert_eq!(zs.iter().map(|z| z.name.as_str()).collect::<Vec<_>>(), [next.zips[0].name.as_str()]);
        std::fs::remove_dir_all(&d).unwrap();
    }

    #[test]
    fn the_hd_textures_come_from_their_zip_and_leave_with_their_box() {
        let d = tmp("hd");
        let mut m = fake(&d.join("zips"));
        let (path, data) = ("romfs/nativeNX/mhgu_de/hd_files.lst", b"HDF1");
        let z = zipread::write(&[("MHGU Definitive Edition HD/romfs/nativeNX/mhgu_de/hd_files.lst", data)]);
        std::fs::write(d.join("zips/hd.zip"), &z).unwrap();
        let mut package = crate::manifest::tests::pkg("hd_textures", Kind::Hd, &[], &[]);
        package.files = vec![FileEntry { path: path.into(), size: 4, sha256: hex(&Sha256::digest(data)) }];
        let zip = Zip { name: "hd.zip".into(), size: z.len() as u64, sha256: hex(&Sha256::digest(&z)) };
        m.packages.push(package.clone());
        m.hd = Some(crate::manifest::Hd { zip, package });
        let place =
            |kind, dir: &str| Place { kind, name: String::new(), chip: String::new(), root: d.join(dir), custom: true };
        let none = BTreeSet::new();
        for p in [place(PlaceKind::Folder, "mods"), place(PlaceKind::SdCard, "sd")] {
            let go = |hd: bool| {
                let (state, plan) = plan_for(&p, &m, &m.whole(hd), false, &none);
                let zips = zips_for(&m, &plan.from_zip, &d.join("cache"));
                let paths: Vec<PathBuf> = zips.iter().map(|z| d.join("zips").join(&z.name)).collect();
                install(&p, &m, &state, &plan, Some(&paths), &|_, _, _| {}, &AtomicBool::new(false)).unwrap();
                (zips.into_iter().map(|z| z.name).collect::<Vec<_>>(), actions_of(&plan))
            };
            let file = p.target(&m.mod_folder, path);
            assert_eq!(go(false).0, [m.zips[0].name.as_str()], "the box off: the mod alone");
            assert!(!file.exists());
            // a copy extracted by hand beside the mod goes when the release's comes (an SD card has one folder)
            let hand = d.join("mods/MHGU Definitive Edition HD");
            std::fs::create_dir_all(&hand).unwrap();
            assert_eq!(go(true), (vec!["hd.zip".to_string()], vec!["hd_textures".to_string()]), "the HD zip alone");
            assert_eq!(std::fs::read(&file).unwrap(), data);
            assert_eq!(hand.exists(), p.kind == PlaceKind::SdCard);
            assert!(plan_for(&p, &m, &m.whole(true), false, &none).1.is_empty());
            // damaged: its package alone is repaired
            std::fs::remove_file(&file).unwrap();
            assert_eq!(go(true).1, ["hd_textures"]);
            assert_eq!(go(false), (vec![], vec!["hd_textures".to_string()]), "nothing downloaded to take them out");
            assert!(!file.exists() && p.target(&m.mod_folder, "exefs/subsdk1").is_file());
        }
        std::fs::remove_dir_all(&d).unwrap();
    }

    #[test]
    fn a_hand_install_is_replaced_whole() {
        let d = tmp("hand");
        let m = fake(&d.join("zips"));
        let place = Place {
            kind: PlaceKind::Folder,
            name: String::new(),
            chip: String::new(),
            root: d.join("mods"),
            custom: true,
        };
        std::fs::create_dir_all(d.join("mods/MHGU Definitive Edition/romfs/old")).unwrap();
        std::fs::write(d.join("mods/MHGU Definitive Edition/romfs/old/leftover.arc"), "x").unwrap();
        let p = run(&place, &m, &d.join("zips"), &["monoblos"], false);
        assert!(p.replace_hand_install);
        assert!(!d.join("mods/MHGU Definitive Edition/romfs/old").exists());
        assert!(matches!(record::read(&place, "MHGU Definitive Edition"), State::Recorded(_)));
        std::fs::remove_dir_all(&d).unwrap();
    }

    #[test]
    fn the_folder_of_a_release_before_the_rename_goes() {
        let d = tmp("legacy");
        let m = fake(&d.join("zips"));
        let place = Place {
            kind: PlaceKind::Folder,
            name: String::new(),
            chip: String::new(),
            root: d.join("mods"),
            custom: true,
        };
        std::fs::create_dir_all(d.join("mods/MH4U Port/exefs")).unwrap();
        std::fs::write(d.join("mods/MH4U Port/exefs/subsdk1"), "v1.9.0").unwrap();
        let p = run(&place, &m, &d.join("zips"), &["monoblos"], false);
        assert!(p.replace_hand_install && p.legacy == [d.join("mods/MH4U Port")]);
        assert!(!d.join("mods/MH4U Port").exists(), "the old folder is gone");
        assert!(matches!(record::read(&place, "MHGU Definitive Edition"), State::Recorded(_)));
        assert!(plan_for(&place, &m, &set(&["monoblos"]), false, &BTreeSet::new()).1.is_empty());
        // one extracted by hand again later, beside a recorded install: the next install removes it
        std::fs::create_dir_all(d.join("mods/MH4U Port/exefs")).unwrap();
        let (_, p) = plan_for(&place, &m, &set(&["monoblos"]), false, &BTreeSet::new());
        assert!(!p.is_empty() && p.changes.is_empty() && !p.replace_hand_install);
        run(&place, &m, &d.join("zips"), &["monoblos"], false);
        assert!(!d.join("mods/MH4U Port").exists());
        // an SD card: the old data and IPS folders go, the exefs files are replaced
        let sd = Place {
            kind: PlaceKind::SdCard,
            name: String::new(),
            chip: String::new(),
            root: d.join("sd"),
            custom: true,
        };
        let a = d.join("sd/atmosphere");
        for f in ["contents/0100770008DD8000/romfs/nativeNX/mh4uport/monoblos.bin", "exefs_patches/MH4U Port/FB08.ips"]
        {
            std::fs::create_dir_all(a.join(f).parent().unwrap()).unwrap();
            std::fs::write(a.join(f), "v1.9.0").unwrap();
        }
        run(&sd, &m, &d.join("zips"), &["monoblos"], false);
        assert!(!a.join("contents/0100770008DD8000/romfs/nativeNX/mh4uport").exists());
        assert!(!a.join("exefs_patches/MH4U Port").exists());
        assert!(a.join("exefs_patches/MHGU Definitive Edition/FB08.ips").is_file());
        std::fs::remove_dir_all(&d).unwrap();
    }

    #[test]
    fn an_sd_card_keeps_other_mods() {
        let d = tmp("sd");
        let m = fake(&d.join("zips"));
        let place = Place {
            kind: PlaceKind::SdCard,
            name: String::new(),
            chip: String::new(),
            root: d.join("sd"),
            custom: true,
        };
        let other = d.join("sd/atmosphere/contents/0100770008DD8000/romfs/other_mod/file.bin");
        std::fs::create_dir_all(other.parent().unwrap()).unwrap();
        std::fs::write(&other, "theirs").unwrap();
        run(&place, &m, &d.join("zips"), &["gogmazios"], false);
        let a = d.join("sd/atmosphere");
        assert!(a.join("exefs_patches/MHGU Definitive Edition/FB08.ips").is_file());
        assert!(a.join("contents/0100770008DD8000/exefs/subsdk1").is_file());
        assert!(a.join("contents/0100770008DD8000/romfs/nativeNX/arc/stage/m28d/m28d.arc").is_file());
        run(&place, &m, &d.join("zips"), &[], true);
        assert!(other.is_file(), "another mod's file stays");
        let left = files(&a);
        assert_eq!(left, ["contents/0100770008DD8000/romfs/other_mod/file.bin"], "nothing of ours is left");
        std::fs::remove_dir_all(&d).unwrap();
    }

    #[test]
    fn a_zip_that_does_not_match_its_manifest_is_refused() {
        let d = tmp("bad");
        let m = fake(&d.join("zips"));
        let place = Place {
            kind: PlaceKind::Folder,
            name: String::new(),
            chip: String::new(),
            root: d.join("mods"),
            custom: true,
        };
        // a member the manifest does not list (a path that would escape is never listed: manifest.rs safe_path)
        let z = zipread::write(&[
            ("MHGU Definitive Edition/romfs/x.arc", b"x"),
            ("MHGU Definitive Edition/../../escape", b"x"),
        ]);
        let zip = d.join("zips").join(&m.zips[0].name);
        std::fs::write(&zip, z).unwrap();
        let (state, p) = plan_for(&place, &m, &set(&["monoblos"]), false, &BTreeSet::new());
        let never = AtomicBool::new(false);
        let e = install(&place, &m, &state, &p, Some(&[zip]), &|_, _, _| {}, &never).unwrap_err();
        assert!(e.contains("does not list"), "{e}");
        assert!(
            !d.join("mods/MHGU Definitive Edition").exists() && !d.join("escape").exists(),
            "nothing installed, nothing escaped"
        );
        assert!(files(&d.join("mods")).is_empty(), "no staging left");
        std::fs::remove_dir_all(&d).unwrap();
    }

    #[test]
    fn the_cache_keeps_only_the_installed_release() {
        let d = tmp("prune");
        for (dir, f) in
            [("1.9.0", "core-1.9.0.zip"), ("1.10.0", "core-1.10.0.zip"), ("1.11.0-pre.1", "a.zip"), ("notes", "x")]
        {
            std::fs::create_dir_all(d.join(dir)).unwrap();
            std::fs::write(d.join(dir).join(f), "12345").unwrap();
        }
        assert_eq!(prune_cache(&d, "1.10.0"), 10);
        assert!(
            d.join("1.10.0/core-1.10.0.zip").is_file() && d.join("notes/x").is_file(),
            "kept: this release, not a release"
        );
        assert!(!d.join("1.9.0").exists() && !d.join("1.11.0-pre.1").exists());
        assert_eq!(prune_cache(&d.join("missing"), "1.10.0"), 0);
        std::fs::remove_dir_all(&d).unwrap();
    }

    #[test]
    fn a_release_in_parts_is_fetched_and_installed_from_every_part() {
        let d = tmp("parts");
        let m = fake_parts(&d.join("rel/v1.10.0"), 2);
        releases_json(&m, &d.join("rel"));
        let src = Source::Local(d.join("rel"));
        let rel = src.releases().unwrap().remove(0);
        let last = std::cell::Cell::new(0);
        let zs = fetch(&src, &rel, &m, &m.zips, &d.join("cache"), &|done, _| last.set(done), &AtomicBool::new(false))
            .unwrap();
        assert_eq!((zs.len(), last.get()), (2, m.size()), "both parts, progress over both");
        let place = Place {
            kind: PlaceKind::Folder,
            name: String::new(),
            chip: String::new(),
            root: d.join("mods"),
            custom: true,
        };
        let p = run(&place, &m, &d.join("cache/1.10.0"), &["gogmazios", "monoblos"], false);
        let dir = d.join("mods/MHGU Definitive Edition");
        for n in &p.keep {
            for f in &m.package(n).unwrap().files {
                assert_eq!(std::fs::read(dir.join(&f.path)).unwrap(), format!("{} {}", n, f.path).into_bytes());
            }
        }
        std::fs::remove_dir_all(&d).unwrap();
    }

    #[test]
    fn fetch_uses_the_cache_and_checks_downloads() {
        let d = tmp("fetch");
        let m = fake(&d.join("rel/v1.10.0"));
        releases_json(&m, &d.join("rel"));
        let src = Source::Local(d.join("rel"));
        let rel = src.releases().unwrap().remove(0);
        let never = AtomicBool::new(false);
        let zs = fetch(&src, &rel, &m, &m.zips, &d.join("cache"), &|_, _| {}, &never).unwrap();
        assert_eq!(zs, [d.join("cache/1.10.0").join(&m.zips[0].name)]);
        let z = &zs[0];
        // cached: works without the release files
        std::fs::remove_dir_all(d.join("rel/v1.10.0")).unwrap();
        fetch(&src, &rel, &m, &m.zips, &d.join("cache"), &|_, _| {}, &never).unwrap();
        // a changed cached file is downloaded again, and the broken download refused
        std::fs::write(z, "tampered").unwrap();
        assert!(fetch(&src, &rel, &m, &m.zips, &d.join("cache"), &|_, _| {}, &never).is_err());
        std::fs::remove_dir_all(&d).unwrap();
    }
}
