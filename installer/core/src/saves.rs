//! The saves of the install places: finding them, the migration level each character carries, the release's ID
//! remaps (manifest `migrations`) and the cleaning of removed monsters' gear (manifest `cleaning`). Reading and writing
//! go through the vendored parser of MHGU_Editor (installer/vendor/mhgu-save: the save container, item stores,
//! equipment box and its all-copies write); every write is preceded by a snapshot of the whole save (every copy) in
//! the installer's backup folder, and every backup is kept.
//!
//! Offsets below are relative to a character base (MHGU_Editor docs/11-save-map.md, C): the reserved block of
//! sUserInfo (+0x3684..+0x43f8) sits at character offset 0x50BE; the core keeps the items-obtained bits of IDs 3008.. at
//! its sUserInfo +0x3700 (module/items.c) and its store at +0x3900 (module/save.c, notes/save-store.md).
//!
//! The migration level is the store's version-2 header word at +12 (version 1 has 0 there and no level; the core reads
//! both and migrates 1 -> 2 at character load). Steps above a character's level are applied in order, then its level is
//! the last step's. A store that is neither empty nor version 1 or 2 is another tool's data: never written.
//!
//! From core 3.0.0 (manifest `save_format`) everything the mod adds to a character lives in a file of its own,
//! `mhgu_de_<slot>.bin` beside `system` (notes/mod-save-format.md, modsave.rs). The installer then works on each
//! character as the game sees it: GU's slot with its file merged in (the store, the level and the gear included). What
//! a step or a cleaning changed, and a character whose GU bytes still hold the mod's things (a save from before 3.0.0,
//! one the game could not split, a restored backup), is written split: GU's slot vanilla, the rest in the file, in
//! every copy of the save. A character the installer has nothing to do for keeps both files as they are. A file that
//! cannot be read blocks the save (never overwritten).
//!
//! The equipment box's entries 2000..3999 (the 4000-entry box on PC and emulators) and My Sets 40..199 live in the
//! character's pair, `mhgu_de_<slot>_eq0.bin` / `_eq1.bin` (notes/mod-save-format.md "The equipment pair"): the view
//! takes the file `eq_pick` takes and merges it after the mod file, so steps and cleaning reach those entries and sets
//! as they reach the first 2000 and sets 0..39; a character written gets the pair's split first and its new file
//! before any other. A Switch's save (a JKSV / Checkpoint backup) has no pair, as the game there has none: nothing of
//! it is read or written.

use crate::i18n::{tr, trf};
use crate::modsave::{self as ms, Quest};
use crate::places::{Kind, Place, TITLE_ID};
use mhgu_save::equipment::{self as eq, Entry, Kind as EqKind, Owner};
use mhgu_save::items::{self, Store};
use mhgu_save::save::FILE_SIZE;
use mhgu_save::{Save, store};
use serde::Deserialize;
use std::collections::{BTreeMap, HashMap};
use std::path::{Path, PathBuf};

const RESERVED: usize = 0x50BE; // sUserInfo +0x3684
const STORE: usize = RESERVED + (0x3900 - 0x3684);
const STORE_SIZE: usize = 0x43F8 - 0x3900;
const STORE_MAGIC: u32 = 0x5334_484D; // "MH4S"
const STORE_HDR: usize = 16;
const STORE_REC: usize = 12;
const OBTAINED_EXT: usize = RESERVED + (0x3700 - 0x3684);
const OBTAINED_EXT_FIRST: u16 = 3008;
const OBTAINED_EXT_BITS: usize = 512 * 8;
const NONE: u16 = 0xFFFF;

/// The hunter box of a character as the game sees it: GU's 2000 entries, then the pair's `eq` (`ms::EQ_BYTES`, entry
/// 2000 first; empty when the pair is not read).
fn box_len(eq: &[u8]) -> usize {
    eq::BOX_N + eq.len() / eq::ENTRY
}

fn entry(s: &Save, base: usize, eq: &[u8], i: usize) -> Entry {
    match i.checked_sub(eq::BOX_N) {
        None => eq::get(s, base, Owner::Hunter, i),
        Some(j) => Entry { raw: eq[eq::ENTRY * j..eq::ENTRY * (j + 1)].try_into().unwrap() },
    }
}

fn set_entry(s: &mut Save, base: usize, eq: &mut [u8], i: usize, e: &Entry) {
    match i.checked_sub(eq::BOX_N) {
        None => eq::set(s, base, Owner::Hunter, i, e),
        Some(j) => eq[eq::ENTRY * j..eq::ENTRY * (j + 1)].copy_from_slice(&e.raw),
    }
}

// ------------------------------------------------------------------------------------------ manifest data

/// One migration step of the manifest (tools/release.py from migrations.toml): old -> new IDs.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Eq)]
pub struct Step {
    pub step: u32,
    #[serde(default)]
    pub release: String,
    /// item IDs (box, pouch, loadouts, items obtained, decorations in gear)
    #[serde(default)]
    pub items: Vec<(u16, u16)>,
    /// armor IDs (an armor series record: every part of the series, and layered looks)
    #[serde(default)]
    pub armor: Vec<(u16, u16)>,
    /// weapon class, old ID, new ID
    #[serde(default)]
    pub weapons: Vec<(u8, u16, u16)>,
    /// decorations are items: as `items`
    #[serde(default)]
    pub decorations: Vec<(u16, u16)>,
    /// quest IDs (cleared flags): not done by this installer, a step with some cannot be applied
    #[serde(default)]
    pub quests: Vec<(u32, u32)>,
    /// save slots (hunt tallies): not done by this installer, a step with some cannot be applied
    #[serde(default)]
    pub save_slots: Vec<(u16, u16)>,
}

impl Step {
    pub fn supported(&self) -> bool {
        self.quests.is_empty() && self.save_slots.is_empty()
    }
}

/// What a package owns in a save (manifest `cleaning`): its items (inclusive ranges: materials, decorations), its
/// armor series IDs and its weapons (class, ID).
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Eq)]
pub struct Owned {
    #[serde(default)]
    pub items: Vec<(u16, u16)>,
    #[serde(default)]
    pub armor: Vec<u16>,
    #[serde(default)]
    pub weapons: Vec<(u8, u16)>,
}

impl Owned {
    pub fn add(&mut self, o: &Owned) {
        self.items.extend(&o.items);
        self.armor.extend(&o.armor);
        self.weapons.extend(&o.weapons);
    }
    fn item(&self, id: u16) -> bool {
        id != 0 && self.items.iter().any(|&(a, b)| (a..=b).contains(&id))
    }
    fn gear(&self, e: &Entry) -> bool {
        match e.kind() {
            k if k.is_armor() => self.armor.contains(&e.id()),
            EqKind::Weapon(c) => self.weapons.contains(&(c, e.id())),
            _ => false,
        }
    }
    pub fn is_empty(&self) -> bool {
        self.items.is_empty() && self.armor.is_empty() && self.weapons.is_empty()
    }
}

/// The migration steps of a manifest, in order.
pub fn steps(m: &crate::manifest::Manifest) -> Result<Vec<Step>, String> {
    let mut v: Vec<Step> = m
        .migrations
        .iter()
        .map(|j| serde_json::from_value(j.clone()).map_err(|e| trf("Invalid manifest: {}", &[&e])))
        .collect::<Result<_, _>>()?;
    v.sort_by_key(|s| s.step);
    Ok(v)
}

/// What package `name` owns in a save, from the manifest.
pub fn owned(m: &crate::manifest::Manifest, name: &str) -> Owned {
    m.cleaning.get(name).and_then(|j| serde_json::from_value(j.clone()).ok()).unwrap_or_default()
}

// ------------------------------------------------------------------------------------------ the store

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum StoreState {
    Empty,
    V1,
    V2(u32),
    /// another tool's data or a newer format: left alone
    Foreign,
}

fn fnv(mut h: u32, b: &[u8]) -> u32 {
    for &x in b {
        h = (h ^ x as u32).wrapping_mul(16_777_619);
    }
    h
}

fn store_records(b: &[u8]) -> usize {
    let n = u16::from_le_bytes([b[6], b[7]]) as usize;
    n.min((STORE_SIZE - STORE_HDR) / STORE_REC)
}

/// The check word: v1 = FNV-1a of version + count and the records (module/save.c), v2 = of version + count, the level
/// and the records.
fn check_word(b: &[u8], version: u16) -> u32 {
    let n = store_records(b);
    let h = fnv(2_166_136_261, &b[4..8]);
    let h = if version >= 2 { fnv(h, &b[12..16]) } else { h };
    fnv(h, &b[STORE_HDR..STORE_HDR + n * STORE_REC])
}

pub fn store_state(s: &Save, base: usize) -> StoreState {
    let b = s.get(base + STORE, STORE_SIZE);
    let w = |o: usize| u32::from_le_bytes(b[o..o + 4].try_into().unwrap());
    if w(0) == 0 {
        return if b.iter().all(|&x| x == 0) { StoreState::Empty } else { StoreState::Foreign };
    }
    let version = u16::from_le_bytes([b[4], b[5]]);
    let n = u16::from_le_bytes([b[6], b[7]]) as usize;
    if w(0) != STORE_MAGIC || n > (STORE_SIZE - STORE_HDR) / STORE_REC || w(8) != check_word(b, version) {
        return StoreState::Foreign;
    }
    match version {
        1 if w(12) == 0 => StoreState::V1,
        2 => StoreState::V2(w(12)),
        _ => StoreState::Foreign,
    }
}

/// The character's migration level, None when its store is another tool's.
pub fn level(s: &Save, base: usize) -> Option<u32> {
    match store_state(s, base) {
        StoreState::Empty | StoreState::V1 => Some(0),
        StoreState::V2(l) => Some(l),
        StoreState::Foreign => None,
    }
}

/// Write the level: the store becomes version 2 (an empty one gets a header without records).
fn set_level(s: &mut Save, base: usize, level: u32) {
    let mut b = s.get(base + STORE, STORE_SIZE).to_vec();
    if store_state(s, base) == StoreState::Empty {
        b[0..4].copy_from_slice(&STORE_MAGIC.to_le_bytes());
        b[6..8].copy_from_slice(&0u16.to_le_bytes());
    }
    b[4..6].copy_from_slice(&2u16.to_le_bytes());
    b[12..16].copy_from_slice(&level.to_le_bytes());
    let c = check_word(&b, 2);
    b[8..12].copy_from_slice(&c.to_le_bytes());
    s.put(base + STORE, &b);
}

// ------------------------------------------------------------------------------------------ remaps

fn obtained(s: &Save, base: usize, id: u16) -> bool {
    if id < OBTAINED_EXT_FIRST {
        id > 0 && s.bit(base + items::OBTAINED, id as usize)
    } else {
        let k = (id - OBTAINED_EXT_FIRST) as usize;
        k < OBTAINED_EXT_BITS && s.bit(base + OBTAINED_EXT, k)
    }
}

fn set_obtained(s: &mut Save, base: usize, id: u16, v: bool) {
    if id == 0 {
    } else if id < OBTAINED_EXT_FIRST {
        s.set_bit(base + items::OBTAINED, id as usize, v);
    } else if ((id - OBTAINED_EXT_FIRST) as usize) < OBTAINED_EXT_BITS {
        s.set_bit(base + OBTAINED_EXT, (id - OBTAINED_EXT_FIRST) as usize, v);
    }
}

/// What a migration or a cleaning changed in one character.
#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub struct Counts {
    pub items: usize,
    pub gear: usize,
    pub worn: usize,
    pub sets: usize,
    pub layered: usize,
}

impl Counts {
    pub fn add(&mut self, o: &Counts) {
        self.items += o.items;
        self.gear += o.gear;
        self.worn += o.worn;
        self.sets += o.sets;
        self.layered += o.layered;
    }
    pub fn total(&self) -> usize {
        self.items + self.gear + self.worn + self.sets + self.layered
    }
}

fn map_items(s: &mut Save, base: usize, map: &HashMap<u16, u16>, n: &mut Counts) {
    for store in [Store::Box, Store::Pouch] {
        let mut v = items::all(s, base, store);
        let mut hit = false;
        for st in v.iter_mut().filter(|st| map.contains_key(&st.id)) {
            st.id = map[&st.id];
            n.items += 1;
            hit = true;
        }
        if hit {
            items::set_all(s, base, store, &v);
        }
    }
    for k in 0..items::LOADOUT_N {
        let mut l = items::loadout(s, base, k);
        let mut hit = false;
        for it in l.items.iter_mut().filter(|(id, _)| map.contains_key(id)) {
            it.0 = map[&it.0];
            n.items += 1;
            hit = true;
        }
        if hit {
            items::set_loadout(s, base, k, &l);
        }
    }
    let had: Vec<(u16, u16)> = map.iter().filter(|(o, _)| obtained(s, base, **o)).map(|(o, n)| (*o, *n)).collect();
    for &(o, _) in &had {
        set_obtained(s, base, o, false);
    }
    for &(_, nw) in &had {
        set_obtained(s, base, nw, true);
    }
    n.items += had.len();
}

/// The item box's slots 2300..4599 (`ms::EXT_BYTES`, from the mod file): each stack whose ID `f` maps gets the new
/// ID, 0 = the stack goes. GU's sort closes the gaps in the game.
fn map_ext(ext: &mut [u8], n: &mut Counts, f: impl Fn(u16) -> Option<u16>) {
    for st in ext.as_chunks_mut::<4>().0 {
        let id = u16::from_le_bytes([st[0], st[1]]);
        if let Some(nw) = f(id).filter(|_| id != 0) {
            st[..2].copy_from_slice(&nw.to_le_bytes());
            if nw == 0 {
                st[2..].fill(0);
            }
            n.items += 1;
        }
    }
}

/// Apply one step to one character (`eq`: its box entries 2000.., `box_len`; `sets`: its My Sets 40.., `ms::EQ_SET`
/// each).
fn apply_step(s: &mut Save, base: usize, eq: &mut [u8], sets: &mut [u8], st: &Step, n: &mut Counts) {
    let items_map: HashMap<u16, u16> = st.items.iter().chain(&st.decorations).copied().collect();
    let armor: HashMap<u16, u16> = st.armor.iter().copied().collect();
    let weapons: HashMap<(u8, u16), u16> = st.weapons.iter().map(|&(c, o, nw)| ((c, o), nw)).collect();
    if !items_map.is_empty() {
        map_items(s, base, &items_map, n);
    }
    for i in 0..box_len(eq) {
        let mut e = entry(s, base, eq, i);
        if e.is_empty() {
            continue;
        }
        let before = e.clone();
        let id = e.id();
        let new_id = match e.kind() {
            k if k.is_armor() => armor.get(&id).copied(),
            EqKind::Weapon(c) => weapons.get(&(c, id)).copied(),
            _ => None,
        };
        if let Some(v) = new_id {
            e.raw[2..4].copy_from_slice(&v.to_le_bytes());
        }
        if let Some(&v) = armor.get(&e.transmog()).filter(|_| e.transmog() != 0) {
            e.set_transmog(v, e.transmog_level());
            n.layered += 1;
        }
        for (k, d) in e.decos().into_iter().enumerate() {
            if let Some(&v) = items_map.get(&d) {
                e.set_deco(k, v);
            }
        }
        if e != before {
            n.gear += 1;
            set_entry(s, base, eq, i, &e);
        }
    }
    // My Sets keep copies of their pieces' decorations
    for k in 0..eq::MY_SETS_N {
        let rec = base + eq::MY_SETS + eq::MY_SET * k + 0x3E;
        for j in 0..21 {
            let d = s.u16(rec + 2 * j);
            if let Some(&v) = items_map.get(&d) {
                s.set_u16(rec + 2 * j, v);
                n.sets += 1;
            }
        }
    }
    for set in sets.as_chunks_mut::<{ ms::EQ_SET }>().0 {
        for d in set[ms::EQ_SET_DECO..ms::EQ_SET_DECO + 42].as_chunks_mut::<2>().0 {
            if let Some(&v) = items_map.get(&u16::from_le_bytes(*d)) {
                *d = v.to_le_bytes();
                n.sets += 1;
            }
        }
    }
}

// ------------------------------------------------------------------------------------------ cleaning

/// What happens to the gear of the monsters that leave (their models leave with them; their records and items stay
/// readable, the core always installs every data file).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Clean {
    /// Their items, armor, weapons and decorations removed from the boxes, pouch, loadouts and gear.
    RemoveAll,
    /// Only the pieces worn now are deleted (data loss); the boxes keep the rest.
    RemoveWorn,
    /// Worn pieces taken off, My Sets entries cleared: nothing deleted.
    Unequip,
}

/// Clean one character of what `o` owns (`eq`: its box entries 2000.., `box_len`; `sets`: its My Sets 40..,
/// `ms::EQ_SET` each). Layered looks of their armor go back to the own look in every mode; a worn weapon of theirs is
/// swapped for another weapon of the box (a hunter always holds one): Err when there is none.
fn clean_character(
    s: &mut Save,
    base: usize,
    eq: &mut [u8],
    sets: &mut [u8],
    o: &Owned,
    mode: Clean,
    n: &mut Counts,
) -> Result<(), String> {
    let len = box_len(eq);
    let theirs: Vec<bool> = (0..len).map(|i| o.gear(&entry(s, base, eq, i))).collect();
    let delete: Vec<bool> = match mode {
        Clean::RemoveAll => theirs.clone(),
        Clean::RemoveWorn => {
            let worn: Vec<usize> = (0..7).map(|k| s.u16(base + eq::WORN + 2 * k) as usize).collect();
            (0..len).map(|i| theirs[i] && worn.contains(&i)).collect()
        }
        Clean::Unequip => vec![false; len],
    };
    // worn: armor off, weapon swapped
    for k in 0..7 {
        let at = base + eq::WORN + 2 * k;
        let i = s.u16(at);
        if i == NONE || !theirs.get(i as usize).copied().unwrap_or(false) {
            continue;
        }
        let new = if k == 0 {
            let cur = entry(s, base, eq, i as usize).kind();
            let ok = |j: usize, same: bool| {
                let e = entry(s, base, eq, j);
                matches!(e.kind(), EqKind::Weapon(_)) && !theirs[j] && (!same || e.kind() == cur)
            };
            let j = (0..len).find(|&j| ok(j, true)).or_else(|| (0..len).find(|&j| ok(j, false)));
            j.map(|j| j as u16)
                .ok_or_else(|| tr("The hunter holds a weapon that leaves, and the box has no other weapon"))?
        } else {
            NONE
        };
        s.set_u16(at, new);
        n.worn += 1;
    }
    // My Sets: their pieces cleared (with the piece's decoration copies)
    for k in 0..eq::MY_SETS_N {
        let rec = base + eq::MY_SETS + eq::MY_SET * k;
        for j in 0..7 {
            let i = s.u16(rec + 0x30 + 2 * j);
            if i != NONE && theirs.get(i as usize).copied().unwrap_or(false) {
                s.set_u16(rec + 0x30 + 2 * j, NONE);
                for d in 0..3 {
                    s.set_u16(rec + 0x3E + 6 * j + 2 * d, 0);
                }
                n.sets += 1;
            }
        }
    }
    // a set all zero is empty (not stored in the pair): its zeros name no entry 0
    for set in sets.as_chunks_mut::<{ ms::EQ_SET }>().0.iter_mut().filter(|set| set.iter().any(|&x| x != 0)) {
        for j in 0..7 {
            let at = ms::EQ_SET_IDX + 2 * j;
            let i = u16::from_le_bytes([set[at], set[at + 1]]);
            if i != NONE && theirs.get(i as usize).copied().unwrap_or(false) {
                set[at..at + 2].copy_from_slice(&NONE.to_le_bytes());
                set[ms::EQ_SET_DECO + 6 * j..ms::EQ_SET_DECO + 6 * j + 6].fill(0);
                n.sets += 1;
            }
        }
    }
    // the box: deleted pieces, layered looks, (RemoveAll) their decorations
    for (i, &del) in delete.iter().enumerate() {
        let mut e = entry(s, base, eq, i);
        if e.is_empty() {
            continue;
        }
        if del {
            set_entry(s, base, eq, i, &Entry { raw: [0; eq::ENTRY] });
            n.gear += 1;
            continue;
        }
        let before = e.clone();
        if e.transmog() != 0 && o.armor.contains(&e.transmog()) {
            e.set_transmog(0, 1);
            n.layered += 1;
        }
        if mode == Clean::RemoveAll {
            for k in (0..3).rev() {
                if o.item(e.decos()[k]) {
                    e.remove_deco(k);
                }
            }
        }
        if e != before {
            set_entry(s, base, eq, i, &e);
            if mode == Clean::RemoveAll {
                n.gear += 1;
            }
        }
    }
    if mode == Clean::RemoveAll {
        for store in [Store::Box, Store::Pouch] {
            let mut v = items::all(s, base, store);
            let before = v.len() - v.iter().filter(|st| o.item(st.id)).count();
            n.items += v.len() - before;
            v.retain(|st| !o.item(st.id));
            items::set_all(s, base, store, &v);
        }
        for k in 0..items::LOADOUT_N {
            let mut l = items::loadout(s, base, k);
            let mut hit = false;
            for it in l.items.iter_mut().filter(|(id, _)| o.item(*id)) {
                *it = (0, 0);
                n.items += 1;
                hit = true;
            }
            if hit {
                items::set_loadout(s, base, k, &l);
            }
        }
    }
    Ok(())
}

// ------------------------------------------------------------------------------------------ the mod's save files

/// The release's save format (manifest `save_format`, core 3.0.0): the quest list entries that are the mod's. None: a
/// release from before the mod's own save files (GU's file holds everything, mod files are not read).
pub fn format(m: &crate::manifest::Manifest) -> Option<Vec<Quest>> {
    #[derive(Deserialize)]
    struct Format {
        version: u32,
        quests: Vec<(u32, u32)>,
    }
    let f: Format = serde_json::from_value(m.save_format.clone()?).ok()?;
    (f.version == 1).then(|| f.quests.into_iter().map(|(index, id)| Quest { index, id }).collect())
}

/// The mod's file of character `slot` (0-based).
pub fn mod_file(slot: usize) -> String {
    format!("mhgu_de_{}.bin", slot + 1)
}

/// The equipment pair's file `which` (0, 1) of character `slot` (0-based).
fn eq_file(slot: usize, which: usize) -> String {
    format!("mhgu_de_{}_eq{which}.bin", slot + 1)
}

/// One character of an opened save.
#[derive(Clone, Debug, Default)]
struct SlotView {
    slot: usize,
    /// GU's bytes of the character, as on disk
    raw: Vec<u8>,
    /// its mod file beside the opened file, as on disk, and the file's header
    file: Option<Vec<u8>>,
    header: Option<ms::Header>,
    /// the file was merged into the view (the game would merge it)
    merged: bool,
    /// the merge's records without a place: the next split writes them back
    aside: Vec<u8>,
    /// the item box's slots 2300..4599 from the file (`ms::EXT_BYTES`; empty when not merged)
    ext: Vec<u8>,
    /// the equipment pair as the game reads it (None: not read, a Switch's save or a release before the mod's files):
    /// which file it takes and where the next write goes, the taken file as on disk, the box's entries 2000..3999
    /// merged into the view (`ms::EQ_BYTES`, zeros without a taken file; empty when not read) and My Sets 40..199
    /// (`ms::EQ_SET_BYTES`, the same; apart from `eq`, which `box_len` reads)
    eq_pick: Option<ms::EqPick>,
    eq_taken: Option<Vec<u8>>,
    eq: Vec<u8>,
    eq_sets: Vec<u8>,
}

/// A save as the game sees it: `view` has every character's mod file merged in; `disk` is GU's file as read.
struct View {
    view: Save,
    disk: Save,
    loc: store::Location,
    slots: Vec<SlotView>,
}

/// `pair`: whether the game reads the equipment pair (not on a Switch).
fn open_view(f: &Path, q: Option<&[Quest]>, pair: bool) -> Result<View, String> {
    let (disk, loc) = open(f)?;
    let mut view = disk.clone();
    let dir = f.parent().map(Path::to_path_buf).unwrap_or_default();
    let mut slots = vec![];
    for slot in (0..3).filter(|&k| disk.slot_used(k)) {
        let base = disk.base(slot);
        let mut v = SlotView { slot, raw: disk.get(base, ms::SLOT_SIZE).to_vec(), ..Default::default() };
        // where the mod file's merge put the hunter box's pieces back: My Sets 40.. follow them as sets 0..39 do
        let mut moved = vec![];
        let p = dir.join(mod_file(slot));
        if let Some(q) = q
            && p.is_file()
        {
            let b = std::fs::read(&p).map_err(|e| trf("{} cannot be read ({})", &[&p.display(), &e]))?;
            let h = ms::parse(&b).ok_or_else(|| {
                trf("character {}: the mod's save file is damaged or from a newer release", &[&(slot + 1)])
            })?;
            // the game merges a file its character links to, or one beside a restored backup that still holds
            // added things (D11); a "full" character (its last file write failed) and another character's file not
            let take = match ms::link(&v.raw) {
                Some(l) => l.state == ms::SPLIT && l.id == h.link,
                None => ms::holds_added(&v.raw, q),
            };
            if take {
                let mut s = v.raw.clone();
                let (st, aside, ext) = ms::merge(&mut s, &b, q).expect("parsed");
                moved = st.gear_moved;
                view.put(base, &s);
                v.merged = true;
                v.aside = aside;
                v.ext = ext;
            } else if ms::link(&v.raw)
                .is_some_and(|l| l.state == ms::FULL_EXT && l.id == h.link && l.generation == h.generation)
            {
                // full: GU's slot holds everything but the item box's slots 2300.., which only that file holds
                v.ext = ms::merge(&mut v.raw.clone(), &b, q).expect("parsed").2;
            }
            v.header = Some(h);
            v.file = Some(b);
        }
        if q.is_some() && pair {
            // the pair after the mod file, picked on GU's slot as on disk (savefile.c eq_read, parse_pair)
            let mut files = [None, None];
            for (w, b) in files.iter_mut().enumerate() {
                let p = dir.join(eq_file(slot, w));
                if p.is_file() {
                    *b = Some(std::fs::read(&p).map_err(|e| trf("{} cannot be read ({})", &[&p.display(), &e]))?);
                }
            }
            let pick = ms::eq_pick(&v.raw, [files[0].as_deref(), files[1].as_deref()]);
            if pick.blocked {
                return Err(trf(
                    "character {}: the mod's save file is damaged or from a newer release",
                    &[&(slot + 1)],
                ));
            }
            v.eq = vec![0; ms::EQ_BYTES];
            v.eq_sets = vec![0; ms::EQ_SET_BYTES];
            if let Some(k) = pick.pick {
                let mut s = view.get(base, ms::SLOT_SIZE).to_vec();
                let mut data = ms::eq_merge(&mut s, files[k].as_deref().expect("picked"), &moved).expect("picked").1;
                v.eq_sets = data.split_off(ms::EQ_BYTES);
                v.eq = data;
                view.put(base, &s);
                v.eq_taken = files[k].take();
            }
            v.eq_pick = Some(pick);
        }
        slots.push(v);
    }
    view.commit();
    Ok(View { view, disk, loc, slots })
}

/// A character whose GU bytes still hold the mod's things, which a split can take out: a save from before 3.0.0, one
/// whose last file write failed ("full"), a restored backup. A split one with its file is left to the game (what the
/// budget left in GU's slot stays there).
fn needs_split(v: &SlotView, merged_slot: &[u8], q: &[Quest]) -> bool {
    let split = v.merged && ms::link(&v.raw).is_some_and(|l| l.state == ms::SPLIT);
    !split
        && ms::holds_added(&v.raw, q)
        && ms::split(&mut merged_slot.to_vec(), Some(&v.ext), q, 0, 0, &v.aside, ms::FILE_SIZE, false).is_some()
}

/// The link and generation the next file of `v` gets: the character's own link, else its file's (a restored backup),
/// else a new one.
fn link_for(v: &SlotView) -> (u32, u32) {
    let own = ms::link(&v.raw);
    let id = own.map(|l| l.id).filter(|&id| id != 0).or(v.header.filter(|_| v.merged).map(|h| h.link)).unwrap_or_else(
        || {
            use std::hash::{BuildHasher, Hasher};
            let mut h = std::collections::hash_map::RandomState::new().build_hasher();
            h.write(stamp().as_bytes());
            h.finish() as u32 | 1
        },
    );
    let generation = own.map_or(0, |l| l.generation).max(v.header.map_or(0, |h| h.generation)) + 1;
    (id, generation)
}

// ------------------------------------------------------------------------------------------ saves on disk

/// A save found in a place.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Found {
    /// the file opened (its copies are found from it, store.rs Location)
    pub file: PathBuf,
    /// "Ryujinx · 0000000000000002", "Eden · user 1", "SD card · JKSV …"
    pub label: String,
    /// a Switch backup tool's folder: the migrated copy goes into a new backup folder beside it
    pub backup_tool: Option<&'static str>,
}

fn is_save(p: &Path) -> bool {
    p.metadata().is_ok_and(|m| m.is_file() && m.len() == FILE_SIZE as u64)
}

fn sorted_dirs(p: &Path) -> Vec<PathBuf> {
    let Ok(rd) = std::fs::read_dir(p) else { return vec![] };
    let mut v: Vec<PathBuf> = rd.flatten().map(|e| e.path()).filter(|p| p.is_dir()).collect();
    v.sort();
    v
}

fn name_of(p: &Path) -> String {
    p.file_name().map(|n| n.to_string_lossy().into_owned()).unwrap_or_default()
}

/// `system` files of the right size under `root`, at most `depth` folders down; a `1/` copy is left out when its `0/`
/// sibling is there (one save).
fn walk_saves(root: &Path, depth: usize) -> Vec<PathBuf> {
    let mut out = vec![];
    let mut stack = vec![(root.to_path_buf(), 0)];
    while let Some((d, k)) = stack.pop() {
        for sub in sorted_dirs(&d) {
            if k < depth {
                stack.push((sub, k + 1));
            }
        }
        let f = d.join("system");
        if is_save(&f) {
            out.push(f);
        }
    }
    out.retain(|p| {
        let commit = p.parent().and_then(|d| d.file_name()).is_some_and(|n| n == "1");
        !(commit && p.parent().and_then(|d| d.parent()).is_some_and(|d| is_save(&d.join("0/system"))))
    });
    out.sort();
    out
}

/// The recomp's save folder: `SaveLocation` of mhgurecomp.ini when set, else %APPDATA%\MHGURecomp\save /
/// ~/.local/share/MHGURecomp/save.
fn recomp_saves(root: &Path) -> PathBuf {
    if let Ok(t) = std::fs::read_to_string(root.join("mhgurecomp.ini"))
        && let Some(v) = t.lines().find_map(|l| {
            l.trim().strip_prefix("SaveLocation").map(|r| r.trim_start_matches([' ', '=']).trim().to_string())
        })
        && !v.is_empty()
    {
        return PathBuf::from(v);
    }
    let base = if cfg!(windows) { dirs::config_dir() } else { dirs::data_dir() };
    base.unwrap_or_default().join("MHGURecomp/save")
}

/// Every save of a place: Ryujinx `bis/user/save/<id>/0/system`, the yuzu family's
/// `nand/user/save/0000000000000000/<user>/0100770008DD8000/system`, the recomp's save folder, an SD card's newest JKSV /
/// Checkpoint backup of MHGU; a folder place has none.
pub fn find(p: &Place) -> Vec<Found> {
    let found = |file: PathBuf, label: String| Found { file, label, backup_tool: None };
    match p.kind {
        Kind::Ryujinx => sorted_dirs(&p.root.join("bis/user/save"))
            .into_iter()
            .map(|d| (d.join("0/system"), name_of(&d)))
            .filter(|(f, _)| is_save(f))
            .map(|(f, id)| found(f, format!("{} · {id}", p.full_name())))
            .collect(),
        Kind::Yuzu => sorted_dirs(&p.root.join("nand/user/save/0000000000000000"))
            .into_iter()
            .map(|u| (u.join(TITLE_ID).join("system"), name_of(&u)))
            .filter(|(f, _)| is_save(f))
            .map(|(f, u)| found(f, format!("{} · {}", p.full_name(), &u[..u.len().min(8)])))
            .collect(),
        Kind::Recomp => walk_saves(&recomp_saves(&p.root), 3).into_iter().map(|f| found(f, p.full_name())).collect(),
        Kind::SdCard => {
            let mut out = vec![];
            for (tool, dir) in [("JKSV", p.root.join("JKSV")), ("Checkpoint", p.root.join("switch/Checkpoint/saves"))] {
                for game in sorted_dirs(&dir).into_iter().filter(|g| {
                    let n = name_of(g).to_lowercase();
                    n.contains("monster hunter") || n.contains(&TITLE_ID.to_lowercase())
                }) {
                    // the newest backup (folder time), not one made by this installer already
                    let newest = sorted_dirs(&game)
                        .into_iter()
                        .filter(|b| is_save(&b.join("system")) && !name_of(b).contains("MHGU Definitive Edition"))
                        .max_by_key(|b| b.metadata().and_then(|m| m.modified()).ok());
                    if let Some(b) = newest {
                        out.push(Found {
                            file: b.join("system"),
                            label: format!("{} · {tool} · {}", p.full_name(), name_of(&b)),
                            backup_tool: Some(tool),
                        });
                    }
                }
            }
            out
        }
        Kind::Folder => vec![],
    }
}

/// What a save needs, read without writing.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Need {
    Nothing,
    /// the characters with work
    Migrate(Vec<Work>),
    /// cannot be migrated: why
    Blocked(String),
}

/// One character's work.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Work {
    /// 1-based
    pub slot: usize,
    /// the steps to apply (their numbers)
    pub steps: Vec<u32>,
    /// the mod's things move out of GU's file into the character's own file (modsave.rs)
    pub split: bool,
}

impl Need {
    /// whether some character's steps are to apply (not only splits)
    pub fn steps(&self) -> bool {
        matches!(self, Need::Migrate(v) if v.iter().any(|w| !w.steps.is_empty()))
    }
    /// whether some character is to be split
    pub fn split(&self) -> bool {
        matches!(self, Need::Migrate(v) if v.iter().any(|w| w.split))
    }
}

fn open(f: &Path) -> Result<(Save, store::Location), String> {
    store::open(f).map(|(s, l, _)| (s, l)).map_err(|e| trf("{} cannot be read ({})", &[&f.display(), &e]))
}

/// What `f` needs for `steps` (sorted) and the release's save format `q` (`format`).
pub fn need(f: &Found, steps: &[Step], q: Option<&[Quest]>) -> Need {
    if steps.is_empty() && q.is_none() {
        return Need::Nothing;
    }
    let v = match open_view(&f.file, q, f.backup_tool.is_none()) {
        Ok(x) => x,
        Err(e) => return Need::Blocked(e),
    };
    let s = &v.view;
    let mut out = vec![];
    for sv in &v.slots {
        let slot = sv.slot;
        let Some(l) = level(s, s.base(slot)) else {
            return Need::Blocked(trf(
                "character {} holds another tool's data where the mod keeps its own",
                &[&(slot + 1)],
            ));
        };
        if steps.last().is_some_and(|st| st.step < l) {
            return Need::Blocked(trf("character {} was migrated by a newer release", &[&(slot + 1)]));
        }
        let todo: Vec<&Step> = steps.iter().filter(|st| st.step > l).collect();
        if let Some(bad) = todo.iter().find(|st| !st.supported()) {
            return Need::Blocked(trf("step {} needs a newer installer", &[&bad.step]));
        }
        let split = q.is_some_and(|q| needs_split(sv, s.get(s.base(slot), ms::SLOT_SIZE), q));
        if !todo.is_empty() || split {
            out.push(Work { slot: slot + 1, steps: todo.iter().map(|st| st.step).collect(), split });
        }
    }
    if out.is_empty() { Need::Nothing } else { Need::Migrate(out) }
}

/// A timestamp for backup folders: "2026-11-09_154200" (UTC).
pub fn stamp() -> String {
    let secs = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.as_secs()).unwrap_or(0);
    let (days, rem) = (secs / 86_400, secs % 86_400);
    // civil from days (H. Hinnant)
    let z = days as i64 + 719_468;
    let era = z.div_euclid(146_097);
    let doe = z - era * 146_097;
    let yoe = (doe - doe / 1460 + doe / 36_524 - doe / 146_096) / 365;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let d = doy - (153 * mp + 2) / 5 + 1;
    let m = if mp < 10 { mp + 3 } else { mp - 9 };
    let y = yoe + era * 400 + i64::from(m <= 2);
    format!("{y:04}-{m:02}-{d:02}_{:02}{:02}{:02}", rem / 3600, rem / 60 % 60, rem % 60)
}

/// What was done to one save.
#[derive(Clone, Debug, Default)]
pub struct Done {
    pub counts: Counts,
    /// characters written split (the mod's things in their own file)
    pub split: usize,
    /// the snapshot taken before writing
    pub backup: Option<PathBuf>,
    /// a Switch backup migrated: the new backup folder written beside it
    pub new_backup: Option<PathBuf>,
}

/// Migrate (`steps`, sorted) and clean (`clean`) save `f`, and split it for the release's save format `q`, writing
/// every copy (GU's files and the mod's) after a snapshot into `backups/<save>-<hash>/<stamp>-<release>/`. A Switch
/// backup (JKSV / Checkpoint) is not changed: the result goes into a new backup folder beside it. Nothing is written
/// when there is nothing to change.
pub fn apply(
    f: &Found,
    steps: &[Step],
    clean: Option<(&Owned, Clean)>,
    backups: &Path,
    release: &str,
    q: Option<&[Quest]>,
) -> Result<Done, String> {
    if let Need::Blocked(why) = need(f, steps, q) {
        return Err(why);
    }
    let View { view: mut s, disk, mut loc, slots } = open_view(&f.file, q, f.backup_tool.is_none())?;
    let mut out = disk.clone();
    // (file name, bytes), written in this order before GU's file
    let mut files: Vec<(String, Vec<u8>)> = vec![];
    let mut done = Done::default();
    for sv in &slots {
        let slot = sv.slot;
        let base = s.base(slot);
        let before = s.get(base, ms::SLOT_SIZE).to_vec();
        let mut ext = sv.ext.clone();
        let mut eq = sv.eq.clone();
        let mut sets = sv.eq_sets.clone();
        let lv = level(&s, base).unwrap_or(0);
        let todo: Vec<&Step> = steps.iter().filter(|st| st.step > lv).collect();
        for st in &todo {
            apply_step(&mut s, base, &mut eq, &mut sets, st, &mut done.counts);
            let m: HashMap<u16, u16> = st.items.iter().chain(&st.decorations).copied().collect();
            map_ext(&mut ext, &mut done.counts, |id| m.get(&id).copied());
        }
        if let Some(last) = todo.last() {
            set_level(&mut s, base, last.step);
        }
        if let Some((o, mode)) = clean.filter(|(o, _)| !o.is_empty()) {
            clean_character(&mut s, base, &mut eq, &mut sets, o, mode, &mut done.counts)
                .map_err(|e| trf("character {}: {}", &[&(slot + 1), &e]))?;
            if mode == Clean::RemoveAll {
                map_ext(&mut ext, &mut done.counts, |id| o.item(id).then_some(0));
            }
        }
        let after = s.get(base, ms::SLOT_SIZE).to_vec();
        let Some(q) = q else {
            out.put(base, &after); // a release from before the mod's files: GU's file holds everything
            continue;
        };
        if after == before && ext == sv.ext && eq == sv.eq && sets == sv.eq_sets && !needs_split(sv, &after, q) {
            continue; // GU's slot and the files stay as they are
        }
        let (link, generation) = link_for(sv);
        let mut g = after.clone();
        if let Some(pick) = sv.eq_pick {
            // the pair's split first, as the game's save (savefile.c eq_write): GU's slot keeps no box index past
            // 1999 and the main split never sees one. Its file goes to the one not taken, when its content changed
            // or that file is a leftover (newer than the taken one: no GU save named it); else the slot names the
            // taken file. Nothing past 1999 and no pair: no file.
            let taken =
                sv.eq_taken.as_deref().map(|t| (t, ms::eq_parse(t).expect("picked"))).filter(|(_, h)| h.link == link);
            let data = [&eq[..], &sets[..]].concat();
            let file = ms::eq_split(&mut g, Some(&data), link, pick.seq, false);
            if taken.is_some() || file.len() > ms::HEADER {
                let name = match taken {
                    Some((t, h)) if t[24..h.used] == file[24..] && !pick.leftover => h.seq,
                    _ => {
                        let mut b = file;
                        b.resize(ms::EQ_FILE_SIZE, 0); // created at the size the game writes into
                        files.push((eq_file(slot, pick.to), b));
                        pick.seq
                    }
                };
                ms::eq_split(&mut g, Some(&data), link, name, true);
            }
        }
        match ms::split(&mut g, Some(&ext), q, link, generation, &sv.aside, ms::FILE_SIZE, true) {
            Some((file, _)) => {
                out.put(base, &g);
                let file = ms::padded(&file);
                if sv.file.as_deref() != Some(&file[..]) {
                    files.push((mod_file(slot), file));
                }
                done.split += 1;
            }
            None => {
                // the hunter holds an added weapon and the box has no room for another: GU's slot keeps everything
                // (link "full": the game never merges the stale file on top)
                ms::set_link(&mut g, ms::Link { id: link, generation, state: ms::FULL });
                out.put(base, &g);
            }
        }
    }
    if !out.is_dirty() && files.is_empty() {
        return Ok(done);
    }
    let key = {
        use sha2::{Digest, Sha256};
        let h = Sha256::digest(f.file.to_string_lossy().as_bytes());
        // the save's own folder (Ryujinx `<id>` holding 0/ and 1/), else the folder of the file
        let dir = loc.save_dir.clone().or_else(|| f.file.parent().map(Path::to_path_buf)).unwrap_or_default();
        format!("{}-{}", name_of(&dir), crate::source::hex(&h[..4]))
    };
    let snap_name = format!("{}-{release}", stamp());
    let snap = store::snapshot(&loc, &backups.join(&key), &snap_name)
        .map_err(|e| trf("Could not back up {} ({})", &[&f.file.display(), &e]))?;
    snapshot_mod_files(&loc, &snap).map_err(|e| trf("Could not back up {} ({})", &[&f.file.display(), &e]))?;
    done.backup = Some(snap);
    if f.backup_tool.is_some() {
        // a new backup folder beside the newest one, holding the migrated save
        let old = f.file.parent().ok_or_else(|| tr("The backup folder has no parent folder"))?;
        let new = old.with_file_name(format!("{} MHGU Definitive Edition {release}", name_of(old)));
        copy_dir(old, &new).map_err(|e| trf("Could not write {} ({})", &[&new.display(), &e]))?;
        let (_, mut nloc) = open(&new.join("system"))?;
        write_save(&mut out, &mut nloc, &files).map_err(|e| trf("Could not write {} ({})", &[&new.display(), &e]))?;
        done.new_backup = Some(new);
    } else {
        write_save(&mut out, &mut loc, &files).map_err(|e| trf("Could not write {} ({})", &[&f.file.display(), &e]))?;
    }
    Ok(done)
}

/// The folders holding the copies of a save (Ryujinx `0/` and `1/`, else the file's own folder).
fn copy_dirs(loc: &store::Location) -> Vec<PathBuf> {
    let mut v: Vec<PathBuf> = loc.copies.iter().filter_map(|p| p.parent().map(Path::to_path_buf)).collect();
    v.dedup();
    v
}

/// The mod's files of every copy into the snapshot, beside GU's (`0/mhgu_de_1.bin`, `0/mhgu_de_1_eq0.bin` ...).
fn snapshot_mod_files(loc: &store::Location, snap: &Path) -> std::io::Result<()> {
    for d in copy_dirs(loc) {
        let rel = loc.save_dir.as_ref().and_then(|s| d.strip_prefix(s).ok()).map(Path::to_path_buf).unwrap_or_default();
        for name in (0..3).flat_map(|k| [mod_file(k), eq_file(k, 0), eq_file(k, 1)]) {
            let p = d.join(&name);
            if p.is_file() {
                std::fs::create_dir_all(snap.join(&rel))?;
                std::fs::copy(&p, snap.join(&rel).join(&name))?;
            }
        }
    }
    Ok(())
}

/// The mod's `files` (name, bytes) into every copy's folder in order (through a temporary file each), then GU's file
/// into every copy (store::write_all). When GU's write fails, the mod's files are put back as they were.
fn write_save(out: &mut Save, loc: &mut store::Location, files: &[(String, Vec<u8>)]) -> Result<(), String> {
    let mut was: Vec<(PathBuf, Option<Vec<u8>>)> = vec![];
    let undo = |was: &[(PathBuf, Option<Vec<u8>>)]| {
        for (p, b) in was {
            let _ = match b {
                Some(b) => std::fs::write(p, b),
                None => std::fs::remove_file(p),
            };
        }
    };
    for d in copy_dirs(loc) {
        for (name, b) in files {
            let p = d.join(name);
            let tmp = p.with_extension("mhgu-de-tmp");
            let old = std::fs::read(&p).ok();
            let r = std::fs::write(&tmp, b).and_then(|_| std::fs::rename(&tmp, &p));
            was.push((p.clone(), old));
            if let Err(e) = r {
                let _ = std::fs::remove_file(&tmp);
                undo(&was);
                return Err(format!("{}: {e}", p.display()));
            }
        }
    }
    if out.is_dirty()
        && let Err(e) = store::write_all(out, loc)
    {
        undo(&was);
        return Err(e.to_string());
    }
    Ok(())
}

fn copy_dir(from: &Path, to: &Path) -> std::io::Result<()> {
    std::fs::create_dir_all(to)?;
    for e in std::fs::read_dir(from)?.flatten() {
        let p = e.path();
        if p.is_dir() {
            copy_dir(&p, &to.join(e.file_name()))?;
        } else {
            std::fs::copy(&p, to.join(e.file_name()))?;
        }
    }
    Ok(())
}

/// The installer's folder for save backups: `<data>/mhgu-de-installer/save-backups` ($MHGU_DE_BACKUPS for tests).
pub fn backup_dir() -> PathBuf {
    if let Some(d) = std::env::var_os("MHGU_DE_BACKUPS").filter(|v| !v.is_empty()) {
        return PathBuf::from(d);
    }
    dirs::data_dir().unwrap_or_else(std::env::temp_dir).join("mhgu-de-installer/save-backups")
}

/// The gear pieces and item stacks (by package) a save holds of `owned`, its mod files included (`q`, `format`):
/// whether a removal has something to clean.
pub fn holds(f: &Found, owned: &BTreeMap<String, Owned>, q: Option<&[Quest]>) -> BTreeMap<String, usize> {
    let mut out = BTreeMap::new();
    let Ok(View { view: s, slots, .. }) = open_view(&f.file, q, f.backup_tool.is_none()) else { return out };
    for sv in &slots {
        let base = s.base(sv.slot);
        // the item box's slots 2300.. live in the mod file only (`sv.ext`)
        let ext = sv.ext.as_chunks::<4>().0.iter().map(|st| u16::from_le_bytes([st[0], st[1]]));
        let ids: Vec<u16> = [Store::Box, Store::Pouch]
            .into_iter()
            .flat_map(|st| items::all(&s, base, st))
            .map(|st| st.id)
            .chain(ext)
            .collect();
        for (name, o) in owned {
            let gear = (0..box_len(&sv.eq)).map(|i| entry(&s, base, &sv.eq, i)).filter(|e| !e.is_empty() && o.gear(e));
            let gear = gear.count();
            let n = gear + ids.iter().filter(|&&id| o.item(id)).count();
            if n > 0 {
                *out.entry(name.clone()).or_default() += n;
            }
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    use mhgu_save::save::SLOT1_BASE;

    /// A save of zeros with valid slot pointers and slot 1 in use (no game data).
    fn blank() -> Vec<u8> {
        let mut v = vec![0u8; FILE_SIZE];
        for (s, b) in [0x18CC9Cu32, 0x2AC560, 0x3CBE24].iter().enumerate() {
            v[0x34 + 4 * s..0x38 + 4 * s].copy_from_slice(&(b - 0x24).to_le_bytes());
        }
        v[0x28] = 1;
        v
    }

    fn tmp(tag: &str) -> PathBuf {
        let d = std::env::temp_dir().join(format!("mhgu-de-saves-{tag}-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&d);
        std::fs::create_dir_all(&d).unwrap();
        d
    }

    /// A Ryujinx-style save folder <d>/<id>/{0,1}/{system,system_backup} holding `s`.
    fn write_ryujinx(d: &Path, s: &Save) -> PathBuf {
        for c in ["0", "1"] {
            std::fs::create_dir_all(d.join(c)).unwrap();
            for f in ["system", "system_backup"] {
                std::fs::write(d.join(c).join(f), s.bytes()).unwrap();
            }
        }
        d.join("0/system")
    }

    fn gear(s: &mut Save, i: usize, kind: EqKind, id: u16) {
        eq::set(s, SLOT1_BASE, Owner::Hunter, i, &Entry::new(kind, id));
    }

    #[test]
    fn the_store_level_reads_v1_and_writes_v2() {
        let mut s = Save::from_bytes(blank()).unwrap();
        let b = SLOT1_BASE;
        assert_eq!(store_state(&s, b), StoreState::Empty);
        assert_eq!(level(&s, b), Some(0));
        set_level(&mut s, b, 3);
        assert_eq!(store_state(&s, b), StoreState::V2(3));
        // a v1 store with one record (module/save.c's format) keeps its record through set_level
        let mut s1 = Save::from_bytes(blank()).unwrap();
        let mut blk = vec![0u8; STORE_SIZE];
        blk[0..4].copy_from_slice(&STORE_MAGIC.to_le_bytes());
        blk[4..6].copy_from_slice(&1u16.to_le_bytes());
        blk[6..8].copy_from_slice(&1u16.to_le_bytes());
        blk[16..28].copy_from_slice(&[0x65, 0x01, 3, 0, 1, 0, 0, 0, 0, 0, 0, 0]);
        let c = check_word(&blk, 1);
        blk[8..12].copy_from_slice(&c.to_le_bytes());
        s1.put(b + STORE, &blk);
        assert_eq!(store_state(&s1, b), StoreState::V1);
        set_level(&mut s1, b, 1);
        assert_eq!(store_state(&s1, b), StoreState::V2(1));
        assert_eq!(s1.get(b + STORE + 16, 12), &blk[16..28]);
        // another tool's bytes: left alone
        let mut s2 = Save::from_bytes(blank()).unwrap();
        s2.put(b + STORE + 100, &[1]);
        assert_eq!(level(&s2, b), None);
    }

    #[test]
    fn a_step_moves_items_gear_and_looks() {
        let mut s = Save::from_bytes(blank()).unwrap();
        let b = SLOT1_BASE;
        items::set(&mut s, b, Store::Box, 5, items::Stack { id: 2977, count: 4 });
        items::set(&mut s, b, Store::Pouch, 0, items::Stack { id: 2977, count: 1 });
        set_obtained(&mut s, b, 2977, true);
        set_obtained(&mut s, b, 3010, true);
        gear(&mut s, 0, EqKind::Weapon(5), 41);
        gear(&mut s, 1, EqKind::Head, 500);
        let mut e = Entry::new(EqKind::Chest, 12);
        e.set_transmog(500, 2);
        e.add_deco(2889);
        eq::set(&mut s, b, Owner::Hunter, 2, &e);
        let st = Step {
            step: 1,
            items: vec![(2977, 3050), (3010, 3011)],
            decorations: vec![(2889, 3060)],
            armor: vec![(500, 510)],
            weapons: vec![(5, 41, 60)],
            ..Default::default()
        };
        let mut n = Counts::default();
        let mut sets = vec![0u8; ms::EQ_SET_BYTES]; // set 41: the chest's decoration copy
        sets[ms::EQ_SET + ms::EQ_SET_DECO + 6..][..2].copy_from_slice(&2889u16.to_le_bytes());
        apply_step(&mut s, b, &mut [], &mut sets, &st, &mut n);
        assert_eq!((&sets[ms::EQ_SET + ms::EQ_SET_DECO + 6..][..2], n.sets), (&3060u16.to_le_bytes()[..], 1));
        assert_eq!(items::get(&s, b, Store::Box, 5), items::Stack { id: 3050, count: 4 });
        assert_eq!(items::get(&s, b, Store::Pouch, 0).id, 3050);
        assert!(obtained(&s, b, 3050) && !obtained(&s, b, 2977) && obtained(&s, b, 3011) && !obtained(&s, b, 3010));
        assert_eq!(eq::get(&s, b, Owner::Hunter, 0).id(), 60);
        assert_eq!(eq::get(&s, b, Owner::Hunter, 1).id(), 510);
        let e = eq::get(&s, b, Owner::Hunter, 2);
        assert_eq!((e.transmog(), e.transmog_level(), e.decos()[0]), (510, 2, 3060));
        assert_eq!(e.id(), 12, "a GU piece keeps its ID");
    }

    fn worn_set(s: &mut Save, idx: [u16; 7]) {
        for (k, i) in idx.iter().enumerate() {
            s.set_u16(SLOT1_BASE + eq::WORN + 2 * k, *i);
        }
    }

    #[test]
    fn cleaning_modes_and_layered_armor() {
        let b = SLOT1_BASE;
        let o = Owned { items: vec![(2977, 2985), (2889, 2892)], armor: vec![500], weapons: vec![(5, 41)] };
        let base = || {
            let mut s = Save::from_bytes(blank()).unwrap();
            gear(&mut s, 0, EqKind::Weapon(5), 41); // theirs, worn
            gear(&mut s, 1, EqKind::Head, 500); // theirs, worn
            gear(&mut s, 2, EqKind::Weapon(5), 7); // a GU weapon of the same class
            gear(&mut s, 3, EqKind::Chest, 500); // theirs, in the box only
            let mut e = Entry::new(EqKind::Legs, 9); // GU, worn, layered with theirs, a deco of theirs
            e.set_transmog(500, 1);
            e.add_deco(2889);
            eq::set(&mut s, b, Owner::Hunter, 4, &e);
            worn_set(&mut s, [0, 1, NONE, NONE, NONE, 4, NONE]);
            s.set_u16(b + eq::MY_SETS + 0x30 + 2, 1); // set 1: head (slot 1) = entry 1
            items::set(&mut s, b, Store::Box, 0, items::Stack { id: 2980, count: 3 });
            items::set(&mut s, b, Store::Box, 1, items::Stack { id: 100, count: 3 });
            s
        };
        let worn = |s: &Save| (0..7).map(|k| s.u16(b + eq::WORN + 2 * k)).collect::<Vec<_>>();
        // unequip: nothing deleted, the weapon swapped for the GU one, the look back to its own
        let mut s = base();
        let mut sets = vec![0u8; ms::EQ_SET_BYTES]; // set 200: head = entry 1 with a decoration copy, legs = entry 4
        let last = ms::EQ_SET * (ms::EQ_SET_N - 1);
        for (j, i) in [NONE, 1, NONE, 4, NONE, NONE, NONE].into_iter().enumerate() {
            sets[last + ms::EQ_SET_IDX + 2 * j..][..2].copy_from_slice(&i.to_le_bytes());
        }
        sets[last + ms::EQ_SET_DECO + 6..][..2].copy_from_slice(&2889u16.to_le_bytes());
        let mut n = Counts::default();
        clean_character(&mut s, b, &mut [], &mut sets, &o, Clean::Unequip, &mut n).unwrap();
        assert_eq!(&sets[last + ms::EQ_SET_IDX + 2..][..2], NONE.to_le_bytes());
        assert_eq!(&sets[last + ms::EQ_SET_IDX + 6..][..2], 4u16.to_le_bytes(), "a GU piece stays");
        assert!(sets[last + ms::EQ_SET_DECO + 6..][..6].iter().all(|&x| x == 0));
        assert!(sets[..last].iter().all(|&x| x == 0), "an empty set stays empty");
        let mut n0 = Counts::default();
        clean_character(&mut base(), b, &mut [], &mut [], &o, Clean::Unequip, &mut n0).unwrap();
        assert_eq!(n.sets, n0.sets + 1);
        assert_eq!(worn(&s), [2, NONE, NONE, NONE, NONE, 4, NONE]);
        assert!(!eq::get(&s, b, Owner::Hunter, 0).is_empty() && !eq::get(&s, b, Owner::Hunter, 3).is_empty());
        assert_eq!(eq::get(&s, b, Owner::Hunter, 4).transmog(), 0);
        assert_eq!(eq::get(&s, b, Owner::Hunter, 4).decos()[0], 2889, "decorations stay");
        assert_eq!(s.u16(b + eq::MY_SETS + 0x32), NONE);
        assert_eq!(items::get(&s, b, Store::Box, 0).id, 2980);
        // worn only: the worn pieces deleted, the box keeps the chest
        let mut s = base();
        clean_character(&mut s, b, &mut [], &mut [], &o, Clean::RemoveWorn, &mut Counts::default()).unwrap();
        assert!(eq::get(&s, b, Owner::Hunter, 0).is_empty() && eq::get(&s, b, Owner::Hunter, 1).is_empty());
        assert!(!eq::get(&s, b, Owner::Hunter, 3).is_empty());
        // all: every piece, decoration and item of theirs
        let mut s = base();
        clean_character(&mut s, b, &mut [], &mut [], &o, Clean::RemoveAll, &mut Counts::default()).unwrap();
        assert!([0, 1, 3].iter().all(|&i| eq::get(&s, b, Owner::Hunter, i).is_empty()));
        assert_eq!(eq::get(&s, b, Owner::Hunter, 4).decos(), [0, 0, 0]);
        assert_eq!(items::get(&s, b, Store::Box, 0).id, 100, "their items removed, the box packed");
        // no other weapon: refused
        let mut s = base();
        eq::set(&mut s, b, Owner::Hunter, 2, &Entry { raw: [0; eq::ENTRY] });
        assert!(clean_character(&mut s, b, &mut [], &mut [], &o, Clean::Unequip, &mut Counts::default()).is_err());
    }

    #[test]
    fn a_save_on_disk_is_backed_up_migrated_and_found() {
        let d = tmp("disk");
        let mut s = Save::from_bytes(blank()).unwrap();
        items::set(&mut s, SLOT1_BASE, Store::Box, 0, items::Stack { id: 2977, count: 1 });
        let ryu = d.join("Ryujinx");
        let file = write_ryujinx(&ryu.join("bis/user/save/0000000000000002"), &s);
        let place =
            Place { kind: Kind::Ryujinx, name: "Ryujinx".into(), chip: String::new(), root: ryu.clone(), custom: true };
        let found = find(&place);
        assert_eq!(found.len(), 1);
        assert_eq!(found[0].file, file);
        let steps = vec![Step { step: 1, items: vec![(2977, 3050)], ..Default::default() }];
        assert_eq!(need(&found[0], &steps, None), Need::Migrate(vec![Work { slot: 1, steps: vec![1], split: false }]));
        let done = apply(&found[0], &steps, None, &d.join("backups"), "1.11.0", None).unwrap();
        let snap = done.backup.unwrap();
        assert!(snap.join("1/system_backup").is_file(), "every copy backed up");
        assert!(
            name_of(snap.parent().unwrap()).starts_with("0000000000000002-"),
            "named after the save: {}",
            snap.display()
        );
        for c in ["0/system", "0/system_backup", "1/system", "1/system_backup"] {
            let s2 =
                Save::from_bytes(std::fs::read(ryu.join("bis/user/save/0000000000000002").join(c)).unwrap()).unwrap();
            assert_eq!(items::get(&s2, SLOT1_BASE, Store::Box, 0).id, 3050, "{c} written");
            assert_eq!(level(&s2, SLOT1_BASE), Some(1));
        }
        assert_eq!(need(&found[0], &steps, None), Need::Nothing, "migrated once");
        let unsupported = vec![Step { step: 2, quests: vec![(1, 2)], ..Default::default() }];
        assert!(matches!(need(&found[0], &unsupported, None), Need::Blocked(_)));
        // a Switch backup: the newest one is copied into a new folder, the original untouched
        let jk = d.join("sd/JKSV/Monster Hunter Generations Ultimate/User - 2026-11-01");
        std::fs::create_dir_all(&jk).unwrap();
        std::fs::write(jk.join("system"), s.bytes()).unwrap();
        let sd = Place { kind: Kind::SdCard, name: "SD".into(), chip: String::new(), root: d.join("sd"), custom: true };
        let f = find(&sd);
        assert_eq!(f.len(), 1);
        let done = apply(&f[0], &steps, None, &d.join("backups"), "1.11.0", None).unwrap();
        let new = done.new_backup.unwrap();
        assert_eq!(
            items::get(
                &Save::from_bytes(std::fs::read(new.join("system")).unwrap()).unwrap(),
                SLOT1_BASE,
                Store::Box,
                0
            )
            .id,
            3050
        );
        assert_eq!(
            items::get(
                &Save::from_bytes(std::fs::read(jk.join("system")).unwrap()).unwrap(),
                SLOT1_BASE,
                Store::Box,
                0
            )
            .id,
            2977
        );
        assert!(find(&sd)[0].file.starts_with(&jk), "the new folder is not offered again");
        std::fs::remove_dir_all(&d).unwrap();
    }

    const Q: [Quest; 1] = [Quest { index: 1509, id: 10542 }];

    /// a character with an added item and an added weapon worn, beside GU's own
    fn with_added() -> Save {
        let mut s = Save::from_bytes(blank()).unwrap();
        let b = SLOT1_BASE;
        items::set(&mut s, b, Store::Box, 0, items::Stack { id: 2991, count: 3 });
        items::set(&mut s, b, Store::Box, 1, items::Stack { id: 100, count: 2 });
        gear(&mut s, 0, EqKind::Weapon(2), 3); // a GU weapon
        gear(&mut s, 1, EqKind::Weapon(2), 140); // an added one, worn
        worn_set(&mut s, [1, NONE, NONE, NONE, NONE, NONE, NONE]);
        s
    }

    fn read(p: &Path) -> Save {
        Save::from_bytes(std::fs::read(p).unwrap()).unwrap()
    }

    #[test]
    fn a_save_is_split_once_and_the_installer_sees_it_whole() {
        let d = tmp("split");
        let b = SLOT1_BASE;
        let file = write_ryujinx(&d.join("save"), &with_added());
        let f = Found { file: file.clone(), label: "t".into(), backup_tool: None };
        assert_eq!(need(&f, &[], None), Need::Nothing, "a release from before the mod's files");
        let n = need(&f, &[], Some(&Q));
        assert!(n.split() && !n.steps(), "{n:?}");
        let done = apply(&f, &[], None, &d.join("backups"), "3.0.0", Some(&Q)).unwrap();
        assert_eq!(done.split, 1);
        assert!(done.backup.unwrap().join("1/system_backup").is_file());
        for c in ["0", "1"] {
            let g = read(&d.join("save").join(c).join("system_backup"));
            assert!(!ms::holds_added(g.get(b, ms::SLOT_SIZE), &Q), "{c}: GU's file holds nothing of the mod's");
            assert_eq!(items::get(&g, b, Store::Box, 1).id, 100);
            assert_eq!(g.u16(b + eq::WORN), 0, "{c}: the hunter holds the GU weapon");
            let m = std::fs::read(d.join("save").join(c).join("mhgu_de_1.bin")).unwrap();
            assert_eq!(m.len(), ms::FILE_SIZE, "created at the size the game writes into");
            assert!(ms::parse(&m).is_some());
            assert!((0..2).all(|w| !d.join("save").join(c).join(eq_file(0, w)).exists()), "{c}: nothing past 1999");
        }
        assert_eq!(need(&f, &[], Some(&Q)), Need::Nothing, "split once");
        assert!(apply(&f, &[], None, &d.join("backups"), "3.0.0", Some(&Q)).unwrap().backup.is_none(), "no write");
        // the character whole: the removal popup counts what the mod's file holds
        let owned = Owned { items: vec![(2991, 2991)], armor: vec![], weapons: vec![(2, 140)] };
        let held = BTreeMap::from([("p".to_string(), owned.clone())]);
        assert_eq!(holds(&f, &held, Some(&Q)).get("p"), Some(&2), "the weapon and the 2991 stack");
        assert!(holds(&f, &held, None).is_empty(), "GU's file alone holds none of it");
        let v = open_view(&file, Some(&Q), true).unwrap();
        assert_eq!(v.view.u16(b + eq::WORN), 1, "worn again, as in the game");
        // a cleaning reaches the mod's file
        apply(&f, &[], Some((&owned, Clean::RemoveAll)), &d.join("backups"), "3.0.0", Some(&Q)).unwrap();
        assert!(holds(&f, &held, Some(&Q)).is_empty());
        let v = open_view(&file, Some(&Q), true).unwrap();
        assert_eq!(items::get(&v.view, b, Store::Box, 0).id, 100, "their item gone, the box packed");
        assert_eq!(v.view.u16(b + eq::WORN), 0);
        std::fs::remove_dir_all(&d).unwrap();
    }

    #[test]
    fn the_item_box_slots_past_2300_follow_steps_and_cleaning() {
        let d = tmp("ext");
        let b = SLOT1_BASE;
        let file = write_ryujinx(&d.join("save"), &with_added());
        let f = Found { file: file.clone(), label: "t".into(), backup_tool: None };
        apply(&f, &[], None, &d.join("backups"), "3.0.0", Some(&Q)).unwrap();
        // the game's next file: slot 2300 holds 2977 x4 (a step moves it), slot 2302 2991 x9 (cleaned away)
        let v = open_view(&file, Some(&Q), true).unwrap();
        let l = ms::link(v.disk.get(b, ms::SLOT_SIZE)).unwrap();
        let mut ext = vec![0u8; ms::EXT_BYTES];
        ext[..4].copy_from_slice(&[0xA1, 0x0B, 4, 0]);
        ext[8..12].copy_from_slice(&[0xAF, 0x0B, 9, 0]);
        let mut s = v.view.get(b, ms::SLOT_SIZE).to_vec();
        let (m, _) = ms::split(&mut s, Some(&ext), &Q, l.id, l.generation, &[], ms::FILE_SIZE, true).unwrap();
        for c in ["0", "1"] {
            std::fs::write(d.join("save").join(c).join("mhgu_de_1.bin"), ms::padded(&m)).unwrap();
        }
        assert_eq!(open_view(&file, Some(&Q), true).unwrap().slots[0].ext, ext);
        let st = Step { step: 1, items: vec![(2977, 3050)], ..Default::default() };
        let owned = Owned { items: vec![(2991, 2991)], armor: vec![], weapons: vec![] };
        let held = BTreeMap::from([("p".to_string(), owned.clone())]);
        assert!(!holds(&f, &held, Some(&Q)).is_empty(), "a stack past 2300 has something to clean");
        apply(&f, &[st], Some((&owned, Clean::RemoveAll)), &d.join("backups"), "3.1.0", Some(&Q)).unwrap();
        assert!(holds(&f, &held, Some(&Q)).is_empty());
        let x = open_view(&file, Some(&Q), true).unwrap().slots[0].ext.clone();
        assert_eq!(&x[..12], &[0xEA, 0x0B, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0], "moved by the step, the cleaned one gone");
        std::fs::remove_dir_all(&d).unwrap();
    }

    #[test]
    fn a_full_slot_takes_only_the_item_box_slots_past_2300_of_its_named_file() {
        let d = tmp("fullext");
        let b = SLOT1_BASE;
        let file = write_ryujinx(&d.join("save"), &with_added());
        let f = Found { file: file.clone(), label: "t".into(), backup_tool: None };
        apply(&f, &[], None, &d.join("backups"), "3.0.0", Some(&Q)).unwrap();
        let v = open_view(&file, Some(&Q), true).unwrap();
        let l = ms::link(v.disk.get(b, ms::SLOT_SIZE)).unwrap();
        let mut ext = vec![0u8; ms::EXT_BYTES];
        ext[..4].copy_from_slice(&[100, 0, 7, 0]);
        // the game's full save: GU's slot whole, the link naming the file (its generation) that holds slots 2300..
        let mut s = v.view.get(b, ms::SLOT_SIZE).to_vec();
        let (m, _) =
            ms::split(&mut s.clone(), Some(&ext), &Q, l.id, l.generation + 1, &[], ms::FILE_SIZE, false).unwrap();
        for (generation, laid) in [(l.generation + 1, true), (l.generation, false)] {
            ms::set_link(&mut s, ms::Link { id: l.id, generation, state: ms::FULL_EXT });
            let mut g = v.view.clone();
            g.put(b, &s);
            write_ryujinx(&d.join("save"), &g);
            for c in ["0", "1"] {
                std::fs::write(d.join("save").join(c).join("mhgu_de_1.bin"), ms::padded(&m)).unwrap();
            }
            let w = open_view(&file, Some(&Q), true).unwrap();
            assert!(!w.slots[0].merged, "the rest of a full slot's file is stale");
            assert_eq!(w.slots[0].ext == ext, laid, "only the file of the link's generation");
            assert_eq!(w.view.get(b, ms::SLOT_SIZE), &s[..]);
        }
        // the installer's split of the full slot (it still holds the mod's things) carries them into its file
        ms::set_link(&mut s, ms::Link { id: l.id, generation: l.generation + 1, state: ms::FULL_EXT });
        let mut g = v.view.clone();
        g.put(b, &s);
        write_ryujinx(&d.join("save"), &g);
        assert!(need(&f, &[], Some(&Q)).split());
        apply(&f, &[], None, &d.join("backups"), "3.0.0", Some(&Q)).unwrap();
        let w = open_view(&file, Some(&Q), true).unwrap();
        assert!(w.slots[0].merged && w.slots[0].ext == ext);
        std::fs::remove_dir_all(&d).unwrap();
    }

    #[test]
    fn a_restored_backup_is_merged_once_and_a_damaged_file_blocks() {
        let d = tmp("d11");
        let b = SLOT1_BASE;
        let legacy = with_added();
        let file = write_ryujinx(&d.join("save"), &legacy);
        let f = Found { file: file.clone(), label: "t".into(), backup_tool: None };
        apply(&f, &[], None, &d.join("backups"), "3.0.0", Some(&Q)).unwrap();
        let first = std::fs::read(d.join("save/0/mhgu_de_1.bin")).unwrap();
        // the save from before the split put back over GU's files, the mod's files kept (D11)
        write_ryujinx(&d.join("save"), &legacy);
        assert!(need(&f, &[], Some(&Q)).split());
        let v = open_view(&file, Some(&Q), true).unwrap();
        assert!(v.slots[0].merged, "merged beside the restored save");
        assert_eq!(v.view.get(b, ms::SLOT_SIZE), legacy.get(b, ms::SLOT_SIZE), "nothing twice");
        apply(&f, &[], None, &d.join("backups"), "3.0.0", Some(&Q)).unwrap();
        let again = std::fs::read(d.join("save/0/mhgu_de_1.bin")).unwrap();
        assert_eq!(ms::parse(&again).unwrap().link, ms::parse(&first).unwrap().link, "the same character's link");
        assert_eq!(again[32..], first[32..], "the same records");
        // a damaged file: the save is left alone
        std::fs::write(d.join("save/0/mhgu_de_1.bin"), b"MHDE junk").unwrap();
        assert!(matches!(need(&f, &[], Some(&Q)), Need::Blocked(_)));
        assert!(apply(&f, &[], None, &d.join("backups"), "3.0.0", Some(&Q)).is_err());
        std::fs::remove_dir_all(&d).unwrap();
    }

    /// a character wearing an added weapon past 1999 (entry 2500; a GU weapon of its class at 0) as the game saves it:
    /// GU's slot with the replacement worn and naming pair file 1, and that file padded
    fn with_pair() -> (Save, Vec<u8>) {
        let mut s = Save::from_bytes(blank()).unwrap();
        gear(&mut s, 0, EqKind::Weapon(2), 3);
        worn_set(&mut s, [2500, NONE, NONE, NONE, NONE, NONE, NONE]);
        let mut ents = vec![0u8; ms::EQ_BYTES];
        ents[eq::ENTRY * 500..eq::ENTRY * 501].copy_from_slice(&Entry::new(EqKind::Weapon(2), 140).raw);
        let mut slot = s.get(SLOT1_BASE, ms::SLOT_SIZE).to_vec();
        let mut f = ms::eq_split(&mut slot, Some(&ents), 77, 1, true);
        f.resize(ms::EQ_FILE_SIZE, 0);
        s.put(SLOT1_BASE, &slot);
        (s, f)
    }

    /// `with_pair` as a Ryujinx save in `d` (its pair file `_eq0` in both copies)
    fn write_with_pair(d: &Path) -> (Found, Vec<u8>) {
        let (s, f) = with_pair();
        let file = write_ryujinx(d, &s);
        for c in ["0", "1"] {
            std::fs::write(d.join(c).join(eq_file(0, 0)), &f).unwrap();
        }
        (Found { file, label: "t".into(), backup_tool: None }, f)
    }

    fn worn_past_1999(f: &Found) -> (u16, u16) {
        let v = open_view(&f.file, Some(&Q), true).unwrap();
        (v.view.u16(SLOT1_BASE + eq::WORN), entry(&v.view, SLOT1_BASE, &v.slots[0].eq, 2500).id())
    }

    #[test]
    fn the_pair_is_in_the_view_and_a_write_goes_to_the_file_not_taken() {
        let d = tmp("pair");
        let b = SLOT1_BASE;
        let (f, eq0) = write_with_pair(&d.join("save"));
        let v = open_view(&f.file, Some(&Q), true).unwrap();
        assert_eq!(v.disk.u16(b + eq::WORN), 0, "GU's slot wears the replacement");
        assert_eq!(worn_past_1999(&f), (2500, 140), "the view wears the piece past 1999, as the game does");
        let held = BTreeMap::from([("p".to_string(), Owned { weapons: vec![(2, 140)], ..Default::default() })]);
        assert_eq!(holds(&f, &held, Some(&Q)).get("p"), Some(&1));
        // a step moves the piece: its file is the next one (_eq1, sequence 2), named by GU's slot
        let st = Step { step: 1, weapons: vec![(2, 140, 141)], ..Default::default() };
        assert!(need(&f, std::slice::from_ref(&st), Some(&Q)).steps());
        let done = apply(&f, std::slice::from_ref(&st), None, &d.join("backups"), "4.1.0", Some(&Q)).unwrap();
        assert!(done.backup.unwrap().join("1").join(eq_file(0, 0)).is_file(), "the pair backed up");
        for c in ["0", "1"] {
            let dir = d.join("save").join(c);
            assert_eq!(std::fs::read(dir.join(eq_file(0, 0))).unwrap(), eq0, "{c}: the taken file untouched");
            let e1 = std::fs::read(dir.join(eq_file(0, 1))).unwrap();
            assert_eq!((e1.len(), ms::eq_parse(&e1).unwrap().seq), (ms::EQ_FILE_SIZE, 2));
            let g = read(&dir.join("system"));
            assert_eq!(ms::eq_name(g.get(b, ms::SLOT_SIZE)), 2, "{c}: GU's slot names it");
            assert_eq!(g.u16(b + eq::WORN), 0, "{c}: no index past 1999 in GU's slot");
        }
        assert_eq!(worn_past_1999(&f), (2500, 141));
        assert_eq!(need(&f, &[st], Some(&Q)), Need::Nothing);
        std::fs::remove_dir_all(&d).unwrap();
    }

    #[test]
    fn the_cleaning_reaches_the_entries_past_1999() {
        let d = tmp("pairclean");
        let (f, _) = write_with_pair(&d.join("save"));
        let owned = Owned { weapons: vec![(2, 140)], ..Default::default() };
        // unequip: the GU weapon of its class worn instead, the piece stays in the pair (_eq1 now)
        apply(&f, &[], Some((&owned, Clean::Unequip)), &d.join("backups"), "4.1.0", Some(&Q)).unwrap();
        assert_eq!(worn_past_1999(&f), (0, 140));
        // everything of theirs: the piece leaves the pair (_eq0 again); both files were backed up first
        let done = apply(&f, &[], Some((&owned, Clean::RemoveAll)), &d.join("backups"), "4.1.0", Some(&Q)).unwrap();
        let snap = done.backup.unwrap();
        assert!(["0", "1"].iter().all(|c| (0..2).all(|w| snap.join(c).join(eq_file(0, w)).is_file())));
        assert_eq!(worn_past_1999(&f), (0, 0));
        let e0 = std::fs::read(d.join("save/0").join(eq_file(0, 0))).unwrap();
        assert_eq!(ms::eq_parse(&e0).unwrap(), ms::EqHeader { used: ms::HEADER, link: 77, seq: 3, n: 0, sets: 0 });
        std::fs::remove_dir_all(&d).unwrap();
    }

    #[test]
    fn a_pair_file_that_may_be_the_named_one_blocks_the_save() {
        let d = tmp("pairblock");
        let (f, _) = write_with_pair(&d.join("save"));
        let gu = std::fs::read(&f.file).unwrap();
        std::fs::write(d.join("save/0").join(eq_file(0, 0)), b"MHEQ junk").unwrap();
        let st = Step { step: 1, weapons: vec![(2, 140, 141)], ..Default::default() };
        assert!(matches!(need(&f, std::slice::from_ref(&st), Some(&Q)), Need::Blocked(_)));
        assert!(apply(&f, &[st], None, &d.join("backups"), "4.1.0", Some(&Q)).is_err());
        assert!(!d.join("save/0").join(eq_file(0, 1)).exists() && std::fs::read(&f.file).unwrap() == gu);
        std::fs::remove_dir_all(&d).unwrap();
    }

    #[test]
    fn a_switch_backup_has_no_pair() {
        let d = tmp("pairswitch");
        let (s, eq0) = with_pair();
        let jk = d.join("sd/JKSV/Monster Hunter Generations Ultimate/User - 2026-12-01");
        std::fs::create_dir_all(&jk).unwrap();
        std::fs::write(jk.join("system"), s.bytes()).unwrap();
        std::fs::write(jk.join(eq_file(0, 0)), &eq0).unwrap();
        let sd = Place { kind: Kind::SdCard, name: "SD".into(), chip: String::new(), root: d.join("sd"), custom: true };
        let f = &find(&sd)[0];
        let held = BTreeMap::from([("p".to_string(), Owned { weapons: vec![(2, 140)], ..Default::default() })]);
        assert!(holds(f, &held, Some(&Q)).is_empty(), "the game on a Switch has no entry past 1999");
        let st = Step { step: 1, weapons: vec![(2, 140, 141)], ..Default::default() };
        let new = apply(f, &[st], None, &d.join("backups"), "4.1.0", Some(&Q)).unwrap().new_backup.unwrap();
        assert_eq!(std::fs::read(new.join(eq_file(0, 0))).unwrap(), eq0, "copied as it was");
        assert!(!new.join(eq_file(0, 1)).exists(), "no pair file made");
        assert_eq!(ms::eq_name(read(&new.join("system")).get(SLOT1_BASE, ms::SLOT_SIZE)), 1, "the name kept");
        std::fs::remove_dir_all(&d).unwrap();
    }

    #[test]
    fn stamps_look_right() {
        let s = stamp();
        assert_eq!(s.len(), 17, "{s}");
        assert!(s.starts_with("20") && &s[10..11] == "_");
    }
}
