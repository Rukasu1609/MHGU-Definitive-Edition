"""quest4u.py : MH4U quest data -> MHGU quest files, shared by the monsters' quest builders
(monsters/<game>/<name>/tools/build_*_quest.py). Formats (layouts checked on GU's own quests; Gogmazios' notes/stage.md):

questData (v1.4: 369 B, little endian; MHXX rQuestData layout, mhff wiki; v1.0 had 329 B, without the chT / chS refs):
  +0x00 'KC' header (u32 0x434b0000, u32 1, u32 0)  +0x0C u32 quest id
  +0x10 type  +0x11 board (10 = every board)  +0x12 stars (14 = G4)  +0x13 rank tier  +0x14 stage  +0x15 start area
  +0x16 minutes  +0x17 carts  +0x1A BGM/flags  +0x1F objective type (1 hunt)
  +0x20 u16 target  +0x22 u16 count  +0x24 objective 2  +0x29 subquest (type, u16 target, u16 code)
  +0x31 fee  +0x39 reward  +0x3D sub reward  +0x41 academy pts (reward x 0.08 in G)  +0x49 sub academy  +0x4D HRP
  +0x51 sub HRP  +0x58 supply deliveries  +0x64 5 x 13 B boss {u16 em id, u8 subtype, u8 aura, u8 restore count,
  u8 vital/attack/other table, u8 difficulty, u16 size %, u8 size table, u8 stamina}  +0xA5 small monster tables
  +0xD6 5 icons  +0xDF 7 x {u32 GMD type 0x242bb29a, char[16] "<ID>_<lang>"} (QLANGS order)
  +0x16F u16 flags (bit 7 = no rotation; +0x147 in v1.0)
questLink (308 B): 'KC' header, 13 x {u32 type, char[16] name}: 5 setEmMain, 3 emSetList, 5 rem, supp, questPlus.
GMD (v0x10302): 'GMD\\0', u32 version, u32 lang 0, u32 unk (copied from the template), u64 0, u32 strings,
  u32 labels 0, u32 string bytes, u32 name length, name\\0, UTF-8 strings. 7 strings: title, client, description,
  other monsters, main objective, failure, subquest.
Quest arc (loc/arc/quest/q<ID>.arc): v1.4 finds questLink at entry [count-9] and questData at [count-1] (0x3ba840 /
  0x3ba6dc; v1.0 used [count-7]): v1.0-layout templates get 2 inert filler GMDs (assemble()).
4U quest (loc/data/questNN.arc loc\\quest\\mNNNNN, 'v005'): 5 language tables (pointer +0xBC: eng fre spa ger ita),
  7 strings each; reward rows: header +0x1C row A, +0x20 row B, +0x24 subquest -> list {u32 0x8000, u32 table}
  closed by 0xFFFF, table = 6-byte {u16 chance, u16 item, u16 count} closed by 0xFFFF; fee / reward / sub reward
  +0xA4 / +0xA8 / +0xAC, minutes +0xB4, quest number +0xC0, stage +0xC4; boss stats +0x34 (stats_4u); +0xE8 5 x u16
  board icons (98 = none), not stat rows.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack

LANGS = ['eng', 'fre', 'ger', 'ita', 'spa']
QLANGS = LANGS + ['chT', 'chS']     # quest text languages of v1.4 (questData refs + arc GMDs); 4U has no Chinese:
                                    # lang/zh_TW.toml / zh_CN.toml [quests] (tools/translate.py), else English
QD_SIZE = 369                      # v1.4 questData (the templates come from the v1.4 RomFS)
LANG4U = {'eng': 0, 'fre': 1, 'spa': 2, 'ger': 3, 'ita': 4}    # order of a 4U quest's language tables (+0xBC)
T_SET, T_ESL, T_REM, T_SUPP, T_PLUS, T_LINK, T_GMD, T_QD = (
    0x2553701d, 0x32ca92f8, 0x5b3c302d, 0x54539aee, 0x26bec21c, 0x00e0bb1c, 0x242bb29a, 0x1bbfd18e)
REWARD_ROWS_4U = (0x1C, 0x20)
SUB_ROW_4U = 0x24
# 4U subquest flag words (quest +0xDC {u32 flags, u16 em, u16 count}) -> GU subquest types (questData +0x29): GU's type
# byte indexes a table of the same flag words (0x162a760: 8 = 0x204 wound / sever, 9 = 0x2004 topple while mounted, C);
# 4U's 0x4004 "suppress the frenzy N times" has none: our type 14 (table word 0, no GU quest uses it), target = the GU
# ID, code = 4U's count, counted by module/frenzy.c (subq_overcome)
SUBQ_MOUNT = 9
SUBQ_FRENZY = 14
STATS_4U = 0x34
NANDO_4U = 0xf3a330                # 4U em_nando_tbl, 32-B rows {HP, attack, other: defense + 5 status} (f32)
# GU's boss spawn types (C, GU main 0x162a680, read by the quest start 0x3adbcc): 9 rows x 5 waves, each the number of
# bosses that spawn together, in record order (row 0 = 1, 1, 1, 1, 1); the next wave once the last one is gone (S, the
# log of issue #44)
SPAWN_TYPES = 0x162a680


def arc_files(data):
    return {p: (t, d) for p, t, d in arcpack.read(data)[1]}


def spawn_type(waves):
    """questData +0xB2, the boss spawn type (mhgen_editor.js mBossRushType; GU's cQuestData property list names it):
    the first row of SPAWN_TYPES whose waves are 4U's (waves = the number of bosses in each 4U spawn list, in order).
    GU reads it only in a quest of type 5 (questData +0x10, C): the quest setup 0x3abd38 takes the quest's flag word
    from table 0x162a7e0 by type (0..5 -> 3, 1, 2, 4, 0x101, 8), and the quest start 0x3adbcc / the spawn update
    0x3a08e8 use the spawn type only with flag 8; every GU quest with a spawn type is type 5 (70). Otherwise GU's start
    spawns boss slots 0 and 1 only, the later ones by an intruder roll or an appear condition (issue #53: 11373's
    third boss never came)"""
    rows = open(paths.GU_MAIN, 'rb').read()[SPAWN_TYPES:SPAWN_TYPES + 45]
    types = [t for t in range(9) if list(rows[5 * t:5 * t + len(waves)]) == waves]
    assert types, ('no GU boss spawn type has the 4U waves', waves)
    return types[0]


def stats_4u(q, R):
    """a 4U quest's boss stat rows (HP, attack, other) for the GU boss record, R = GU RomFS. 4U +0x34 = {u16 size %,
    u8, u8 HP, u8 attack, u8 other, u8, u8}; the spawn copies the three rows in this order to monster work +0x414..
    +0x416 (0x68aa30), read by the HP setup 0x934084 (column 0), attack 0x922d48 (column 1), defense 0x922d78 and the
    status code 0x91ca94 (columns 2..7). GU's em_nando_tbl (resident.arc, 16-B header) holds most of 4U's rows under
    the same numbers but not all (row 98: HP 4.3 in 4U, 3.4 in GU): checked here column by column."""
    from items4u import EXE, EXE_BASE
    rows = tuple(q[STATS_4U + 3:STATS_4U + 6])
    exe = open(EXE, 'rb').read()
    gu = {p: d for p, t, d in arcpack.read(R.read('/nativeNX/loc/arc/resident.arc'))[1]}['enemy\\resident\\em_nando_tbl']
    for row, cols in zip(rows, ((0,), (1,), range(2, 8))):
        r4 = struct.unpack_from('<8f', exe, NANDO_4U - EXE_BASE + 32 * row)
        rg = struct.unpack_from('<8f', gu, 16 + 32 * row)
        assert all(r4[c] == rg[c] for c in cols), ('GU row differs from 4U', row, r4, rg)
    return rows


def text4u(q):
    """a 4U quest's 5 language blocks -> {lang: [title, objective, failure, description, other, client, subquest]}"""
    out = {}
    langs = struct.unpack_from('<I', q, 0xBC)[0]          # -> 5 language tables
    for lang, k in LANG4U.items():
        tab = struct.unpack_from('<I', q, langs + 4 * k)[0]
        strs = []
        for i in range(7):
            o = struct.unpack_from('<I', q, tab + 4 * i)[0]
            assert o < len(q) and not o & 1, (lang, i, o)
            e = o
            while q[e:e + 2] != b'\0\0':
                e += 2
                assert e < len(q), (lang, i)
            strs.append(q[o:e].decode('utf-16-le').replace('\n', '\r\n'))
        out[lang] = strs
    return out


EMPTY_REM = struct.pack('<fI', 1.0, 1) + bytes(176)     # GU's empty rem (its rem_000000): no reward group


def rem_4u(q, row, gu_item):
    """one 4U reward row (quest header offset) -> GU rem, 184 B: f32 1.0, u32 1, 8 x {u8 condition, u8 entries}
    groups, then each group's {u16 item, u8 count, u8 chance} entries closed by {0, 0, 0xFF}. A 4U row is one group;
    condition 1 = the plain groups of GU's rows A / B (q0011413 rem_130240 adds a condition-4 group, rem_230088 not).
    gu_item(4U id) -> GU id or None: a 4U item with no GU item is left out and its chance goes to the row's most likely
    item (the row stays 100 %). 4U list flags: 0x8000, or 0x8003 on 130 of the 4U row-B lists (gathering items, ores,
    spheres): 4U draws a 0x8003 list fully at random (0xaad870), a 0x8000 one with its first entry fixed. GU's draw
    0x38211c fixes the first entry only when the caller 0x381d30 passes condition 1 or 4 (C: `cmp #4; cmpne #1`
    at 0x381e3c), so 0x8000 -> condition 1, 0x8003 -> condition 2 (until 2026-11-22 both were condition 1: the first
    entry of those rows was always drawn).
    A second list of flag 4 (row A of 4U's slay-or-repel quests, objective 0x101: Fatalis, Jhen / Dah'ren Mohran,
    Lao-Shan) is the repel list (C: 4U 0xaaeffc draws it instead of the main list when the quest state sQuest+0xad2a
    is 1 / 2; GU 0x381d30 draws slot 0's condition-4 group in the same states of sQuest+0x52, its first entry fixed as
    4U's): it becomes a condition-4 group after the main one, as GU's own Fatalis rows (q11456 rem_131131)."""
    lst = struct.unpack_from('<I', q, row)[0]
    if not lst:                                 # no list (4U m00821's row B)
        return EMPTY_REM
    flags, off = struct.unpack_from('<II', q, lst)
    assert flags in (0x8000, 0x8003), 'unexpected 4U reward list'
    groups = [(2 if flags == 0x8003 else 1, _rem_group(q, row, off, gu_item))]
    if struct.unpack_from('<H', q, lst + 8)[0] != 0xFFFF:
        flags, off = struct.unpack_from('<II', q, lst + 8)
        assert row in (0x1c, SUB_ROW_4U) and flags == 4 and struct.unpack_from('<H', q, lst + 16)[0] == 0xFFFF, \
            'unexpected 4U reward list'
        if row == 0x1c:     # GU draws a condition-4 group on slot 0 only: a subquest row's repel list is left out (S;
            groups.append((4, _rem_group(q, row, off, gu_item)))    # 4U m60109, Kushala Daora)
    groups = [(c, e) for c, e in groups if e]
    if not groups:                             # nothing GU has
        return EMPTY_REM
    head = b''.join(bytes([c, len(e)]) for c, e in groups)
    body = b''.join(b''.join(struct.pack('<HBB', *x) for x in e) + struct.pack('<HBB', 0, 0, 0xFF) for _, e in groups)
    d = struct.pack('<fI', 1.0, 1) + head + bytes(16 - len(head)) + body
    assert len(d) <= 184, (row, len(d))
    return d + bytes(184 - len(d))


def _rem_group(q, row, off, gu_item):
    """one 4U reward list's table at off -> GU group entries [[GU item, count, chance]] (rem_4u)"""
    ents, lost = [], 0
    while struct.unpack_from('<H', q, off)[0] != 0xFFFF:
        chance, item, count = struct.unpack_from('<HHH', q, off)
        gu = gu_item(item)
        if gu is None:
            lost += chance
            print('reward row %#x: 4U item %d has no GU item, its %d %% goes to the most likely item' % (row, item, chance))
        else:
            ents.append([gu, count, chance])
        off += 6
    if not ents: return []                     # no item with a GU twin (m60221's subquest: a Recruitment Poster)
    max(ents, key=lambda e: e[2])[2] += lost
    # a 4U row above 100 % (event m60213 row A: 102): read as rolled out of 100 down the list (G: 4U's roll not
    # traced), so what lies past 100 is cut, entries past it are unreachable and left out
    over, kept = sum(e[2] for e in ents) - 100, []
    if over > 0:
        print('reward row %#x: 4U chances total %d %%, the last %d %% cut (rolled out of 100, G)' % (row, 100 + over,
                                                                                                    over))
        for e in ents:
            e[2] = min(e[2], 100 - sum(k[2] for k in kept))
            if e[2]: kept.append(e)
        ents = kept
    assert sum(e[2] for e in ents) == 100 and len(ents) <= 40, ents
    return ents


# Supply box (issue #11). 4U quest header +0x08 -> list of 8-byte {u8 kind, u8 slots, u16, u32 table} closed by kind
# 0xff; a table = {u16 item, u16 count} slots (0 = empty): 32 for the box, 8 for the delivery. Gogmazios m11014 / m11035 (C, data): kind 0 -> the box (Map,
# First-aid Med+, Ration, Cleanser, ...: the reporter's 4U box), kinds 1..3 -> one second table (7 / 8 items, the
# later delivery; its trigger is not traced, G). GU supp (168 B): f32 1.0, u32 1, 40 x {u16 item, u8 count, u8 group};
# a nonzero group byte starts a delivery group, the slots before it are the box at start; questData +0x58..+0x5f
# hold the groups' conditions (S, survey of the 1854 v1.4 quests: 869 have no group, 468 `01 01 00 00 00 00 04 04` with
# group 1 at slot 4 (4 Maps at start = q0011413, the old template: "only Maps") and group 4 at slot 32, 219
# `00 00 00 00 00 00 04 04` with only group 4 at slot 32). Here (C, 2026-11-01: 4U HR / G quests of Black Gravios,
# kind 0 = Maps / Torches / Cool Drinks, kind 1 = the supplies, kind 3 = the restock, the
# layout of GU's own HR / G boxes, e.g. q11107: Maps at start, group 1 at slot 4, group 4 at slot 32): 4U kind 0 = the
# box at start, kind 1 right after it as group 1 (the first delivery), kind 3 from slot 32 as group 4, questData +0x58
# = SUPP_QD_1 with a group 1, else SUPP_QD. Until 2026-11-01 kinds 0 and 1 were both in the box at start (user: "you
# get every item at once"); Gogmazios' boxes (kind 1 empty) are unchanged.
SUPP_QD = bytes([0, 0, 0, 0, 0, 0, 4, 4])
SUPP_QD_1 = bytes([1, 1, 0, 0, 0, 0, 4, 4])
SUPP_GU_NAME = {'Power Coating': 'Power Coating Lv1',      # GU splits coatings into Lv1 / Lv2; GU's own boxes use Lv1
                'Water S': 'Water S Lv1',                  # 4U's one Water S level (Black Gravios m10923): GU's Lv1
                'Freeze S': 'Freeze S Lv1',                # 4U's one level of the element shots: GU names them Lv1
                'Thunder S': 'Thunder S Lv1',              # (audit-supply-boxes 2026-12-14: they were left out as
                'Flaming S': 'Flaming S Lv1',              # "no GU item" only because of the name)
                'Dragon S': 'Dragon S Lv1'}
# 4U items GU lacks, given as the GU item that does the same job (logged as a substitute; the package notes say so):
# the Ballista Binder (4U fortress boxes, Dah'ren Mohran) -> GU's One-shot Binder, which GU itself puts in its
# fortress / tower boxes (S). Not here, left out with a log line: the Torch (GU has no torch and no dark areas).
SUPP_GU_SUB = {'Ballista Binder': 'One-shot Binder'}
# 4U trigger records (C, audit-supply-boxes.md 1: box setup 0x6ab2f8, fill 0x6a1f7c): two 8-byte records at quest
# header +0x0C / +0x14, {u8 kind, s8 type, u16 em, u16 count, u16 0}; type 0 = none. 4U type -> GU (label, type):
# 1 time with a roll -> (1, 1); 2 N kills of em -> (2, 2) with GU's em id and the count; 3 subquest cleared -> (4, 4)
# from slot 32 (GU's type 4 needs a subquest, C); 4 minute 2 certain (tours: its table is only Paw Pass Tickets in all
# 34 4U quests that have one, C) -> not a delivery: the start box (2026-12-17, maintainer: every GU tour has its Paw
# Pass Tickets in the box at the start, GU wins over 4U's minute 2). A list kind no record names is never delivered in
# 4U (C): left out, logged.
SUPP_REC = (0x0C, 0x14)
SUPP_GU_OF = {1: (1, 1), 2: (2, 2), 3: (4, 4)}
SUPP_TYPE_TOUR = 4


def supp_records(q):
    """[(kind, type, em, count)] of the 4U quest's delivery records (type != 0)"""
    out = []
    for o in SUPP_REC:
        kind, typ, em, n, z = struct.unpack_from('<BbHHH', q, o)
        if typ: out.append((kind, typ, em, n))
    return out


def supp_needs_subquest(groups):
    """True when the questData +0x58 groups hold a GU type-4 (subquest cleared) delivery"""
    return bool(groups) and any(groups[o + 1] == 4 for o in (0, 6))


def supp_4u(q, names4u, gu_ids, log=print, em_ids=None, full=False):
    """4U quest -> (GU supp bytes, questData +0x58.. for its delivery groups or None: none). names4u = 4U item names
    (items4u.text_4u), gu_ids = {GU name: [ids]} (the first id wins: e.g. Normal S Lv2 0x65 as GU's boxes, not 0x85);
    em_ids = {4U em: GU em id} for a type-2 record. A 4U item GU lacks (4U Torch) is left out; SUPP_GU_SUB items are
    substituted (both logged). Kind 0 = the box at start; the other kinds by the trigger records (SUPP_REC): types 1 /
    2 right after the box (in record order), type 3 from slot 32, type 4 (the tours' Paw Pass Tickets) in the box. The subquest group sits in entry 2 (+0x5E), the
    others in entry 1 then 2 (GU's own layout `01 01 .. 04 04`). full: the 12 bytes +0x58..+0x63 (both entries'
    target / count); else the 8 bytes +0x58..+0x5f the older builders write (unchanged for kind == type quests)."""
    # entry byte +1 = the table's slot count (S, Black Gravios' 4U quests 2026-11-01: kinds 0 / 1 / 2 / 3 = 12 / 20 /
    # 0 / 8 or 8 / 24 / 0 / 8 slots; Gogmazios' 32 / 0 / 0 / 8, kinds 1..3 on one table)
    lst, ents = struct.unpack_from('<I', q, 8)[0], {}
    while q[lst] != 0xFF:
        ents[q[lst]] = (q[lst + 1], struct.unpack_from('<I', q, lst + 4)[0])
        lst += 8
    assert 0 in ents, 'unexpected 4U supply list %s' % ents

    def table(t, slots):
        out = []
        for i in range(slots):
            item, n = struct.unpack_from('<HH', q, t + 4 * i)
            if not item: continue
            name = names4u[item]
            ids = gu_ids.get(SUPP_GU_NAME.get(name, name))
            if not ids and name in SUPP_GU_SUB:
                ids = gu_ids.get(SUPP_GU_SUB[name])
                assert ids, ('substitute missing in GU', name)
                log('supply: 4U item %d %s -> GU %s (substitute)' % (item, name, SUPP_GU_SUB[name]))
            if not ids:
                log('supply: 4U item %d %s has no GU item, left out' % (item, name)); continue
            out.append((ids[0], n))
        return out
    box = table(ents[0][1], ents[0][0])
    recs = supp_records(q)
    named = {k for k, _, _, _ in recs}
    for k in sorted(set(ents) - {0} - named):
        if table(ents[k][1], ents[k][0]):
            log('supply: 4U kind %d has items but no trigger record: never delivered in 4U, left out' % k)
    early, later, entries = [], [], []
    for kind, typ, em, n in recs:
        assert (typ in SUPP_GU_OF or typ == SUPP_TYPE_TOUR) and kind in ents, ('4U trigger record', kind, typ, ents)
        items = table(ents[kind][1], ents[kind][0])
        if typ == SUPP_TYPE_TOUR:
            box += items
            continue
        label, gtype = SUPP_GU_OF[typ]
        target = 0
        if typ == 2:
            assert em_ids and em in em_ids, ('type-2 delivery: no GU em id for 4U em', em)
            target = em_ids[em]
        if typ == 3:
            assert not later, 'two subquest deliveries'
            later = items
            sub = (label, gtype, target, n if typ == 2 else 0)
            continue
        early.append((label, items))
        entries.append((label, gtype, target, n if typ == 2 else 0))
    if later:
        assert len(entries) <= 1, ('more than two delivery groups', recs)
        entries = (entries or [(0, 0, 0, 0)]) + [sub]
    assert len(entries) <= 2 and len(later) <= 8, recs
    slots = [(i, n, 0) for i, n in box]
    for label, items in early:
        slots += [(i, n, label if k == 0 else 0) for k, (i, n) in enumerate(items)]
    assert len(slots) <= 32 and all(n < 256 for i, n, _ in slots + [(i, n, 0) for i, n in later]), len(slots)
    slots += [(0, 0, 0)] * (32 - len(slots))
    slots += [(i, n, 4 if k == 0 else 0) for k, (i, n) in enumerate(later)] + [(0, 0, 0)] * (8 - len(later))
    supp = struct.pack('<fI', 1.0, 1) + b''.join(struct.pack('<HBB', *s) for s in slots)
    if not entries:
        return supp, None
    while len(entries) < 2: entries.append((0, 0, 0, 0))
    groups = b''.join(struct.pack('<BBHH', *e) for e in entries)
    if not full:
        assert all(e[2] == 0 and e[3] == 0 for e in entries), ('a target / count needs the 12-byte form', entries)
        groups = groups[:8]
    return supp, groups


def box_4u(qd, q, names4u, gu_ids, log=print, em_ids=None):
    """the 4U box for a GU quest (2026-12-14, audit-supply-boxes.md): supp_4u(full) and its delivery conditions written
    to questData qd[0x58:0x64] ALWAYS (12 bytes: both entries with target / count; zeros when 4U delivers nothing, so
    no template group survives); asserts a subquest (qd[0x29]) when a group waits for it (GU type 4). -> supp bytes"""
    supp, groups = supp_4u(q, names4u, gu_ids, log=log, em_ids=em_ids, full=True)
    qd[0x58:0x64] = groups or bytes(12)
    assert not supp_needs_subquest(groups) or qd[0x29], 'a delivery waits for the subquest, but the quest has none'
    return supp



# Intruders. 4U header +0x30 -> entries {u32 weight %, 0x28-byte spawn record: u32 em, u32 count, u8, u8 area, ..,
# u8 state @0xF, f32 x, y, z @0x10, u16 angle @0x20} closed by em 0xffffffff (C). 4U's roll (C, NEWSAVE_MAPREWORK.md
# C6b): the quest's chance (sub-header +0x18) activates them, then r = rand % 100 walks the weights (weight 0 never
# comes); the checks start at minute +0x80 at chance +0x82. Entry i's stats are 4U stat block 2 + i (S: m10822 /
# m10923 give their Rajang / Seregios the strong rows in block 4, the others the weak ones in blocks 2 / 3; m10805's
# one intruder block 2, C). GU has the same system (S: MHGen's rQuestData names, matched on GU's quests):
# +0xCC chance %, +0xCD first minute, +0xCE first check's chance %, +0xCF..+0xD1 per slot 2..4 an index into a u16
# table compared with a hunter value at the quest start 0x3ab588 (C; G: an HR gate, 0 on GU's tours, 0x0a on many of
# GU's Rajang / Deviljho slots), +0xD2..+0xD4 the weights of boss slots 2..4, +0x16F bit 3 set on exactly the GU
# quests with intruders (C). GU's pick 0x3ab588 (C) spreads what the eligible weights leave below 100 over them in
# proportion, so an entry left out (a 4U monster GU lacks) makes the others come more often, never "none".
INTRUDERS_4U = 0x30
QD_INTRUDE = 0xCC
INTRUDER_SLOTS = (2, 3, 4)
INTRUDER_FLAG = 0x8
INTRUDER_ICON = 106             # GU's board icon of an intruder (board_icons)
# GU's board icon of a delivery quest by the delivered item's icon (itemData +0x10): GU's 71 quests with a type-5
# objective show the item, never a boss (q10412 / q11228 have one), one board icon per item icon (C, v1.4 RomFS):
# mushrooms 1 -> 114, fish 2 -> 111, bugs 6 -> 113, ores and stones 9 -> 110, livers 13 -> 112, eggs 15 -> 109
DELIVER_ICON = {1: 114, 2: 111, 3: 117, 4: 112, 5: 117, 6: 113, 8: 117, 9: 110, 10: 112, 11: 117, 12: 117, 13: 112,
                14: 110, 15: 109, 22: 112, 50: 117, 94: 117}


def intrude_4u(q):
    """(chance %, first minute, first check's chance %) of a 4U quest's intruders (C, 4U v1.1: 0x69b504 / 0x69c664
    roll rand % 100 < quest + [quest] + 0x18; 0x6a6d2c checks from minute quest +0x80 at chance quest +0x82, a miss
    retries 3 minutes later at +10 %; Felyne Gamechanger, food skill 52, makes it 100 % / 100 %)"""
    sub = struct.unpack_from('<I', q, 0)[0]
    chance, = struct.unpack_from('<I', q, sub + 0x18)
    minute, start = struct.unpack_from('<HH', q, 0x80)
    assert chance <= 100 and start <= 100 and minute < 256, (chance, minute, start)
    return chance, minute, start


def outbreak_icons(q4):
    """board icon bytes of 4U's OUTBREAK icons in a 4U quest's +0xE8 list, in its order (4U lists them after the boss
    icons: 88 frenzy, 123 Apex; C over all 620 quests): our atlas' cells (tools/alloc.py ICON_OUTBREAK*). DANGER (84)
    is not taken: GU has its own (the maintainer, 2026-11-29)"""
    import alloc
    cell = {88: alloc.ICON_OUTBREAK, 123: alloc.ICON_OUTBREAK_APEX}
    return [alloc.board_byte(cell[v]) for v in struct.unpack_from('<5H', q4, 0xE8) if v in cell]


def board_icons(qd, icons, q4):
    """questData +0xD6 (5 bytes): the boss icons, 4U's OUTBREAK icons (outbreak_icons), then GU's intruder icon 106
    when qd has intruders (+0x16F bit 3 and a monster in a slot of INTRUDER_SLOTS, so call it after the intruders are
    set; a template's flag kept without intruder records gets no icon): GU lists 106 once, after the boss icons, on
    415 of its 417 quest files with intruders (C, v1.4 RomFS; q713 / q906 lack it), and 4U lists DANGER 84 after its
    OUTBREAK icon (m10830: 102, 88, 84), so 106 takes DANGER's place"""
    has = struct.unpack_from('<H', qd, 0x16F)[0] & INTRUDER_FLAG and \
        any(struct.unpack_from('<H', qd, 0x64 + 13 * s)[0] for s in INTRUDER_SLOTS)
    qd[0xD6:0xDB] = bytes((list(icons) + outbreak_icons(q4) + [INTRUDER_ICON] * bool(has) + [0] * 5)[:5])


def deliver_icon(R, item):
    """board icon of a quest whose objective delivers GU item `item` (DELIVER_ICON): board_icons takes it in place of
    the bosses' icons"""
    d = arc_files(R.read('/nativeNX/loc/arc/resident.arc'))['table\\itemData'][1]
    icon = d[8 + 44 * item + 0x10]                 # 44-byte records after an 8-byte header (tools/items4u.py)
    if icon not in DELIVER_ICON:
        raise KeyError('GU item %d has icon %d: no GU delivery quest shows such an item (quest4u.DELIVER_ICON)'
                       % (item, icon))
    return DELIVER_ICON[icon]


def degrees(angle):
    """a 4U 16-bit angle -> degrees in (-180, 180]"""
    d = angle * 360.0 / 65536.0
    return d - 360.0 if d > 180.0 else d


def intruders_4u(q):
    """a 4U quest's intruder list: [dict(weight, em, area, pos=(x, y, z), angle, state, block)], entries of weight 0
    left out (4U never picks them)"""
    o, out, i = struct.unpack_from('<I', q, INTRUDERS_4U)[0], [], 0
    while o and struct.unpack_from('<I', q, o + 4)[0] != 0xFFFFFFFF:
        w, em = struct.unpack_from('<II', q, o)
        r = o + 4
        if w:
            out.append(dict(weight=w, em=em, area=q[r + 9], pos=struct.unpack_from('<3f', q, r + 0x10),
                            angle=struct.unpack_from('<H', q, r + 0x20)[0], state=q[r + 0xF], block=2 + i))
        o += 0x2C
        i += 1
    assert i <= 3, ('more 4U intruders than stat blocks 2..4', i)
    return out


def intruders_gu(R, qd, q4, keep, base_set, set_name):
    """4U's intruders GU has -> GU's intruder system in qd (bytearray questData): boss slots 2.. in 4U's order, the
    weights, 4U's chance and timing, +0x16F bit 3. keep = {4U em: (GU ID, GU quest, its boss slot)}: that GU record
    (an intruder of the same rank: the species' own where GU has one, else another of GU's lesser intruders of the
    rank, which all share their rows) gives restore count, rows, difficulty, size table and stamina; the size is 4U's
    stat block's (0 -> 100, G as the bosses'). base_set = the setEmMain the quest's bosses are built from: each
    intruder's has round 0 (GU's intruders, q11124), 4U's area, x / y / z and angle in degrees (tools/tour4u.py,
    S). set_name(GU ID, slot) -> its name. Returns ([(slot, name, setEmMain)], info, [4U em left out])."""
    ents = intruders_4u(q4)
    kept = [e for e in ents if e['em'] in keep]
    assert len(kept) <= len(INTRUDER_SLOTS) and not any(qd[0x64 + 13 * s:0x64 + 13 * (s + 1)] != bytes(13)
                                                        for s in INTRUDER_SLOTS[:len(kept)]), 'intruder slots taken'
    sets, info = [], []
    for slot, e in zip(INTRUDER_SLOTS, kept):
        gid, gq, gs = keep[e['em']]
        d = arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % gq))['loc\\quest\\questData\\questData_%07d' % gq][1]
        b = struct.unpack_from('<HBBBBBBBHBB', d, 0x64 + 13 * gs)
        assert gs in INTRUDER_SLOTS and b[0] and struct.unpack_from('<H', d, 0x16F)[0] & INTRUDER_FLAG and \
            (d[0x12], d[0x13]) == (qd[0x12], qd[0x13]), ('not a GU intruder of this rank', gq, gs, hex(gid))
        size = struct.unpack_from('<H', q4, STATS_4U + 8 * e['block'])[0] or 100
        struct.pack_into('<HBBBBBBBHBB', qd, 0x64 + 13 * slot, gid, 0, 0, b[3], b[4], b[5], b[6], b[7], size, b[9],
                         b[10])
        se = bytearray(base_set)
        struct.pack_into('<I', se, 8, 0)
        struct.pack_into('<I4f', se, 0x0C, e['area'], degrees(e['angle']), *e['pos'])
        sets.append((slot, set_name(gid, slot), bytes(se)))
        info.append('slot %d %#x weight %d state %d area %d rows %d/%d/%d size %d (GU q%d slot %d%s)' % (
            slot, gid, e['weight'], e['state'], e['area'], b[4], b[5], b[6], size, gq, gs,
            '' if b[0] == gid else ': %#x' % b[0]))
    chance, minute, start = intrude_4u(q4)
    w = [e['weight'] for e in kept]
    # GU's pick (0x3ab588, C) hands a left-out monster's weight to the kept ones, where 4U's brought no intruder: the
    # quest chance shrinks by that share, so each kept monster comes as often as in 4U (the maintainer, 2026-11-29)
    if kept and len(kept) < len(ents):
        chance = round(chance * sum(w) / sum(e['weight'] for e in ents))
        info.append('quest chance %d %% (4U %d %% x kept weight share)' % (chance, intrude_4u(q4)[0]))
    qd[QD_INTRUDE:QD_INTRUDE + 9] = bytes([chance, minute, start, 0, 0, 0] + w + [0] * (3 - len(w))) if kept \
        else bytes(9)
    flags = struct.unpack_from('<H', qd, 0x16F)[0]
    struct.pack_into('<H', qd, 0x16F, flags | INTRUDER_FLAG if kept else flags & ~INTRUDER_FLAG)
    return sets, info, [e['em'] for e in ents if e['em'] not in keep]

def gmd(name, strings, unk):
    body = b''.join(s.encode('utf-8') + b'\0' for s in strings)
    n = name.encode('ascii')
    return (b'GMD\0' + struct.pack('<IIIQIIII', 0x10302, 0, unk, 0, len(strings), 0, len(body), len(n))
            + n + b'\0' + body)


def gmd_unpack(d):
    cnt, _, size, nl = struct.unpack_from('<IIII', d, 0x18)
    return d[0x28:0x28 + nl].decode(), d[0x29 + nl:].split(b'\0')[:cnt], struct.unpack_from('<I', d, 0xC)[0]


def ref(t, name):
    n = name.encode('ascii'); assert len(n) < 16, name
    return struct.pack('<I16s', t, n)


def battlequarters_plus(d, fort_hp=600):
    """the questPlus of a quest on the Battlequarters alias (stage 26: Gogmazios' --bq quests, the Apex quests on 4U
    m19), from a template's plain one (rQuestPlus 0x26bec21c, 25 B: f32 1.0, u32 1, then cQuestPlus fields in
    registration order 0x37ba10: u8 mIsRail @8, u8 mIsRailStart @9, u16 mRailOpenTime @10, mRailStartTime @12,
    mRailReuseTime @14 (Rail* = stage 9 only, 0x504e64), u8 mIsGekiryu @16, u16 mGekiryuStartTime @17,
    mGekiryuReuseTime @19 (seconds: GU 0x503c18 / 0x503fa8 multiply by 60 frames), u16 mFortHpS @21, mFortHpL @23).
    Dragonator as 4U Battlequarters: usable at once, reuse after 600 s (4U 0x6b0ce0: fps * 10 * 60). Needs
    monsters/4u/gogmazios/module/stage_gimmick.c (alias Dragonator without siege).
    fort_hp: mFortHpS / L (default 600 = every quest built so far; the Great Desert's Dah'ren quests pass 4U's 1000)."""
    b = bytearray(d)
    assert len(b) == 25 and b[:8] == bytes.fromhex('0000803f01000000') and not any(b[8:]), b.hex()
    b[16] = 1
    struct.pack_into('<HH', b, 17, 0, 600)
    # fortress HP: 0 = fortress already destroyed on stage 26 -> instant quest fail (in-game test 2026-10-18, also the
    # first questPlus_0000 Fortress test); Lao's siege questPlus_0026 uses 600 / 600
    struct.pack_into('<HH', b, 21, fort_hp, fort_hp)
    return bytes(b)


def quest_gmds(tpl, tpl_id, sid, t4):
    """questData_<sid>_<lang> GMDs from the 4U text (text4u), the template's unk word; checks first that the GMD writer
    reproduces the template's files byte for byte"""
    for lang in QLANGS:
        d = tpl['%s\\quest\\questData\\questData_%07d_%s' % (lang, tpl_id, lang)][1]
        name, strs, unk = gmd_unpack(d)
        assert gmd(name, [s.decode('utf-8') for s in strs], unk) == d, lang
    import translate
    gmds, missing = {}, []
    for lang in QLANGS:
        title, obj, fail, desc, other, client, sub = t4[lang if lang in LANGS else 'eng']
        strs = [title, client, desc, other, obj, fail, sub]       # translate.QUEST_FIELDS order
        if lang not in LANGS:
            strs = [translate.game_text(lang, 'quests', '%d.%s' % (int(sid), f), s, missing) if s else s
                    for f, s in zip(translate.QUEST_FIELDS, strs)]
        unk = gmd_unpack(tpl['%s\\quest\\questData\\questData_%07d_%s' % (lang, tpl_id, lang)][1])[2]
        gmds[lang] = gmd('questData_' + sid, strs, unk)
    if missing: print('quest %s: %d strings without a translation (English shown; tools/translate.py check)' % (sid, len(missing)))
    return gmds


def assemble(res, link, gmds, qd, sid):
    """quest arc + loose files -> {RomFS path under nativeNX: bytes}. res = [(path, type, data)] of the resources
    questLink names. v1.4 positional layout: questData = arc entry [count-1] (0x3ba6dc), questLink = [count-9]
    (0x3ba840, path must contain "Link"; v1.0 used [count-7]): questLink, the 7 QLANGS GMDs, questData, as GU's own
    v1.4 quests (without the 9 entries questLink is null and 0x3ade34 skips the whole quest setup). Loose GMDs: all 7
    QLANGS: the boards load each quest's text as loose <lang>\\quest\\questData\\questData_<ID>_<lang> in every language
    (C, test 2026-11-10 log); without the chT / chS files a Chinese game showed the ported quests in English."""
    ents = res + [('loc\\quest\\questLink\\questLink_' + sid, T_LINK, link)]
    ents += [('%s\\quest\\questData\\questData_%s_%s' % (l, sid, l), T_GMD, gmds[l]) for l in QLANGS]
    assert len(qd) == QD_SIZE
    ents += [('loc\\quest\\questData\\questData_' + sid, T_QD, qd)]
    assert len(ents) >= 9 and ents[-9][1] == T_LINK and 'Link' in ents[-9][0] and ents[-1][1] == T_QD
    arc = arcpack.build(ents)
    assert arc_files(arc) == {p: (t, d) for p, t, d in ents}
    files = {'loc/arc/quest/q%s.arc' % sid: arc,
             'loc/quest/questData/questData_%s.ext' % sid: qd,
             'loc/quest/questLink/questLink_%s.qdl' % sid: link}
    files.update({'%s/quest/questData/questData_%s_%s.gmd' % (l, sid, l): gmds[l] for l in QLANGS})
    return files


def write(out_romfs, files):
    """files of assemble() -> <out_romfs>/nativeNX/..."""
    out = os.path.join(out_romfs, 'nativeNX')
    for rel, data in files.items():
        p = os.path.join(out, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'wb').write(data)
        print('%6d %s' % (len(data), p))


FRENZY_C = os.path.join(os.path.dirname(HERE), 'module', 'frenzy.c')     # s_quests
SET_EMPTY = 'b_m00em000_00'


def _f32(v):
    return struct.unpack('<f', struct.pack('<f', v))[0]


def port_items(pkg, mod):
    """{4U item: GU item} of another port's own materials (its items tool's ITEMS_4U on its allocations.toml items),
    for a partner's rewards: they ship with the core whether that package is installed or not"""
    import alloc, importlib
    sys.path.insert(0, os.path.join(paths.monster(pkg), 'tools'))
    items = importlib.import_module(mod).ITEMS_4U
    first, last = alloc.monster(pkg)['items']
    assert last - first + 1 == len(items), (pkg, 'allocations.toml items', first, last, len(items))
    return {k: first + i for i, k in enumerate(items)}


NIGHT_MAPS = ('dunes_night',)    # map packages whose quests need Hot Drinks (night_drinks)


def night_quest(qid):
    """True when allocations.toml quest_maps puts quest qid on a NIGHT_MAPS map (2026-12-08: the night Dunes, whose
    areas 2 / 7 are cold: 4U m18's temperatures, maps/4u/dunes_night/tools/build_dunes_night.py temperatures)"""
    import alloc
    return any(q == qid and mp in NIGHT_MAPS for m in alloc.monsters(alloc.load()) for q, mp in m.get('quest_maps', []))


def night_drinks(R, qid, supp, log=print):
    """the supply box of quest qid with Hot Drinks for Cool Drinks when it runs on a night map (night_quest; else
    unchanged): 4U's night Dunes boxes hold Hot Drinks (C: m00812 / m00818 / m01014 / m10902 / m10914 / m10921 /
    m10924 / m11011 / m11020), GU's Dunes boxes Cool Drinks (the hot day map). The builders took GU's day boxes or
    swapped 4U's Hot Drinks for Cool ones while these quests ran on GU's Dunes; slots, counts and groups stay"""
    if not night_quest(qid):
        return supp
    import gmd as gmdlib, gear4u
    it = gmdlib.gmd_strings(gear4u.gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\itemData_eng'])
    cool, hot = (next(i // 2 for i in range(0, len(it), 2) if it[i] == n) for n in ('Cool Drink', 'Hot Drink'))
    supp = bytearray(supp)
    hits = [s for s in range(40) if struct.unpack_from('<H', supp, 8 + 4 * s)[0] == cool]
    for s in hits:
        struct.pack_into('<H', supp, 8 + 4 * s, hot)
    log('q%d (night Dunes): supply Cool Drink -> Hot Drink in %d slot(s)' % (qid, len(hits)))
    return bytes(supp)


def guest_add_rows():
    """allocations.toml [[monster.guest_add]] (module/quest.c port_guest_add): [(quest, id, slot, weight, restore,
    vital, attack, other, diff, size, size_tbl, stamina, area, yaw, x, y, z)] (floats as float32)"""
    import alloc
    return [(g['quest'], m['em_id'], g['slot'], g['weight'], *g['record'], g['size'], g['size_table'], g['stamina'],
             g['area'], _f32(g['angle']), *map(_f32, g['pos'])) for m in alloc.load()['monster']
            for g in m.get('guest_add', [])]


def frenzy_quest_rows():
    """{(quest, GU ID, slot): state} of module/frenzy.c s_quests (FRENZY_ARC_ONLY = 0xff)"""
    import re
    src = open(FRENZY_C, encoding='utf-8').read()
    return {(int(q), int(g, 16), int(sl)): 0xff if st == 'FRENZY_ARC_ONLY' else int(st)
            for q, g, st, sl in re.findall(r'\{ *(\d+), *(0x[0-9a-f]+), *(\w+), *(\d+) *\}', src)}


def owner_quest(path_arc, qid):
    """(questData, [5 setEmMain names], {set name: data}) of a built quest arc"""
    f = arc_files(open(path_arc, 'rb').read())
    qd = f['loc\\quest\\questData\\questData_%07d' % qid][1]
    tl = f['loc\\quest\\questLink\\questLink_%07d' % qid][1]
    names = [tl[8 + 20 * i + 4:8 + 20 * (i + 1)].split(b'\0')[0].decode() for i in range(5)]
    sets = {n.split('\\')[-1]: d for n, (t, d) in f.items() if t == T_SET}
    return qd, names, sets


def guest_add_check(R, guest, owner_arc, qid, q4, em4u, gu_ref, log=print):
    """A 4U intruder that another package's quest builder left out, added by the core while the guest is installed
    (module/quest.c port_guest_add): the allocations.toml guest_add row this quest and guest need, as intruders_gu would
    have built it into the owner's quest (the first empty intruder slot after the owner's, 4U's weight, area, angle,
    position and size, the GU record gu_ref = (GU quest, slot) of an intruder of the guest's species and the quest's
    rank), asserted against module/quest.c, module/frenzy.c (4U's state +0xF on the slot), allocations.toml guest_in and
    the owner's built file (slot empty, its chance = 4U's kept share without the guest). Returns the row.
    gu_ref = (GU quest, slot, kin): where GU has no intruder of the guest's species at that rank, the record of kin, a
    species of the same GU intruder row group (GU splits its intruder rows by species into groups at every star:
    monsters/4u/purple_gypceros/tools/build_em009_01_quest.py, Boss records); the caller says why."""
    import alloc
    g = alloc.monster(guest)
    assert qid in g.get('guest_in', []), (guest, qid, 'not in its guest_in')
    qd, names, sets = owner_quest(owner_arc, qid)
    ents = intruders_4u(q4)
    e = [x for x in ents if x['em'] == em4u]
    assert len(e) == 1, (qid, em4u, 'not one 4U intruder entry')
    e = e[0]
    kept = [s for s in INTRUDER_SLOTS if struct.unpack_from('<H', qd, 0x64 + 13 * s)[0]]
    free = [s for s in INTRUDER_SLOTS if s not in kept and names[s] == SET_EMPTY and not qd[QD_INTRUDE + 6 + s - 2]]
    assert kept and free and free[0] > max(kept), (qid, 'owner intruder slots', kept, free)
    slot = free[0]
    w_kept = [qd[QD_INTRUDE + 6 + s - 2] for s in kept]
    # the core grows the owner's chance by the guest's weight share, c (all + w) / all half up: it must be 4U's chance
    # times the kept share with the guest (intruders_gu's rule), so the quest is the one built with him
    chance4, minute, start = intrude_4u(q4)
    all4 = sum(x['weight'] for x in ents)
    c, all_ = qd[QD_INTRUDE], sum(w_kept)
    assert c == round(chance4 * all_ / all4), (qid, 'owner chance', c, chance4, all_, all4)
    core = (c * (all_ + e['weight']) * 2 + all_) // (2 * all_)
    assert core == round(chance4 * (all_ + e['weight']) / all4), (qid, 'chance', c, core, chance4)
    assert (qd[QD_INTRUDE + 1], qd[QD_INTRUDE + 2]) == (minute, start), (qid, 'timing')
    assert struct.unpack_from('<H', qd, 0x16F)[0] & INTRUDER_FLAG, (qid, 'owner quest without the intruder flag')
    d = arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % gu_ref[0]))[
        'loc\\quest\\questData\\questData_%07d' % gu_ref[0]][1]
    b = struct.unpack_from('<HBBBBBBBHBB', d, 0x64 + 13 * gu_ref[1])
    assert gu_ref[1] in INTRUDER_SLOTS and b[0] == (gu_ref[2] if len(gu_ref) > 2 else g['standin_id']) and \
        struct.unpack_from('<H', d, 0x16F)[0] & INTRUDER_FLAG and (d[0x12], d[0x13]) == (qd[0x12], qd[0x13]), \
        ('not a GU intruder of the guest species and this rank', gu_ref, hex(b[0]))
    size = struct.unpack_from('<H', q4, STATS_4U + 8 * e['block'])[0] or 100
    want = (qid, g['em_id'], slot, e['weight'], b[3], b[4], b[5], b[6], b[7], size, b[9], b[10], e['area'],
            _f32(degrees(e['angle'])), *[_f32(v) for v in e['pos']])
    rows = [r for r in guest_add_rows() if r[:2] == (qid, g['em_id'])]
    assert rows == [want], ('allocations.toml guest_add row', rows, want)
    fz = frenzy_quest_rows()
    st = {k: v for k, v in fz.items() if k[0] == qid and k[1] == g['em_id']}
    assert st == ({(qid, g['em_id'], slot + 1): e['state']} if e['state'] else {}), ('module/frenzy.c row', st, e)
    log('guest add %d (%s): slot %d %#x (stand-in %#x) weight %d of 4U %s, rows %d/%d/%d (GU q%d slot %d), size %d, '
        'area %d, yaw %.2f, pos %s, state %d; chance %d %% -> %d %% (4U %d %%)' % (
            qid, guest, slot, g['em_id'], g['standin_id'], e['weight'], [x['weight'] for x in ents], b[4], b[5], b[6],
            gu_ref[0], gu_ref[1], size, e['area'], degrees(e['angle']), e['pos'], e['state'], c, core, chance4))
    return want


def guest_swap_check(guest, owner_arc, qid, em4u, spawn, log=print, yaw=True):
    """A guest that replaces a GU stand-in already in another package's quest (allocations.toml guest_in, the core's
    stand-in swap while installed): the owner's boss records name the guest's standin_id once, its setEmMain holds
    4U's area, position and angle, and the module/frenzy.c rows naming the guest there are 4U's state: none for state
    0, else one row of that state on any slot (0) or on its own (Brute Tigrex in Black Gravios' 11451, 2026-12-14).
    spawn = (area, (x, y, z), u16 angle, state) of 4U's spawn record. yaw=False: the angle is not compared (kept for
    an owner builder that does not write 4U's u16 angle at +0x20; none since Black Gravios 1.0.10, 2026-12-14)."""
    import alloc
    g = alloc.monster(guest)
    assert qid in g.get('guest_in', []), (guest, qid, 'not in its guest_in')
    qd, names, sets = owner_quest(owner_arc, qid)
    slots = [s for s in range(5) if struct.unpack_from('<H', qd, 0x64 + 13 * s)[0] == g['standin_id']]
    assert len(slots) == 1, (qid, 'stand-in records', slots)
    se = sets[names[slots[0]]]
    area, ang = struct.unpack_from('<If', se, 0x0C)
    pos = struct.unpack_from('<3f', se, 0x14)
    assert (area, pos, ang if yaw else 0) == (spawn[0], tuple(_f32(v) for v in spawn[1]),
                                              _f32(degrees(spawn[2])) if yaw else 0), (qid, 'set', area, pos, ang, spawn)
    fz = frenzy_quest_rows()
    st = {k[2]: v for k, v in fz.items() if k[0] == qid and k[1] == g['em_id']}
    assert (len(st) == 1 and set(st) <= {0, slots[0] + 1} and list(st.values()) == [spawn[3]]) if spawn[3] else \
        not st, (qid, '4U state', spawn[3], 'module/frenzy.c rows', st)
    log('guest swap %d (%s): slot %d %#x -> %#x, area %d, pos %s, yaw %.2f (4U em %d, state %d)' % (
        qid, guest, slots[0], g['standin_id'], g['em_id'], area, pos, ang, em4u, spawn[3]))
    return slots[0]


def guest_intruder_check(guest, owner_arc, qid, q4, em4u, log=print):
    """A guest that another package's quest builder put in as an intruder under its standin_id (allocations.toml
    guest_in; Brute Tigrex in Black Diablos' 11378, 2026-12-14): one intruder slot names the stand-in, with 4U's
    weight (the owner's weights are 4U's, its quest chance 4U's: every 4U intruder is in), its setEmMain holds 4U's
    area, position and angle, and module/frenzy.c holds 4U's state +0xF on its slot (none for state 0)."""
    import alloc
    g = alloc.monster(guest)
    assert qid in g.get('guest_in', []), (guest, qid, 'not in its guest_in')
    qd, names, sets = owner_quest(owner_arc, qid)
    ents = intruders_4u(q4)
    e = [x for x in ents if x['em'] == em4u]
    assert len(e) == 1, (qid, em4u, 'not one 4U intruder entry')
    e = e[0]
    slots = [s for s in INTRUDER_SLOTS if struct.unpack_from('<H', qd, 0x64 + 13 * s)[0] == g['standin_id']]
    assert len(slots) == 1, (qid, 'stand-in intruder records', slots)
    slot = slots[0]
    assert struct.unpack_from('<H', qd, 0x16F)[0] & INTRUDER_FLAG, (qid, 'no intruder flag')
    ws = [qd[QD_INTRUDE + 6 + s - 2] for s in INTRUDER_SLOTS]
    assert sorted(w for w in ws if w) == sorted(x['weight'] for x in ents) and ws[slot - 2] == e['weight'], (
        qid, 'weights', ws, [x['weight'] for x in ents])
    assert tuple(qd[QD_INTRUDE:QD_INTRUDE + 3]) == intrude_4u(q4), (qid, 'chance / timing', qd[QD_INTRUDE:QD_INTRUDE + 3])
    area, ang = struct.unpack_from('<If', sets[names[slot]], 0x0C)
    pos = struct.unpack_from('<3f', sets[names[slot]], 0x14)
    assert (area, pos, ang) == (e['area'], tuple(_f32(v) for v in e['pos']), _f32(degrees(e['angle']))), (
        qid, 'set', area, pos, ang, e)
    fz = frenzy_quest_rows()
    st = {k: v for k, v in fz.items() if k[0] == qid and k[1] == g['em_id']}
    assert st == ({(qid, g['em_id'], slot + 1): e['state']} if e['state'] else {}), ('module/frenzy.c row', st, e)
    log('guest intruder %d (%s): slot %d %#x -> %#x, weight %d of 4U %s, chance %d %% from minute %d, area %d, pos %s, '
        'yaw %.2f, state %d' % (qid, guest, slot, g['standin_id'], g['em_id'], e['weight'], [x['weight'] for x in ents],
                                qd[QD_INTRUDE], qd[QD_INTRUDE + 1], area, pos, ang, e['state']))
    return slot


def spawn_4u_of(q, em):
    """(area, (x, y, z), u16 angle, state +0xF) of a 4U quest's one boss spawn record of em (every spawn list)"""
    tbl, out = struct.unpack_from('<I', q, 0x28)[0], []
    for li in range(4):
        rec = struct.unpack_from('<I', q, tbl + 4 * li)[0]
        while rec and rec + 4 <= len(q) and struct.unpack_from('<I', q, rec)[0] != 0xFFFFFFFF:
            if struct.unpack_from('<I', q, rec)[0] == em:
                out.append((q[rec + 9], struct.unpack_from('<3f', q, rec + 0x10),
                            struct.unpack_from('<H', q, rec + 0x20)[0], q[rec + 0xF]))
            rec += 0x28
    assert len(out) == 1, ('not one 4U spawn record of em', em, out)
    return out[0]
