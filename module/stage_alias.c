/* Stage aliases (core): a ported arena as an alias of a GU stage (monsters/gogmazios/notes/stage.md "Alias design",
 * monsters/dalamadur/notes/speartip-crag.md section 6).
 *
 * A package's converted stage arcs keep the GU stage's INTERNAL paths (stage\m26d\..., stage\m18d\...), so every file
 * ID the game computes for that stage resolves (by path hash, 0x152960) to them; they ship at new RomFS paths (folder
 * m<NN>, allocations.toml stage_alias = [GU stage, folder]) and the GU stage's own files stay untouched. While a quest
 * of that monster (or a Harvest Tour of that map, maps/<map>/package.toml [[tour]]) runs, the arc path builder writes the folder number for the GU stage number (stage_path_c) for the
 * kinds the package lists (package.toml [stage] kinds), and GU's quest-start KowareObj command 0 is held for the
 * areas it lists (hold_kobj_areas: 4U stages start with their breakables intact, GU opens every one).
 *
 * Hook stage_path @0x15339c(_, String *out, kind, p1 = stage, [sp] p2 = area) -> bool, the arc path builder of the
 * resource-request list (caller 0x1529a8(mgr, kind, p1, p2, owner); records keyed by (kind, p1, p2, owner), released by
 * key at 0x152ef8, so the key keeps the GU stage and only the path string changes). Stage kinds, p1 = stage:
 *   49 "stage\mapUI\m%02dd\a%02d_ui_%s"  54 "stage\map_com\m%02d"     55 "stage\map_com\m%02d_%s"
 *   56 "stage\m%02dd\m%02dd"             57 "stage\m%02dn\m%02dn"     58 "stage\m%02dd\a%02d"   59 "stage\m%02dn\a%02d"
 * Stage requests come from 0x50373c (stage = byte [[0x188ca48]+0x48], set at 0x6c0380 from the quest record of the
 * accepted quest; release 0x503854), so "the alias stage and our quest" go together by construction.
 * Hook stage_kobj_bcast @0x500d18 (inside 0x500cb4, r0 = kobj): GU's quest start (0x42e8 -> 0x500cb4, host, non-siege)
 * sends command 0 to EVERY kobj; for a held area it becomes command 1 (no case in 0x514f9c: returns).
 * Hooks stage_maprec / stage_wholerec: the map records of the converted mapUI / whole-map arcs (kinds 49 / 55; see
 * there and monsters/gogmazios/notes/port-checklist.md "Arena 4", Map UI). */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "port.h"
#include "frenzy.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR, SP0 };   /* SP0 = first stack argument (p2) */

#define KOBJ_AREA 0x182u                         /* uKowareObj u8 mAreaNo (0x516b34) */
#define KOBJ_ID   0x188u                         /* u8 mId */

int stage_path_c(uint32_t *regs)
{
    uint32_t kind = regs[R2];
    const struct port_stage *s = port_running_stage();
    frenzy_arc_path(regs);                       /* the same builder serves the enemy arcs (frenzy.c) */
    if (!s || regs[R3] != s->from || kind < 48 || kind >= 80 || !(s->kinds >> (kind - 48) & 1)) return 0;
    regs[R3] = s->folder;
    logf("port: %s stage path kind %u area %u -> m%u (quest %u)", s->name, kind, regs[SP0], regs[R3], port_quest_id());
    return 0;
}

int stage_kobj_bcast_c(uint32_t *regs)
{
    static uint32_t s_n;
    uint8_t *k = (uint8_t *)(uintptr_t)regs[R0];
    const struct port_stage *s = port_running_stage();
    if (!k || !s || k[KOBJ_AREA] >= 8 || !(s->hold >> k[KOBJ_AREA] & 1)) return 0;
    regs[R1] = 1;                     /* command 1: no case in 0x514f9c (returns) */
    if (++s_n <= 8) logf("port: %s stage: quest-start command 0 held for area-%u KowareObj %x (mId %u)",
                         s->name, k[KOBJ_AREA], (uint32_t)k, k[KOBJ_ID]);
    return 0;
}

/* GU monster area moves on a map's alias (maps/sunken_hollow/notes/sunken-hollow.md section 18). The area-move setup
 * 0x8f004 reads the host map's resident area_link record (resident.arc enemy\area_link\enemy, enemy+0x762c =
 * 0x69d9e8(res, map) at 0x70c48; never released, 0x6edb8 clears the pointer), which describes the GU stage: +6
 * mCeilingArea (a flyer in such an area walks out: move type 0 -> 1, 6 -> 5, C 0x8f3a4) and its hop table
 * (0xb317c(enemy, area, next) = 0x698eb4(record, area, next) != 1: no direct exit -> the area_act_tbl "sub" move type,
 * C 0x8f348; area / next = enemy+0x1054 / +0x73f8, C 0x8f19c). For a map that gives them (package.toml [stage]
 * ceiling_areas / links) both come from the map; GU's record stays untouched, and a map without them keeps the host's.
 * stage_ceiling @0x8f3a4 (`ldrh r2, [r2, #6]`, r2 = the record): r2 -> a 4-u16 block holding the alias's mask at +6.
 * stage_direct @0xb317c (entry): the answer from the alias's exits. */
int stage_ceiling_c(uint32_t *regs)
{
    static uint16_t s_rec[4];
    const struct port_stage *s = port_running_alias();
    if (!s || !s->ceiling) return 0;
    s_rec[3] = s->ceiling;
    regs[R2] = (uint32_t)(uintptr_t)s_rec;
    return 0;
}

int stage_direct_c(uint32_t *regs)
{
    static uint32_t s_n;
    const struct port_stage *s = port_running_alias();
    if (!s || !s->has_links) return 0;
    uint32_t a = regs[R1], b = regs[R2];
    int direct = a < PORT_STAGE_AREAS && b < 16 && (s->links[a] >> b & 1);
    if (++s_n <= 20) logf("port: %s area move %u -> %u: %s exit", s->name, a, b, direct ? "direct" : "no direct");
    regs[R0] = !direct;
    return 1;
}

/* sSoundControl's per-monster battle state (0x4e4cd4..: rec+0x2c0 in {1, 2} -> the discovery jingle 0x4e5240 and the
 * battle theme), switched on the em type (0x4e4d44): Khezu's case 0x4e4880 keeps it only on maps 9 / 10 / 15 (mask
 * 0x8600, GU's arena-type maps: the same test picks the arena music in 0x4e60d4) and clears it elsewhere, so GU's
 * Khezu has neither on a field map (C). 4U gives Khezu the stage battle theme like any monster without its own (4U
 * selector 0x30e16c: em 36 -> stage sequence 11, C); a map with battle_sound_khezu takes the default case (MID_EXIT
 * 0x4e4eb4) while a quest on it runs. */
int stage_khezu_sound_c(uint32_t *regs)
{
    static uint32_t s_n;
    const struct port_stage *s = port_running_alias();
    (void)regs;
    if (!s || !s->khezu_battle) return 0;
    if (++s_n <= 4) logf("port: %s Khezu battle state kept (sound control)", s->name);
    return 1;
}

/* Stage name on the boards / quest info (allocations.toml [monster.append] stage_name, its TXTA string: the stage's
 * board_name, for the quests of every monster using that stage and for its map's tours). GU's only
 * readers of the stage-name table 0x1634f74 (questMessage index per stage, 24 -> 116 "Ruined Pinnacle"; word
 * 0x183ff9c) store the index at this+0xf8 (C, xref of the word):
 *   stage_name_list @0x614840 `str r0, [r4, #0xf8]`: r5 = a quest record (stage +0x10 via `ldrsb [r5, #16]`);
 *   stage_name_quest @0x6149c8 the same store for the quest manager's record [[0x188ad90]+0xa4] (0x3a30f4 reads its
 *     stage +0x10 the same way).
 * Record +8 = quest ID (questData file +12; the setup 0x3ade34 copies it to [[0x188ad90]+0xe0], port.c), +0x10 = s8
 * stage (file +20). S for the record layout, C for the reads. */
static const struct port_stage *quest_stage(uint32_t id)  /* a listed quest's stage while its owner is installed */
{
    int m = port_quest_owner(id, 0), t, s = m >= 0 ? port_quest_stage(m, id) : 0;
    if (m >= 0) return s && port_installed(m) ? &port_stages[s - 1] : 0;
    t = port_tour_of(id);
    return t >= 0 && port_tours[t].stage && port_tour_present(t) ? &port_stages[port_tours[t].stage - 1] : 0;
}

static void stage_name_swap(uint32_t *regs, uint32_t rec, const char *site)
{
    static uint32_t s_n;
    const struct port_stage *s;
    if (!rec || !(s = quest_stage(FIELD(uint32_t, rec, 8))) || !s->board_name || FIELD(int8_t, rec, 0x10) != s->from)
        return;
    if (++s_n <= 8) logf("port: %s stage name %s quest %u: %u -> %u", s->name, site, FIELD(uint32_t, rec, 8), regs[R0],
                         s->board_name);
    regs[R0] = s->board_name;
}

int stage_name_list_c(uint32_t *regs)
{
    stage_name_swap(regs, regs[R5], "list");
    return 0;
}

int stage_name_quest_c(uint32_t *regs)
{
    uint32_t mgr = *(volatile uint32_t *)MAIN(0x188ad90u);
    stage_name_swap(regs, mgr ? FIELD(uint32_t, mgr, 0xa4) : 0, "quest");
    return 0;
}

/* The quest boards' detail panel (test 2026-10-28: still "Ruined Pinnacle" with the two hooks above, which it never
 * passes) reads the name from another per-stage table, 0x1634c00 (12 B: GUI picture id, frame id, questMessage index;
 * stage 24 = {1000044, 1000030, 116}; word 0x183ff74, C): 0x61340c `add r0, r1, r0, lsl #2` (r0 = the entry, r4 = the
 * quest record, stage +0x10 as above), 0x613414 `ldr r2, [r0, #8]`, then 0x55bc4c(msg, 2, r2) = the text. Hook
 * stage_name_board @0x613410 (before `mov r1, #2`; r0 is reloaded at 0x613418): r0 -> a copy of the entry with the
 * alias's name. The table's other reader 0x613860 and 0x1634804's 0x61244c read words 0 / 1 only (the stage picture). */
int stage_name_board_c(uint32_t *regs)
{
    static uint32_t s_entry[3];
    const uint32_t *e = (const uint32_t *)(uintptr_t)regs[R0];
    if (!e) return 0;
    regs[R0] = e[2];                              /* the name index, for the swap and its log */
    stage_name_swap(regs, regs[R4], "board");
    if (regs[R0] != e[2]) {
        s_entry[0] = e[0]; s_entry[1] = e[1]; s_entry[2] = regs[R0];
        regs[R0] = (uint32_t)(uintptr_t)s_entry;
    } else {
        regs[R0] = (uint32_t)(uintptr_t)e;
    }
    return 0;
}

/* Area map placement (tools/mapui4u2gu.py, monsters/dalamadur/tools/build_speartip_ui.py). cUIOEnlargeMap setup
 * 0x61c318 (this = r4, stage +0x94, area +0x98) loads r0 = table[stage][area] (0x1774dec, 14 pointers per stage) and
 * stores it at this+0x15c (site 0x61c394). Record (0x34 B, .rodata): +0..+0x10 GUI file IDs per language (0x61c288),
 * +0x1c / +0x24 / +0x28 GUI object ids, +0x2c f32 k, +0x30 / +0x32 s16 offset; icons 0x61cacc: map = world x / z *
 * (k * 128 / 10000) + 2 * offset, HD px from the map texture centre (scale stored at 0x61c5f4). Same formula as 4U
 * (0x5a5f14 + 0xb82e38: u = off + (x * k + 10000) / 20000 * 128), so the alias record = GU's copy with the 4U stage's
 * k / offset (4U table 0xeebe0c + 0x18 * stage, package.toml [stage] maprec) over the 2x 4U map picture. C */
#define MAPREC_SIZE 0x34u
static uint32_t s_maprec[PORT_STAGE_AREAS][MAPREC_SIZE / 4];

int stage_maprec_c(uint32_t *regs)
{
    uint32_t stage = FIELD(uint32_t, regs[R4], 0x94), area = FIELD(uint32_t, regs[R4], 0x98), i;
    const uint32_t *src = (const uint32_t *)(uintptr_t)regs[R0];
    const struct port_stage *s = port_running_stage();
    if (!s || stage != s->from || area >= s->map_n || area >= PORT_STAGE_AREAS || !src) return 0;
    for (i = 0; i < MAPREC_SIZE / 4; i++) s_maprec[area][i] = src[i];
    FIELD(float, s_maprec[area], 0x2c) = s->map_k[area];
    FIELD(int16_t, s_maprec[area], 0x30) = s->map_x[area];
    FIELD(int16_t, s_maprec[area], 0x32) = s->map_y[area];
    regs[R0] = (uint32_t)(uintptr_t)s_maprec[area];
    logf("port: %s area map record area %u -> k %d/100 off (%d, %d)", s->name, area,
         (int)(s->map_k[area] * 100.0f + 0.5f), s->map_x[area], s->map_y[area]);
    return 0;
}

/* Whole map placement (tools/stage4u2gu.py "whole-map area offsets", tools/mapui4u2gu.py wholemap()). cUIOEnlargeMap
 * setup 0x61b5ac (this = r4, stage +0x94) loads the whole-map record r0 = table[stage] (0x1774cf0; 0x1774d60 when
 * 0x55df28 < 3; r0 = 0 for stage > 27) and stores it at this+0xe0 (site 0x61b608). Record (0x44 B, .rodata): +0..+0x10
 * GUI file IDs per language, +0x34 / +0x38 f32 k, +0x3c / +0x40 f32 offset; icons 0x61bde8: map = (world + area offset
 * of the stage's map_com stage\mNNd\mNNd) * 256 * k / dims[stage].w + 2 * offset, HD px from the texture centre
 * (dims: 0x5058d0, stage 18 = 40000, 26 = 60000; scale stored at 0x61b964). 4U: u = (world + offset + W / 2) / W * 128
 * (0xb832ac, W from the stage class: m08 30000, m19 40000) -> k = dims / W (package.toml [stage] wholemap_k) over the
 * 2x 4U picture: map = 2 * (u - 64). C */
#define WHOLEREC_SIZE 0x44u
static uint32_t s_wholerec[WHOLEREC_SIZE / 4];

int stage_wholerec_c(uint32_t *regs)
{
    const uint32_t *src = (const uint32_t *)(uintptr_t)regs[R0];
    uint32_t i;
    const struct port_stage *s = port_running_stage();
    if (!s || FIELD(uint32_t, regs[R4], 0x94) != s->from || !s->whole_k || !src)
        return 0;
    for (i = 0; i < WHOLEREC_SIZE / 4; i++) s_wholerec[i] = src[i];
    FIELD(float, s_wholerec, 0x34) = s->whole_k;
    FIELD(float, s_wholerec, 0x38) = s->whole_k;
    FIELD(float, s_wholerec, 0x3c) = 0.0f;
    FIELD(float, s_wholerec, 0x40) = 0.0f;
    regs[R0] = (uint32_t)(uintptr_t)s_wholerec;
    logf("port: %s whole map record -> k %d/1000", s->name, (int)(s->whole_k * 1000.0f + 0.5f));
    return 0;
}

/* 4U's camera light on the ported maps (tools/stage4u2gu.py camera_light: a uInfiniteLight with 4U's CameraLight values
 * and its mGroup 0xF001, unique among GU's lights). uInfiniteLight_vt10 0x923650 (r0 the light) builds the light's
 * shader constants every frame from its mDir +0x3c0 (the direction towards the light: EM01's sun points up, EM02's
 * ground fill down; S) and mGroup +0x34 (uLight / uInfiniteLight property tables 0x9228b0 / 0x9234c4, C). The quest
 * camera (the word at 0x184d750, Gogmazios' stage_gimmick.c CAMERA_MGR; uQuestCamera registers uCamera's properties
 * 0x898744: mCameraPos +0x40, mTargetPos +0x60, C) gives the view: the light shines from the eye to the target, as 4U's
 * uCameraLight. */
#define LIGHT_GROUP  0x34u
#define LIGHT_DIR    0x3c0u
#define CAM_GROUP    0xf001u
#define CAMERA_MGR   0x184d750u
#define CAM_POS      0x40u
#define CAM_TARGET   0x60u

int stage_camlight_c(uint32_t *regs)
{
    static uint8_t s_logged;
    uint8_t *l = (uint8_t *)(uintptr_t)regs[R0], *cam = *(uint8_t **)MAIN(CAMERA_MGR);
    float d[3], n2 = 0.0f;
    if (FIELD(uint32_t, l, LIGHT_GROUP) != CAM_GROUP || !cam) return 0;
    for (int i = 0; i < 3; i++) {
        d[i] = FIELD(float, cam, CAM_POS + 4 * i) - FIELD(float, cam, CAM_TARGET + 4 * i);
        n2 += d[i] * d[i];
    }
    if (n2 < 1.0f) return 0;
    float k = 1.0f / vsqrtf(n2);
    for (int i = 0; i < 3; i++) FIELD(float, l, LIGHT_DIR + 4 * i) = d[i] * k;
    FIELD(float, l, LIGHT_DIR + 12) = 0.0f;
    if (!s_logged) {
        s_logged = 1;
        logf("port: camera light %x aimed from the eye (%d, %d, %d) to the target (%d, %d, %d)", (uint32_t)(uintptr_t)l,
             (int)FIELD(float, cam, CAM_POS), (int)FIELD(float, cam, CAM_POS + 4), (int)FIELD(float, cam, CAM_POS + 8),
             (int)FIELD(float, cam, CAM_TARGET), (int)FIELD(float, cam, CAM_TARGET + 4),
             (int)FIELD(float, cam, CAM_TARGET + 8));
    }
    return 0;
}
