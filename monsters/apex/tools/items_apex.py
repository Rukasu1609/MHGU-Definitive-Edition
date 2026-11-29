"""items_apex.py : the Apex package's items and rewards -> data file sections (tools/portdata.py, tools/items4u.py):
TBLA + TXTA of the 2 appended items (apex_rajang only) and BUI2 / BUI4 (break rewards) of each of the 8 entries;
carves() gives the hagi files that build_apex_arc.py puts in each Apex arc (manifest fields 46..50).

  items_apex.py          write the sections
  items_apex.py show     print them only (sections, carve files, the 4U -> GU item map)

Marks: C = read in 4U / GU data.
Items (C, 4U item table and text): 4U 1646 Zenith Wyvern Gem / 1647 Zenith Wyvern Gem L, the 4U Apex ems' break group
1, which no GU item matches -> GU 3064 / 3065 appended (allocations.toml apex_rajang items: the package's first entry
holds them; every Apex data file ships in core, so the item records exist whatever is installed). Record = GU's DUMMY
template + 4U's rarity / icon / colour / price, GU category = the most common one of the GU materials with the same
icon (the ports' rule, items_em057_01.py). Text: 4U's five languages; Chinese from lang/zh_*.toml (itemData.<2 id>).
Every other 4U item of the Apex tables -> the GU item of the same English name (C, GU itemData_eng; the ports'
rule), the Tidal port's appended items for the T.Najarala ones (her package's range; its data file ships in core),
SUBST_4U where GU has no item of that name.
Break rewards (C, items4u.breaks_em of the 4U Apex em): the Apex runs its parent's GU class, so its break conds are
the parent's: GROUPS maps the 4U groups to the parent's GU record conds (result.arc bui_s4 of the parent ID), the
layout the ports found (Stygian: Zinogre, Black Gravios: Gravios, Monoblos: Diablos, Tidal: Najarala) or checked here
(check_groups: every pair's 4U base group holds the parent's GU group items, by English name). 4U group 1 (the
Zenith Wyvern Gems: the frenzy engine's crystal roll, tools/frenzy4u.py) has no GU part: left out here. High (4U
rank 2) -> BUI2, G (rank 3) -> BUI4; 4U gives every Apex G rank, Apex Seregios High too (C: the other ranks are null).
Capture rewards ride on GU's break list (cond 10 = 4U group 0: GU 0x3a6f54, module/frenzy.c), so BUI covers them.
Carves (C, tools/hagi4u.py): each GU table of the parent's hagi file (the Tidal port's for Apex Tidal) is matched to
the 4U base em's body / tail / shiny table of the same rank by its items, and replaced with the 4U Apex em's table of
the same kind; a parent table with no 4U counterpart (GU's own additions, e.g. Zinogre's kind-4 Fulgurbug table) is
left out, as the ports did. G -> hagi s4 (field 50), High -> s2 (48) where 4U has it, the other ranks GU's filler.
"""
import collections, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/apex
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths
sys.path.insert(0, paths.GU_PY)
import alloc, gear4u, hagi4u, items4u, portdata
from items4u import EXE, LANGS, text_4u
from romfs import RomFS

OWNER = 'apex_rajang'
GEMS_4U = [1646,    # Zenith Wyvern Gem
           1647]    # Zenith Wyvern Gem L
# entry -> (4U base em, 4U Apex em, the parent's GU ID, [(4U group, GU cond)], the parent's arc, its package or None)
SPECIES = {
    'apex_rajang': (19, 112, 0x17, [(0, 10), (2, 20), (3, 30)], 'em023_00', None),             # body, horn, tail
    'apex_deviljho': (42, 113, 0x2b, [(0, 10), (2, 20)], 'em043_00', None),                     # body, head
    'apex_zinogre': (48, 114, 0x39, [(0, 10), (2, 20), (3, 40), (4, 30)], 'em057_00', None),    # Stygian's
    'apex_gravios': (40, 115, 0x05, [(0, 10), (2, 20), (3, 30), (4, 40), (5, 50)], 'em005_00', None),   # B.Gravios'
    'apex_diablos': (99, 119, 0x07, [(0, 10), (2, 20), (3, 30)], 'em007_00', None),             # Monoblos'
    'apex_tidal_najarala': (93, 120, 0x44, [(0, 10), (2, 20), (3, 30), (4, 40), (5, 50)], 'em068_01',
                            'tidal_najarala'),                                                  # the Tidal port's
    'apex_tigrex': (11, 121, 0x20, [(0, 10), (2, 20), (3, 30)], 'em032_00', None),              # body, head, claws
    'apex_seregios': (88, 122, 0x4d, [(0, 10), (2, 20), (3, 30), (4, 40)], 'em077_00', None),   # body, head, back,
}                                                                                               # legs
RANKS_4U = (2, 3)                                   # High, G
TIDAL_4U = [1366, 1367, 1368]                       # T.Najarala Piel / Cortex / Splasher = the Tidal port's items, in
                                                    # her range's order (monsters/tidal_najarala/tools/items_em068_01.py)
# 4U items with no GU item of the same name -> GU's own stand-in (a substitute, not 4U's item)
SUBST_4U = {1538: 'Majestic Horn'}    # Twisted Stouthorn (Apex Diablos' horn break, 82 %): GU dropped it and gives
                                      # Majestic Horn in its place in GU Diablos' own G horn group (bui_s4 cond 20:
                                      # 88 % = 4U em099's Twisted Stouthorn 88 %, C); 4U's Majestic Horn is 717
HAGI_FIELD = {2: 48, 3: 50}                         # 4U rank -> manifest field (hagi s2 High, s4 G)


class Items:
    """4U item -> GU item for the Apex tables"""
    def __init__(self, R, exe):
        d = gear4u.gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))['table\\itemData']
        self.gu_names = gear4u.gmd(gear4u.gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\itemData_eng'])
        self.names_4u = text_4u('eng')[0]
        by_name = collections.defaultdict(list)
        for i in range(struct.unpack_from('<I', d, 4)[0]):
            by_name[self.gu_names[2 * i]].append(i)
        self.by_name = by_name
        gems = alloc.data_entry(OWNER)['items'][0]
        tidal = alloc.data_entry('tidal_najarala')['items'][0]
        self.fixed = {k: gems + i for i, k in enumerate(GEMS_4U)}
        self.fixed.update({k: tidal + i for i, k in enumerate(TIDAL_4U)})
        self.used = {}

    def gu_item(self, k, strict=True):
        if k in self.fixed:
            g = self.fixed[k]
        else:
            ids = self.by_name.get(SUBST_4U.get(k, self.names_4u[k]), [])
            if not strict: return ids[0] if len(ids) == 1 else None
            assert len(ids) == 1, '4U item %d %r: GU items of that name %s' % (k, self.names_4u[k], ids)
            g = ids[0]
        self.used[k] = g
        return g

    def materials(self, exe, R):
        """the 2 gems as items4u.Materials (GU category: the GU materials of the same icon, the ports' rule)"""
        d = gear4u.gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))['table\\itemData']
        by_icon = collections.defaultdict(collections.Counter)
        for i in range(struct.unpack_from('<I', d, 4)[0]):
            r = d[8 + 44 * i:8 + 44 * (i + 1)]
            if r[4] == 0 and self.gu_names[2 * i] not in ('DUMMY', ''):
                by_icon[r[0x10]][r[0x1b]] += 1
        items = []
        for k in GEMS_4U:
            icon = items4u.item_4u(exe, k)[1]
            assert by_icon[icon], '4U item %d: no GU material has icon %d' % (k, icon)
            items.append((k, by_icon[icon].most_common(1)[0][0]))
        return items4u.Materials(OWNER, items)


def gu_bui(R, gu_id, rank_file):
    """GU's break record of gu_id in result.arc bui_s<rank_file>: {cond: [GU items]} (462-byte file records: u16 em,
    18 x (u8 cond, u8 entries), entries {u8 chance, u8 count, u16 item}, each group closed by one more entry)"""
    d = gear4u.gu_arc(R.read('/nativeNX/loc/arc/result.arc'))['quest\\bui\\bui_s%d' % rank_file]
    for i in range(struct.unpack_from('<I', d, 4)[0]):
        r = d[8 + 462 * i:8 + 462 * (i + 1)]
        if struct.unpack_from('<H', r, 0)[0] != gu_id: continue
        out, j = {}, 0
        for g in range(18):
            cond, n = r[2 + 2 * g], r[3 + 2 * g]
            if not cond: break
            out[cond] = [struct.unpack_from('<H', r, 38 + 4 * (j + e) + 2)[0] for e in range(n)]
            j += n + 1
        return out
    sys.exit('items_apex: GU has no break record of %#x in bui_s%d' % (gu_id, rank_file))


def check_groups(R, exe, it, entry):
    """each (4U group, GU cond): the 4U base em's G group items (by English name) cover the parent's GU group's"""
    base, _, gu_id, groups, _, pkg = SPECIES[entry]
    if pkg: return              # Apex Tidal: the Tidal port's layout (her items differ from GU Najarala's by name)
    gu = gu_bui(R, gu_id, 4)
    name = lambda g: it.gu_names[2 * g]
    for g, cond in groups:
        b = items4u.breaks_em(exe, base, [(g, cond)], 3, lambda k: it.names_4u[k])
        s4, sg = {n for _, _, n in b[0][1]}, {name(x) for x in gu[cond]}
        assert len(s4 & sg) * 2 >= len(sg), '%s: 4U em%d group %d != GU %#x cond %d: %s / %s' % (
            entry, base, g, gu_id, cond, sorted(s4), sorted(sg))


def bui_sections(R, exe, it, entry):
    _, apex, _, groups, _, _ = SPECIES[entry]
    out = []
    for rank in RANKS_4U:
        brk = items4u.breaks_em(exe, apex, groups, rank, it.gu_item)
        if not brk: continue
        assert len(brk) == len(groups), (entry, rank, brk)
        out.append(items4u.bui_section(brk, items4u.RANK_4U_GU[rank]))
    assert out, entry
    return out


def hagi_tables(d):
    """a GU hagi file -> (index bytes, [[(count, chance, GU item)]])"""
    v = struct.unpack_from('<%dH' % (2 * hagi4u.ENTRIES), d, 26)
    tables, cur = [], []
    for x, item in zip(v[0::2], v[1::2]):
        if x == 0xFFFF:
            if not cur: break
            tables.append(cur)
            cur = []
        else:
            cur.append((x >> 8, x & 0xFF, item))
    return d[6:26], tables


def carves(entry, parent_hagi, R=None, exe=None, it=None, log=None):
    """{manifest field: hagi file} for fields 46..50; parent_hagi = {field: the parent arc's hagi file}"""
    exe = exe or hagi4u.exe()
    it = it or Items(R or RomFS(paths.GU_ROMFS), exe)
    base, apex = SPECIES[entry][:2]
    recs = lambda em: {'body': hagi4u.carve_record_4u(exe, em, 0), 'tail': hagi4u.carve_record_4u(exe, em, 1),
                       'shiny': hagi4u.shiny_record_4u(exe, em)}
    rb, ra = recs(base), recs(apex)
    filler = hagi4u.filler()
    out = {k: filler for k in range(46, 51)}
    for rank, field in HAGI_FIELD.items():
        ta = {k: hagi4u.record_4u(exe, r)[rank - 1] for k, r in ra.items()}
        if not ta['body']: continue                 # the Apex is not in this 4U rank
        tb = {k: hagi4u.record_4u(exe, r)[rank - 1] for k, r in rb.items()}
        # a 4U point past the em's own reads the next em's tables (hagi4u.py): matched by items, never kept
        cand = {k: [(n, c, it.gu_item(i, strict=False)) for n, c, i in hagi4u.table_4u(exe, p)]
                for k, p in tb.items() if p}
        index, gtabs = hagi_tables(parent_hagi[field])
        tables, idx = [], {}
        for t, gt in enumerate(gtabs):
            sg = {i for _, _, i in gt}
            score = {k: len(sg & {i for _, _, i in c}) / len(sg | {i for _, _, i in c}) for k, c in cand.items()}
            kind = max(score, key=score.get)
            if score[kind] < 0.5:
                assert t, '%s field %d: the parent\'s body table has no 4U counterpart' % (entry, field)
                if log: log('%s field %d: parent table %d (%s) has no 4U counterpart: left out' % (
                    entry, field, t, ', '.join(it.gu_names[2 * i] for i in sorted(sg))))
                continue
            assert ta[kind], '%s: the Apex has no %s table at rank %d' % (entry, kind, rank)
            start = sum(len(x) + 1 for x in gtabs[:t])          # a header byte holds its table's first entry
            for b in range(20):
                if index[b] == start: idx[6 + b] = len(tables)
            tables.append([(n, c, it.gu_item(i)) for n, c, i in hagi4u.table_4u(exe, ta[kind])])
            if log: log('%s field %d: parent table %d = 4U %s' % (entry, field, t, kind))
        out[field] = hagi4u.hagi(tables, idx)
    return out


def main():
    R = RomFS(paths.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    it = Items(R, exe)
    show = sys.argv[1:] == ['show']
    out = {OWNER: list(it.materials(exe, R).append_sections(exe, {lang: text_4u(lang) for lang in LANGS}, R))}
    for entry in SPECIES:
        check_groups(R, exe, it, entry)
        out.setdefault(entry, []).extend(bui_sections(R, exe, it, entry))
    for entry, secs in out.items():
        for s in secs:
            if show: print(entry, s.tag, portdata.decode(s.tag, s.bytes()))
            else: print('wrote', portdata.write_section(entry, s))
    if show:
        for k, g in sorted(it.used.items()): print('4U %d %s -> GU %d' % (k, it.names_4u[k], g))


if __name__ == '__main__':
    main()
