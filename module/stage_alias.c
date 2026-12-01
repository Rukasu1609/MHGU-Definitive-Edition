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
 * stage_direct @0xb317c (entry): the answer from the alias's exits.
 * mCeilingArea only changes the area move's type (C): r1 = the type just read from the area_act_tbl row (0x8f380),
 * r3 = the area (byte enemy+0x1054 through r7), r4 = the enemy; a masked area turns 0 into 1 and 6 into 5 (0x8f3c4..
 * 0x8f3f0, unless enemy+0x140a bit 4: then neither), and bit 6 of enemy+0xba44 (r8) is set for the move code
 * 0x9549c (0x9571c: the only reader of that bit found, S: a scan of the word's loads). 0 / 6 fly, 1 / 5 walk: S (the
 * notes' "flew out of area 3" test, 2026-11-03). The class's vt slot 227 may replace the type afterwards (0x8f3f4..
 * 0x8f40c; Khezu's d12bf0 only on GU stages 7 / 14). It never reaches climbing in battle. The log lists each area
 * move's type on the alias, as read before both, and the floor he stands on (the floor id op 0x51 reads: a move that
 * starts on the Sunken Hollow's area-2 floor-2 / area-3 floor-3 ledge is walked from there, monsters/red_khezu/notes/
 * plan.md "Ceiling"; maps/sunken_hollow/notes/sunken-hollow.md 25 / 27). A flyer's move turned into a walk here
 * also gets no time-out: 0x9549c counts this+0xba28 (the 210-frame limit 0x8d7f4 gives a move that does not reach
 * its exit) for types 0 / 1 / 5 / 6 / 8 only while bit 6 of enemy+0xba44 is clear (0x9571c), and only when 0x817a4
 * holds (C; its HP ratio at or below a threshold: the weakened monster, S). */
#define EN_MOVE_HOLD 0x140a        /* u8: bit 4 set -> the mask changes nothing (0x8f3b0..0x8f3bc, C) */
#define EN_FLOOR     0x1065        /* u8 floor id: byte 5 of the ground record this+0x1060, EMC op 0x51's (0x833a4, S
                                      for the record: monsters/red_khezu/module/em003_01.c) */
int stage_ceiling_c(uint32_t *regs)
{
    static uint16_t s_rec[4];
    static uint32_t s_quest, s_run, s_n;
    const struct port_stage *s = port_running_alias();
    uint32_t area = regs[R3], type = regs[R1], in, held;
    if (!s || !s->ceiling) return 0;
    s_rec[3] = s->ceiling;
    regs[R2] = (uint32_t)(uintptr_t)s_rec;
    if (port_quest_id() != s_quest || port_quest_run() != s_run) {
        s_quest = port_quest_id();
        s_run = port_quest_run();
        s_n = 0;
    }
    if (!regs[R4] || ++s_n > 40) return 0;
    in = area < 16 && (s->ceiling >> area & 1);
    held = in && (FIELD(uint8_t, regs[R4], EN_MOVE_HOLD) & 16);
    logf("port: %s area move of em %x from area %u floor %u: type %u%s", s->name, FIELD(uint16_t, regs[R4], EN_ID),
         area, FIELD(uint8_t, regs[R4], EN_FLOOR), type,
         !in ? "" : held ? ", a ceiling area, held (enemy+0x140a bit 4)"
                  : type == 0 || type == 6 ? ", a ceiling area: walks" : ", a ceiling area");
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
 * Khezu has neither on a field map (C). A map with battle_sound_khezu takes the default case (MID_EXIT 0x4e4eb4) while
 * a quest on it runs: Khezu then gets the stage theme (4U's selector 0x30e16c sends em 36 / 37 to its default case,
 * stage sequence 11, C). 4U's own sound control has GU's rule, though (2026-11-30): its scan 0x308744 (GU 0x4e4224)
 * sends em 36 and em 37 (Khezu, Red Khezu) to 0x30914c, which clears the monster's battle state ([sp+0x28], from
 * W+0x34c, = 0 at 0x309140; from 0x3092e4 on, state 0 requests nothing, states 1 / 2 the jingle 0x310380 and the
 * selector call 0x309420, S) unless [sp+0x44], set at 0x3087bc..0x3087cc for 4U stages 11 / 12 ([[0xfb6b7c]+0xc8c] &
 * 0xff, the stage number), C. So in 4U neither has a jingle or battle theme on the Sunken Hollow (stage 2). Red Khezu
 * (em ID 0x103, the only port of the Khezu class) keeps GU's rule here: while one of his own quests runs (10549 /
 * 11256 on this alias), the only em-type-3 unit in it is he (their boss and intruder records, C:
 * monsters/red_khezu/notes/quests.md), so the case is left to GU. GU's Khezu on the map keeps battle_sound_khezu (the
 * map's setting: maps/sunken_hollow/notes/sunken-hollow.md 28). */
int stage_khezu_sound_c(uint32_t *regs)
{
    static uint32_t s_n, s_red;
    const struct port_stage *s = port_running_alias();
    (void)regs;
    if (!s || !s->khezu_battle) return 0;
    int m = port_running_quest(0);
    if (m >= 0 && port_monsters[m].em_id == RED_KHEZU_EM_ID) {   /* alloc.h; 4U 0x30914c: none off stages 11 / 12 */
        if (++s_red <= 4)
            logf("port: %s Khezu battle state left to GU (%s's quest, as 4U)", s->name, port_monsters[m].name);
        return 0;
    }
    if (++s_n <= 4) logf("port: %s Khezu battle state kept (sound control)", s->name);
    return 1;
}

/* 4U's bit-26 wall rule on a map with 4U collision ([stage] wall_bit26_4u; maps/sunken_hollow/notes/sunken-hollow.md
 * section 30, monsters/purple_gypceros/notes/plan.md "The wall in area 3"). C unless marked.
 * The monsters' wall contact search a6d28(this, dir, bits, window, -1, mode) (= 4U 0x943a18) walks the wall contacts
 * of the frame (enemy record [this+0x1428] +0x7b4 + 32 k: u32 attribute word = the group's w2, count byte +0x8f0) and
 * keeps those whose word shares a bit with `bits`. The ledge climbs (Gypceros' d58838 = 4U 0x7013f0, bit 10 then bit
 * 27), Khezu's wall walks (bits 27 / 10 / 16) and the other classes' ledge moves ask it with bit 27 or 10. For such a
 * search 4U drops a contact whose word has bit 26 when the monster's emd flags W+0x1b4 have bit 0 (every large monster:
 * Gypceros 0x00440241; 0x943c40..0x943c54). GU kept the test but also asks vt slot 184 (+0x2e0) and drops the contact
 * only when it returns 1 (a6fa4..a6fe0): uEnemy's 0x6c07c returns 0, only Khezu's class (d23808) and one other
 * (e3779c) return 1, so every other monster treats 4U's bit-26 walls as ledges / climbing walls. On a 4U map that
 * rule is 4U's: the hook at a6fbc (`ldr r1, [r0]; ldr r1, [r1, #0x2e0]`, r0 = this, reached only for a contact that
 * matched bits 27 / 10 with flags bit 0) jumps to a6fd0, slot 184's "1" path (the bit-26 test of that contact), for
 * every monster while such a map's quest runs. Khezu's two classes take that path anyway (no change for them). Log:
 * the searches that met a bit-26 contact (the contact index is in r8, which the trampoline does not save, so all of
 * the frame's matching contacts are counted). */
#define EN_REC        0x1428      /* the enemy record pointer */
#define REC_CONTACT   0x7b4       /* 32-B wall contacts, u32 attribute word first */
#define REC_NCONTACT  0x8f0       /* u8 contact count (the array holds 9) */
#define WALL_BIT26    0x04000000u
int stage_bit26_c(uint32_t *regs)
{
    static uint32_t s_quest, s_run, s_n;
    const struct port_stage *s = port_running_alias();
    uint32_t en = regs[R0], want = regs[SP0 + 4];   /* [sp] = this, [sp+0x10] = bits (a6d6c / a6d94) */
    if (!s || !s->wall_bit26_4u || !en) return 0;
    if (port_quest_id() != s_quest || port_quest_run() != s_run) {
        s_quest = port_quest_id();
        s_run = port_quest_run();
        s_n = 0;
    }
    if (s_n < 24) {
        const uint8_t *rec = (const uint8_t *)(uintptr_t)FIELD(uint32_t, en, EN_REC);
        uint32_t n = rec ? rec[REC_NCONTACT] : 0, k, hit = 0;
        for (k = 0; k < n && k < 9; k++) {
            uint32_t a = *(const uint32_t *)(rec + REC_CONTACT + 32 * k);
            if ((a & want) && (a & WALL_BIT26)) hit++;
        }
        if (hit) {
            s_n++;
            logf("port: %s wall search of em %x (bits %x): %u bit-26 wall contact(s), no ledge / climbing wall for it "
                 "(4U's rule)", s->name, FIELD(uint16_t, en, EN_ID), want, hit);
        }
    }
    return 1;
}

/* A map's climb rule ([stage] climb_species, no_climb_walls; the user's rule for the Sunken Hollow, 2026-12-01: only
 * Khezu and Red Khezu walk on its walls and ceilings, in every area; maps/sunken_hollow/notes/sunken-hollow.md 31).
 * While a quest on the alias runs, a monster whose GU em type (any variant; a small monster never) is not listed
 * finds no climbable wall and sees no hang / cling ceiling. C unless marked.
 * Walls: every climb found in GU's classes starts from the shared wall contact search a6d28 (a6cd8 / a6d04 = 4U
 * 0x943a18, above): the ledge checks (Gypceros d58838 and its twins in Rathian, the dromes, Congalala, Rajang, Tigrex,
 * Deviljho, Kecha Wacha, Tetsucabra, Nerscylla, Seltas and others: a bit-10 wall in front, then bit 27 / the ground
 * probe's surface above / the height ahead), Khezu's wall walks (bits 27 / 10 / 16), Seltas' wall landings (bit 10,
 * window 3500) and uEnemy's own wall posture keeping (ae904: bit 10 while posture 5); 271 calls in 106 functions ask
 * bits 10, 27 or 16 (a few 1 / 0x80 / 0x20000, and 8 searches with every bit, -1, which skip the bit test: wall
 * bumps such as Gypceros' 3/11 recoil, d5e9bc, no climb). Hook stage_noclimb_wall @0xa6fa4 (`ldr r1, [sp, #4]; cmp
 * r1, #0`, right after `tst r1, r2` matched: r1 = the contact's attribute word, r2 = the search's bits, [sp] = this,
 * r9 = 1): a contact whose word shares a no_climb_walls bit with the search goes to a6ff4, the no-match path (r9 = 1:
 * not taken). The class then takes its own "no wall" branch, as on a flat stretch: Gypceros' d58838 tests bit 16
 * next (a drop edge, the way down) and otherwise returns 0, the hop goes on (C for his; S that every class's ledge
 * check falls back the same way: the same code shape in each). Bit 16 is not in the default list: the stage points
 * (exits) of areas 1 (floors 2 / 3), 8 (floor 4, the exit to area 3) and 9 (floor 2) lie on upper floors with
 * bit-16 drop edges, so a monster coming in there needs that way down (scratch rk/noclimb/floors16.py); listing 16
 * closes it too (Gypceros' 3/40 / 3/44 climb down a wall there, posture 5 for a moment: d5beac d5c314).
 * Ceilings: the ground probe bdf1c -> 0x49ba8 writes the surface above every frame (rec+0x944 hit, +0x950 its hit
 * record, +0x958 its attribute word, +0x980 its y); the classes' hang / cling tests read the word: bit 3 set for
 * Kecha Wacha (slot 133 f4d1f0, f4efe8), Nerscylla (slot 133 f9f928 case 1), Congalala (dda614) and EMC's ceiling op
 * 0x898cc (a byte mask), bit 29 clear for Khezu (d22258) and Shogun Ceanataur (dc82a0); Seltas tests (w & 0x18) ==
 * 0x10, its flight cap under a bit-4 sheet. Hook stage_noclimb_ceil @0xbdfa4 (`ldr r1, [r5]; str r0, [r1, #0x5b0]`
 * right after the 0x49ba8 call; r4 = this): for such a monster (not in posture 5 / 6) the word loses bit 3 (and bit 4
 * with it, so Seltas' test reads as before) and gets bit 29, so no hang / cling test passes; the hit and its y stay
 * (Gypceros' ledge check, the flight caps and the jump limits read those). Not closed (S / G): a class move that
 * reaches a ceiling without such a test (Nerscylla's condition 14 asks only for a surface within reach; an EMC
 * script that starts a ceiling jump without its condition): hook stage_noclimb_posture @0xbc8b0 (setPosture entry,
 * r0 = this, r1 = the posture; 5 = wall, 6 = ceiling, C for Khezu's class: some classes use 6 for other states) logs
 * every wall / ceiling posture such a monster still gets, so a test shows any way left. */
#define REC_CEIL_HIT  0x944       /* u8 1 = the probe found a surface above */
#define REC_CEIL_ATTR 0x958       /* u32 its attribute word */
#define REC_CEIL_Y    0x980       /* float its y */
#define CEIL_HANG     0x08u       /* bit 3: a hang ceiling (Kecha Wacha, Nerscylla, Congalala) */
#define CEIL_SHEET    0x10u       /* bit 4: Seltas' flight-cap sheet ((w & 0x18) == 0x10) */
#define CEIL_NOCLING  0x20000000u /* bit 29: no cling (Khezu, Shogun Ceanataur) */
#define EN_AREA       0x1054      /* u8 current area */
#define CLIMB_LOGS    16          /* monsters logged per quest run */
#define CLIMB_LINES   3           /* lines per monster and kind (wall, ceiling, posture) */

static const struct port_stage *climb_alias(void)   /* port_running_alias with a climb rule; the stage cached */
{
    static uint32_t s_q, s_run;
    static const struct port_stage *s_s;
    uint32_t q = port_quest_id(), r = port_quest_run(), w;
    if (q != s_q || r != s_run) {
        s_q = q;
        s_run = r;
        s_s = port_running_stage();
    }
    if (!s_s || !s_s->climb_rule || !(w = *(uint32_t *)MAIN(0x188ca48))) return 0;
    return *(uint8_t *)(uintptr_t)(w + 0x48) == s_s->from ? s_s : 0;
}

static int climb_allowed(const struct port_stage *s, const void *en)
{
    uint32_t id = FIELD(uint16_t, en, EN_ID), t = id & 0xff;
    return !(id & 0xf000) && t < 128 && (s->climb_species[t >> 5] >> (t & 31) & 1);
}

static int climb_log(uint32_t id, uint32_t kind)   /* 1 = log this line (CLIMB_LINES per monster, kind and run) */
{
    static struct { uint16_t id; uint8_t n[3]; } s_seen[CLIMB_LOGS];
    static uint32_t s_q, s_run;
    uint32_t i, k;
    if (port_quest_id() != s_q || port_quest_run() != s_run) {
        s_q = port_quest_id();
        s_run = port_quest_run();
        for (i = 0; i < CLIMB_LOGS; i++) {
            s_seen[i].id = 0;
            for (k = 0; k < 3; k++) s_seen[i].n[k] = 0;
        }
    }
    for (i = 0; i < CLIMB_LOGS && s_seen[i].id && s_seen[i].id != id; i++)
        ;
    if (i == CLIMB_LOGS || kind > 2 || s_seen[i].n[kind] >= CLIMB_LINES) return 0;
    s_seen[i].id = (uint16_t)id;
    s_seen[i].n[kind]++;
    return 1;
}

int stage_noclimb_wall_c(uint32_t *regs)
{
    const struct port_stage *s = climb_alias();
    uint32_t en = regs[SP0], hit;
    /* the contact's own word decides (a tall bit-27 wall is refused to a bit-10 ledge search too), drop-edge searches
     * (bit 16 only, the way down) stay open */
    if (!s || !en || !(regs[R2] & ~0x10000u) || !(hit = regs[R1] & s->no_climb_walls) ||
        climb_allowed(s, (void *)(uintptr_t)en))
        return 0;
    if (climb_log(FIELD(uint16_t, en, EN_ID), 0))
        logf("port: %s no climb for em %x (the map's climb_species): its wall search (bits %x) leaves out a wall with "
             "attribute %x (bits %x: a ledge / climbing wall), area %u", s->name, FIELD(uint16_t, en, EN_ID), regs[R2],
             regs[R1], hit, FIELD(uint8_t, en, EN_AREA));
    return 1;
}

int stage_noclimb_ceil_c(uint32_t *regs)
{
    const struct port_stage *s;
    uint8_t *self = (uint8_t *)(uintptr_t)regs[R4], *rec;
    uint32_t w, nw, post;
    if (!self || !(s = climb_alias()) || climb_allowed(s, self) || !(rec = FIELD(uint8_t *, self, EN_RECORD)))
        return 0;
    post = FIELD(uint8_t, rec, REC_STATE);
    if (FIELD(uint8_t, rec, REC_CEIL_HIT) != 1 || post == 5 || post == 6) return 0;
    w = FIELD(uint32_t, rec, REC_CEIL_ATTR);
    nw = (w & CEIL_HANG ? w & ~(CEIL_HANG | CEIL_SHEET) : w) | CEIL_NOCLING;
    if (nw == w) return 0;
    FIELD(uint32_t, rec, REC_CEIL_ATTR) = nw;
    if (climb_log(FIELD(uint16_t, self, EN_ID), 1))
        logf("port: %s no climb for em %x (the map's climb_species): the surface above (attribute %x -> %x, %d above "
             "it) is no hang / cling ceiling for it, area %u", s->name, FIELD(uint16_t, self, EN_ID), w, nw,
             (int)(FIELD(float, rec, REC_CEIL_Y) - FIELD(float, rec, REC_POS_X + 4)), FIELD(uint8_t, self, EN_AREA));
    return 0;
}

int stage_noclimb_posture_c(uint32_t *regs)
{
    const struct port_stage *s;
    uint8_t *self = (uint8_t *)(uintptr_t)regs[R0], *rec;
    uint32_t p = regs[R1], from;
    if ((p != 5 && p != 6) || !self || !(s = climb_alias()) || climb_allowed(s, self)) return 0;
    rec = FIELD(uint8_t *, self, EN_RECORD);
    from = rec ? FIELD(uint8_t, rec, REC_STATE) : 255;
    if (from != p && climb_log(FIELD(uint16_t, self, EN_ID), 2))
        logf("port: %s no climb for em %x (the map's climb_species): posture %u -> %u (%s) by action %u/%u in area %u, "
             "a way onto a wall / ceiling the rule leaves open (the drop edges, or a class move without a test)",
             s->name, FIELD(uint16_t, self, EN_ID), from, p, p == 5 ? "wall" : "ceiling",
             FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM), FIELD(uint8_t, self, EN_AREA));
    return 0;
}

/* No fly-out under rock ([stage] walk_areas, the user's rule for the Sunken Hollow, 2026-12-01: a monster flies out of
 * an area only where no rock ceiling is over it; maps/sunken_hollow/notes/sunken-hollow.md 33). C unless marked.
 * GU's mCeilingArea (stage_ceiling above) only turns types 0 / 6 into 1 / 5, and those still take off. The move code
 * 0x8d418 (a jump table on the type enemy+0xba4e) runs for type 1 the route follower 0x97130 to the exit's edge point
 * (point_pos exit, variant 0) and there 0x95abc: the area_act_tbl kind-7 script ("fly up": Gypceros' take-off) toward
 * the next area at the area's height limit (0x49794, 10000 in every area of the alias), then kind 9 ("fly move",
 * 0x96374); type 5 (0x9089c) the same after its walk with kind 15 ("jump up"); types 0 / 6 take off where the monster
 * stands (0xb3640 gives them their own position as the exit). The arrival of such a move flies in and lands (kinds
 * 9 / 8 on the next area's landing point, 0x96374). Type 2 (0x8f460, GU's walkers, Deviljho's 2 2 3 3) walks to the
 * edge (kind 1), turns to the far point (0xb3640 pass 2) and the transfer 0xb5d6c puts it at the next area's entry,
 * where it walks in (kind 1): no take-off, no landing, only kind-1 scripts, which every area_act_tbl entry has (the
 * route follower's). So a move out of OR into a listed area whose type would fly takes type 2: 0, 1, 5, 6, 8 (0x915ec,
 * kinds 20 / 24: hover, in-area flight), 138 (0x9473c, kind 15 to the height limit), 139 (0x94b0c, kinds 7 / 9: Kecha
 * Wacha's slot 227 gives it on GU stage 13, the host's number, for areas 2 <-> 5, no exit here). Types 2 / 3 / 4 /
 * 7 / 9 (walk, dive, burrow) and the other per-exit types stay. Hook stage_walk @0x8f40c (`strh r0, [r10]`, r10 =
 * enemy+0xba4e, r4 = the enemy, r0 = the type after vt slot 227: the last writer; the exit point 0xb3640 at 0x8f42c
 * reads it).
 * Not stuck: type 2 has no time-out (0x9549c counts types 0 / 1 / 5 / 6 / 8 only, and only for a weakened monster), so
 * a walk that cannot reach its exit would go on for ever. stage_walk_watch @0x9549c (its entry; per frame for every
 * enemy from 0xc90ac, S; r0 = the enemy) follows each converted move in its walk phase (enemy+0x73f0 running, type
 * still 2, phase enemy+0xba50 0) and its distance to the exit edge (enemy+0xb9e0 / +0xb9e8, 0xb3640's point: the
 * route follower 0x97130 only reads it, 0x97468 / 0xb514c, and keeps its way points in +0xb9f0): WALK_STALL frames
 * (enemy+28 per frame, as GU's own counter 0x95790) without coming WALK_GAIN closer, and the type goes back to a flying
 * one (1 -> 0, 5 -> 6: the take-off where it stands, as GU's own time-out does for type 1 at 0x8d810; else its own
 * type), logged: GU's fly-out, as before this rule. G: whether a fight during a move keeps the move running (then a
 * long fight there can end in that fallback). */
#define EN_NEXT_AREA  0x73f8      /* u8 the move's next area (0x8f174 / 0x8f254) */
#define EN_MOVE_RUN   0x73f0      /* u8 1 = an area move runs (0x8f128; cleared by the finish 0x95ca0) */
#define EN_MOVE_TYPE  0xba4e      /* u16 the move type */
#define EN_MOVE_PHASE 0xba50      /* u8 the move's phase (0 = to the exit's edge) */
#define EN_MOVE_EXIT  0xb9e0      /* float x, y, z: the exit's edge point (0xb3640's, setup 0x8f42c) */
#define MOVE_WALK     2u
#define WALK_TRACK    8           /* moves followed at once (the large monsters of a quest) */
#define WALK_STALL    900.0f      /* frames without progress before the fallback (S: about 30 s at 30 frames / s) */
#define WALK_GAIN     150.0f      /* progress = this much closer to the exit's edge than the best so far */
#define WALK_LOGS     24          /* lines per quest run */

static struct walk_move {
    uint32_t en;
    uint16_t type, id;            /* the type it had, its em ID */
    uint8_t from, to;
    float best, stall;            /* the least distance to the exit's edge so far (-1 = not read yet), frames since */
    uint32_t seen;                /* s_walk_calls when the watch last saw it */
} s_walk[WALK_TRACK];
static uint32_t s_walk_n, s_walk_quest, s_walk_run, s_walk_log, s_walk_calls;
#define WALK_GONE     20000u      /* watch calls without its monster: gone (killed mid-move), its slot free again */

static int walk_flies(uint32_t t)
{
    return t <= 1 || t == 5 || t == 6 || t == 8 || t == 138 || t == 139;
}

static void walk_run(void)      /* a new quest run forgets the moves and starts the log cap anew */
{
    if (port_quest_id() != s_walk_quest || port_quest_run() != s_walk_run) {
        s_walk_quest = port_quest_id();
        s_walk_run = port_quest_run();
        s_walk_log = 0;
        for (uint32_t i = 0; i < WALK_TRACK; i++) s_walk[i].en = 0;
        s_walk_n = 0;
    }
}

static int walk_log(void)       /* 1 = log this line (WALK_LOGS per quest run) */
{
    walk_run();
    return ++s_walk_log <= WALK_LOGS;
}

static void walk_drop(uint32_t i)
{
    if (s_walk[i].en) {
        s_walk[i].en = 0;
        if (s_walk_n) s_walk_n--;
    }
}

int stage_walk_c(uint32_t *regs)
{
    const struct port_stage *s = port_running_alias();
    uint32_t en = regs[R4], t = regs[R0], from, to, i, k = WALK_TRACK;
    if (!s || !s->walk || !en) return 0;
    walk_run();
    for (i = 0; i < WALK_TRACK; i++) {
        if (s_walk[i].en == en || (s_walk[i].en && s_walk_calls - s_walk[i].seen > WALK_GONE))
            walk_drop(i);                       /* a new move of a followed monster, or a monster gone */
        if (!s_walk[i].en && k == WALK_TRACK) k = i;
    }
    from = FIELD(uint8_t, en, EN_AREA);
    to = FIELD(uint8_t, en, EN_NEXT_AREA);
    if (!walk_flies(t) || !((from < 16 && (s->walk >> from & 1)) || (to < 16 && (s->walk >> to & 1)))) return 0;
    if (k == WALK_TRACK) {                       /* none free: the move keeps its type */
        if (walk_log())
            logf("port: %s area move of em %x from area %u to %u: type %u kept, %u moves followed already", s->name,
                 FIELD(uint16_t, en, EN_ID), from, to, t, WALK_TRACK);
        return 0;
    }
    s_walk[k].en = en;
    s_walk[k].type = (uint16_t)t;
    s_walk[k].id = FIELD(uint16_t, en, EN_ID);
    s_walk[k].from = (uint8_t)from;
    s_walk[k].to = (uint8_t)to;
    s_walk[k].best = -1.0f;
    s_walk[k].stall = 0.0f;
    s_walk[k].seen = s_walk_calls;
    s_walk_n++;
    regs[R0] = MOVE_WALK;
    if (walk_log())
        logf("port: %s area move of em %x from area %u to %u: type %u would fly, a rock ceiling (walk_areas): walks "
             "(type 2)", s->name, s_walk[k].id, from, to, t);
    return 0;
}

int stage_walk_watch_c(uint32_t *regs)
{
    uint32_t en = regs[R0], i;
    const uint8_t *rec;
    float dx, dz, d;
    if (!s_walk_n || !en) return 0;
    s_walk_calls++;
    for (i = 0; i < WALK_TRACK && s_walk[i].en != en; i++)
        ;
    if (i == WALK_TRACK) return 0;
    s_walk[i].seen = s_walk_calls;
    if (s_walk[i].id != FIELD(uint16_t, en, EN_ID) || !FIELD(uint8_t, en, EN_MOVE_RUN) ||
        FIELD(uint16_t, en, EN_MOVE_TYPE) != MOVE_WALK || FIELD(uint8_t, en, EN_MOVE_PHASE) ||
        FIELD(uint8_t, en, EN_AREA) != s_walk[i].from || !(rec = FIELD(const uint8_t *, en, EN_RECORD))) {
        walk_drop(i);                            /* past the edge, ended, or another monster at that address */
        return 0;
    }
    dx = FIELD(float, rec, REC_POS_X) - FIELD(float, en, EN_MOVE_EXIT);
    dz = FIELD(float, rec, REC_POS_X + 8) - FIELD(float, en, EN_MOVE_EXIT + 8);
    d = dx * dx + dz * dz;
    {
        /* squared distances b (best) and d: sqrt(b) - sqrt(d) >= G <=> b - d - G^2 >= 2 G sqrt(d) */
        float b = s_walk[i].best, e = b - d - WALK_GAIN * WALK_GAIN;
        if (b < 0.0f || (e >= 0.0f && e * e >= 4.0f * WALK_GAIN * WALK_GAIN * d)) {
            s_walk[i].best = d;
            s_walk[i].stall = 0.0f;
            return 0;
        }
    }
    s_walk[i].stall += FIELD(float, en, EN_DT);
    if (s_walk[i].stall < WALK_STALL) return 0;
    {
        const struct port_stage *s = port_running_alias();
        uint32_t t = s_walk[i].type, back = t == 1 ? 0 : t == 5 ? 6 : t;
        FIELD(uint16_t, en, EN_MOVE_TYPE) = (uint16_t)back;
        if (walk_log())
            logf("port: %s area move of em %x from area %u to %u: its exit not reached on foot (%d frames without "
                 "progress, dx %d dz %d to its edge): type %u, flies as in GU", s ? s->name : "alias", s_walk[i].id,
                 s_walk[i].from, s_walk[i].to, (int)s_walk[i].stall, (int)dx, (int)dz, back);
        walk_drop(i);
    }
    return 0;
}

/* Two ports' 4U stage cases on their map's alias (monsters/red_khezu/notes/plan.md and
 * monsters/purple_gypceros/notes/plan.md, "Sunken Hollow AI stage cases"). C unless marked.
 * EMC op 0x2a switches on the stage: GU's interpreter (op table 0x837ac: op 42 -> 0x840bc, its opening token ->
 * 0x857dc) reads it through vt slot 39 (0x6bbdc: byte enemy+0x1053) and has 0x8e144 scan the `2a 01 N` cases with
 * kind 17 (0x49224 -> 0x695d4: stage == N), as 4U does (op 42 -> 0x951198: W+0x14b, kind 17). enemy+0x1053 is the
 * quest's stage [[0x188ca48]+0x48] (the spawn init 0x493f3c through vt slot 40 0x6bbe8; the uEnemy init 0x539b24
 * writes 255), so on an alias it holds the GU host's number (13 on the Sunken Hollow, the byte port_running_alias
 * tests). There the cases GU gave the host's number run (4U 3, the Primal Forest -> 13), and GU's number for the
 * alias's own 4U stage never matches: 4U 2 -> 254 in em003_00 / em009_00_cmdtbl (every 4U stage-2 case GU kept in
 * either table, and no other; no GU stage is 254: GU's per-stage tables stop at 27, e.g. 0x61b5ac below).
 * For the ports listed (GU's AI table with their 4U bodies behind op 0x92, each in a table of its own, manifest field
 * 37: Red Khezu's em003_01_cmdtbl is GU's with 4U's g0 s1 and g1 s87 stage-2 cases added as 254 (g0 s1 also with
 * 4U's stage-4 case as GU's 14), monsters/red_khezu/tools/ai_em003_01.py; Purple Gypceros' em009_01_cmdtbl is GU's
 * with 4U's g0 s1 stage-2 case added as 254 (area 3: no patrol walk) and its stage-3 case as GU's 13, monsters/
 * purple_gypceros/tools/ai_em009_01.py) the value becomes that number while their own
 * package's alias runs and reads the host's number: their 4U stage-2 bodies run there, their Primal Forest bodies
 * only on GU's Primal Forest
 * (Purple Gypceros' 10451: no alias, port.h stage_mask). GU's own monsters and every other port keep the host's
 * number (Desert Seltas' and Shrouded Nerscylla's own tables map 4U 2 -> 0xff; GU's monsters on the map:
 * maps/sunken_hollow/notes/sunken-hollow.md "Left for later"). Hook stage_ai_case @0x857f8 (`mov r2, #42; mov r3,
 * #17` before `b 0x8559c` -> 0x8e144): r0 = the enemy (`mov r0, r8` at 0x857f0), the first stack word = the stage
 * just stored (`str r0, [sp]` at 0x857ec), the scan's fifth argument. Only op 0x2a's opening token reaches 0x857dc
 * (the `beq` at 0x840cc), and no other caller of 0x8e144 scans kind 17.
 * GU kept 4U's stage-2 cases as 254 in the classes' own code too, where the stage comes from vt slot 39 itself
 * (`ldr r1, [r0, #0x9c]; blx r1`, then `cmp r0, #254`): Khezu's AI condition 3 (slot 133 d221ec, the twin of 4U
 * 0x7fcda0) and Gypceros' condition 0 (slot 133 d569b8 + its point pick d619b8, the twins of 4U 0x701aa8 / 0x6ffa74).
 * A port's module hooks such a read and takes GU's 254 branch when port_ai_stage gives it 254 (build.py refuses to
 * displace the `blx`: a MID_EXIT before it; monsters/red_khezu/module/em003_01.c), or answers in its place when GU's
 * 254 branch is not 4U's (Purple Gypceros' condition 0: GU's 0-based point numbers against 4U's case numbers; his
 * em009_01.c answers 4U's pick and query, with the map's 4U stage-2 points, maps/sunken_hollow package.toml
 * [patrol]). Their other stage reads hold no 4U stage-2 case (sweep 2026-11-30, monsters/red_khezu/notes/plan.md
 * "Stage reads of the class"): 4U's two classes read W+0x14b only in 0x6ffa74 / 0x701aa8 / 0x703080 (uEm009) and
 * 0x7fcda0 / 0x7fd964 (uEm036; the other hits 0x7ee1a8 / 0x7ee1d0 / 0x6f6b00 / 0x6f6cd8 / 0x7fedbc are
 * uEm034's, uEm007's and uEm038's by the DTI vtables), GU's add their own stage 1 / 7 / 14 cases (d12b1c, d12b8c,
 * d12bf0, d1360c, d565a0; Red Khezu's d1360c entry: his module); the area-behaviour reads (4U 0x7fd964 / 0x703080)
 * are the map's (package.toml [behaviour]), and uEm038's 0x7fedbc hands (stage, area) to 0xc0b4c8, a table of 6
 * callers (stage 2 areas 4 / 5 / 6 -> 1): the MEF ground condition bits of enemy+0xca8
 * (maps/sunken_hollow/notes/sunken-hollow.md 23, CORRECTION), not AI. */
#define STAGE_4U2_GU 254u          /* GU's number for 4U stage 2 (the Sunken Hollow) in both ports' AI tables */
static const struct { int port; uint32_t value; } s_ai_cases[] = {
    { RED_KHEZU_PORT, STAGE_4U2_GU },        /* em003_01_cmdtbl: g0 s1, g0 s16 (his selector), g1 s7, g1 s87; cond. 3 */
    { PURPLE_GYPCEROS_PORT, STAGE_4U2_GU },  /* em009_01_cmdtbl: g0 s1, g0 s8, g1 s63 */
};
#define AI_CASES_N (sizeof s_ai_cases / sizeof s_ai_cases[0])

static int ai_case(const void *self, uint32_t stage, const struct port_stage **ps)  /* s_ai_cases index, -1 = none */
{
    const struct port_stage *s = port_running_alias();
    int m;
    if (!s || !self || stage != s->from || (m = port_by_em(FIELD(uint16_t, self, EN_ID))) < 0) return -1;
    if (!port_monsters[m].stage || &port_stages[port_monsters[m].stage - 1] != s) return -1;   /* his own map only */
    for (uint32_t i = 0; i < AI_CASES_N; i++)
        if (s_ai_cases[i].port == m) {
            if (ps) *ps = s;
            return (int)i;
        }
    return -1;
}

uint32_t port_ai_stage(const void *self, uint32_t stage)
{
    int i = ai_case(self, stage, 0);
    return i < 0 ? stage : s_ai_cases[i].value;
}

int stage_ai_case_c(uint32_t *regs)
{
    static uint32_t s_quest, s_run, s_n;
    const struct port_stage *s = 0;
    void *self = (void *)(uintptr_t)regs[R0];
    int i = ai_case(self, regs[SP0], &s);
    if (i < 0) return 0;
    if (port_quest_id() != s_quest || port_quest_run() != s_run) {
        s_quest = port_quest_id();
        s_run = port_quest_run();
        s_n = 0;
    }
    if (++s_n <= 4) logf("port: %s AI stage cases of %s %x: stage %u -> %u (quest %u)", s->name,
                         port_monsters[s_ai_cases[i].port].name, (uint32_t)(uintptr_t)self, regs[SP0],
                         s_ai_cases[i].value, s_quest);
    regs[SP0] = s_ai_cases[i].value;
    return 0;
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
