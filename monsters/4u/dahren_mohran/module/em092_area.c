/* em092_area.c: Dah'ren Mohran's area move 1 -> 2 (the second fight section) and 4U's move of the hunters with him.
 * 2026-12-10 night (user test 4: from 00:18:44 he stood in 0/7 for the rest of the quest). Marks: C = read in code /
 * data, S = strong, G = guess.
 *
 * 4U (dump/4u/mh4u.asm, C unless marked; the AI table side is in tools/build_em092_arc.py area_moves):
 *   The fight timeline g0 s1 ends in state 0x7b; its else body is `03 01 02` + `06 ff 00`.
 *   - op 3 kind 1 (0x9361e4 -> 0x936264): W+0x202 (destination) = 2, W+0x201 (next area) = 0x947658(this, area, 2) = 2
 *     (one hop: areas 1 and 2 only). Its tail 0x9363d8 touches W+0x1f2 only.
 *   - op 6 `06 ff 00` (0x9411a8): W+0xb4d = 0, W+0xb58 = 0, W+0xb4c = 255, W+0xb4e = 0; 0x916bcc(this, 8, 255, 255)
 *     finds the area's route whose head is the next area (em046 stage 6: ONE route, area 1, head 2, one step = own
 *     point 0 of area 1, radius 500, step script 0, entry = own point 0 of area 2, yaw 16384; leave4u.emd_routes);
 *     then the interpreter jumps into g2 s0 (0x93d584(this, 2, 0)), 0x92d0d4 sets target slot 0 to the step, and a
 *     head below 250 sets W+0x1ee = W+0x1ef = 1 (0x9412d4). With no route it changes the area at once (0x941300 ->
 *     0x918a30(this, 2)) when W+0x201 != 255.
 *   - g2 s0: `14 04` (6.6 or 6.20), then cond 5 (QDialog 11 shown) 0 -> 6.11, 6.17, 6.24 / 1 -> 6.26, then `5d`, then
 *     6.17. op 0x5d (jump table 0x94fa14 entry 19 -> 0x95283c): W+0xb4f = 1.
 *   - per frame (0x94d2b8 -> 0x927748 -> 0x92792c): W+0x1ee == 1, area != W+0x201, target kind W+0x278 == 8 (the
 *     route), W+0x1d9 == 1 (this machine controls the monster = GU this+0x7420, em092_ship.c), W+0xb4e bit 0 clear and
 *     W+0xb4f == 1, W+0x27c == 0, W+0xb58 set, and sqrt(dx^2 + 0 + dz^2) from W+0x198 to the target W+0x218 <= the
 *     step radius (+4) -> 0x930264: head not 250 / 252 / 254, stage not 13 -> 0x936894(this, w8 = next << 8 | entry,
 *     &W+0x198) = the next area's own point into his position, W+0x1ac = w10 (yaw), 0x918a30(this, 0): previous area
 *     W+0x200, area W+0x14c = W+0x201, W+0xb4d / b4e / b4f = 0, target slots reset, W+0x1ee = 0, W+0x202 = 255 on
 *     arrival, tail call of vtable slot 55 (0x8338d4); then 0x918454: the interpreter leaves g2 s0 for the saved
 *     script (W+0xb50 / b51 / b54).
 *   - slot 55 (em092_slots.c em092_slot261): 0x6c6d24(sGame) on stage 6: unless a hunter area change is pending
 *     (sGame+0xcc0 bit 0) or area_change_wait_flag (sGame+0x2f7c) is set, 0xaf7ef8(player mgr, 4) -> the LOCAL hunter
 *     0xb3d390(hunter, 4) (hunter work +0xa = 4, two floats, action 196 through 0x2ff080) and 0x2b16ac(sGame, 2, 0)
 *     (next area +0xc94 = 2, variant +0xc9c = 0, +0xcc0 |= 1): every machine moves its own hunter to area 2, from
 *     wherever it stands (no area test). Then sStage+0x1c |= 1 (the camp exit to area 2).
 * GU (C unless marked):
 *   - ops: em092_cond ids DAH_COND_OP03 / 06 / 5D below (the table's empty op-0x6f blocks, build_em092_arc.py).
 *   - the target: GU's own `01 00 05 08 p` (own point p through area_patrol = 4U's own points) in the table.
 *   - the area change: GU's transfer = the move handler's 0x8f73c..0x8f784: entry position into rec+0x40, yaw into
 *     rec+0x54, then 0xb5d6c(this, 0), which sets the area from this+0x73f8 (vt+0xa4), runs GU's own bookkeeping
 *     (left-area +0x73f7, the move state +0x73f3..+0x73f9, path state) and calls slot 261 (= 4U slot 55: pairs.tsv S
 *     0x918a30 = 0xb5d6c). Destination copies +0x73f6 / +0x73f9 = 2 as GU's setup writes them (0x8f14c), so 0xb5e74
 *     takes its "arrived" path.
 *   - the hunter move: GU's exit code 0x500244..0x500260 = 4U 0x2b16ac: *0x188ca48 +0x4a = next area, +0x51 =
 *     arrival variant, *0x18977a0 +0x1a4 |= 2 (pending); the scene update 0x69fa38 starts the change on its next pass
 *     (0x279228). GU needs an arrival in area 2 with source = the hunter's area and that variant: the map gives area 2
 *     one from area 1, variant 0, at its reference point (= 4U's fallback 0x2efaa8, maps/4u/great_desert
 *     build_great_desert.py arrival_fallbacks FORCED) and one from the camp (its exit's). Gates (S): GU's own gates of
 *     a hunter's area change (the exit loop 0x50005c: 0x3a5ed0(quest, 5, 1) == 0, quest +0x55 <= 12, the local hunter
 *     0x276278(*0x1885b58) present and 0x2f722c(hunter) bit 1 clear) stand in for 4U's area_change_wait_flag, whose
 *     GU twin is not found; the pending bit = 4U's +0xcc0 bit 0 (C): set -> no move at all, as 4U. 4U asks once; GU's
 *     gates also hold during the hunter's own actions, so while one of them holds the request is asked again every
 *     frame until they let it through (S), then made once. NOT ported: 4U's 0xb3d390(hunter, 4) (hunter work +0xa /
 *     action 196: no GU twin found), GU's own area-change fade stands in.
 *   - multiplayer: GU's sync of a remote monster's area and whether slot 261 runs there is not traced (OPEN); the
 *     route end runs on the controlling machine only, as 4U's (W+0x1d9).
 * Deviations: 4U's target kind 8 test is the route state here (GU's own-point target is kind 5 sub 8, C: 0xc5724).
 * Target slots (2026-12-10 night, was a deviation): after GU's transfer both slots are worked out again in the new
 * area through GU's 0xc4ba8 (= 4U 0x93aab4), as 4U's 0x918a30 does (route_end, below). */
#include "game.h"
#include "util.h"
#include "em092.h"

/* 4U em046 stage 6, the one route (build_em092_arc.py area_moves checks these against 4U's emd): step = own point 0 of
 * area 1 (x, y, z), its radius, entry = own point 0 of area 2 (x, y, z), arrival yaw (u16 binary angle) */
static const float k_route4u[] = {3000.0f, 0.0f, -1000.0f, 500.0f, -11500.0f, 2.0f, 52.0f, 16384.0f};
#define ROUTE_FROM    1
#define ROUTE_TO      2

#define EN_NEXT_AREA  0x73f8   /* u8 the move's next area: 0xb5d6c sets the area from it (vt+0xa4) */
#define EN_DEST_AREA  0x73f6   /* u8 the move's destination (module/area4u.c EN_DEST) */
#define EN_KEEP_AREA  0x73f9   /* u8 the setup's copy of the destination (0xb5e74) */
#define transferArea  FN(void (*)(void *, uint32_t), 0xb5d6c)

/* 4U 0x918a30's target step (0x918be8..0x918c5c, C): for both target slots i = 0, 1 it calls 0x93aab4(this, 0,
 * &W+536+16i (position), &W+632+i (kind), [sp] &W+634+i, &W+636+i, &W+638+i, &W+640+4i, &W+648+2i): with no source
 * position the slot's position is worked out again from its kind in the NEW area (kind 8, the route step: the step's
 * own-point number with area W+0x14c, now 2 -> area 2's own point 0 = where he was just placed, 0x93b61c).
 * GU (C): 0xc4ba8 = 4U 0x93aab4 (r1 != 0 copies the source, else a switch on the kind; its callers 0xc6ce8 / 0xc6e14
 * pass the slot fields the same way: rec+464+16i, rec+560+i, rec+562+i, +564+i, +566+i, +568+4i, +576+2i = 4U's
 * fields - 0x48). GU's transfer 0xb5d6c does not call it (C, its body), so the target stayed the area-1 point. Our
 * target is GU's own point `01 00 05 08 00` (kind 5, sub 8): 0xc4ba8 resolves it by the monster's area +0x1054
 * (0xc5724), so after the transfer it becomes area 2's own point 0, as 4U's kind 8 does (C both; the action then ends
 * at its target as in 4U: S). */
typedef void (*tgtUpdate_t)(void *self, const float *src, float *pos, uint8_t *kind, uint8_t *sub, uint8_t *par,
                            uint8_t *flags, float *f, uint16_t *h);
#define tgtUpdate     FN(tgtUpdate_t, 0xc4ba8)
#define REC_TGT_POS   464u

/* GU's hunter area change (the exit loop 0x50005c and its consumer 0x69fa38, GOT slots read with tools/gu.py pcref) */
#define G_QUEST       0x188ad90u   /* *: sQuest, of 0x3a5ed0 / +0x55 (0x500084 / 0x5000a0) */
#define G_PLAYERS     0x1885b58u   /* *: 0x276278(it) = the local hunter (0x5000b8) */
#define G_AREA        0x188ca48u   /* *: +0x49 the hunter's area, +0x4a next area, +0x51 arrival variant (0x5001f8) */
#define G_STAGE_PTS   0x18977a0u   /* *: +0x1a4 bit 1 = an area change is pending (0x500258 / 0x69fa38) */
#define questBusy     FN(uint32_t (*)(uint32_t, uint32_t, uint32_t), 0x3a5ed0)
#define localHunter   FN(void *(*)(uint32_t), 0x276278)
#define hunterNoExit  FN(uint32_t (*)(void *), 0x2f722c)

static struct {
    void *self;                   /* the Dah'ren these belong to (reset at his spawn) */
    uint8_t dest, next;           /* 4U W+0x202 / W+0x201, 255 = none */
    uint8_t route;                /* 4U W+0x1ee: the route runs */
    uint8_t end_ok;               /* 4U W+0xb4f: op 0x5d ran */
    uint8_t hunters;              /* 4U 0x6c6d24 owed to the local hunter (slot 261 set it) */
    uint32_t logs, waits;
} s_ar;

static int log_ok(void) { return ++s_ar.logs <= 40; }

void dah_area_spawn(void *self)
{
    s_ar.self = self;
    s_ar.dest = s_ar.next = 255;
    s_ar.route = s_ar.end_ok = s_ar.hunters = 0;
    s_ar.logs = s_ar.waits = 0;
}

static int mine(void *self)
{
    if (s_ar.self != self) dah_area_spawn(self);   /* a Dah'ren whose spawn this file did not see: start clean */
    return 1;
}

/* the table's port-only conditions: the job of 4U's op when the interpreter reaches it; the value is never a case */
int dah_area_cond(void *self, uint32_t id)
{
    mine(self);
    uint32_t area = FIELD(uint8_t, self, EN_AREA_B);
    switch (id) {
    case DAH_COND_OP03:          /* `03 01 02`: destination 2, next hop 2 (0x936264) */
        s_ar.dest = ROUTE_TO;
        s_ar.next = ROUTE_TO;
        if (log_ok()) logf("dahport: %x 4U op 03 01 02: destination %u, next %u (area %u)", (uint32_t)self, s_ar.dest,
                           s_ar.next, area);
        break;
    case DAH_COND_OP06:          /* `06 ff 00`: the route whose head is the next area (0x9411a8) */
        if (area == ROUTE_FROM && s_ar.next == ROUTE_TO) {
            if (!s_ar.route && log_ok())
                logf("dahport: %x 4U op 06 ff 00: route area %u -> %u (step own point 0 (%d, %d), r %d), its step "
                     "script g2 s0 runs", (uint32_t)self, area, s_ar.next, (int)k_route4u[0], (int)k_route4u[2],
                     (int)k_route4u[3]);
            s_ar.route = 1;
        } else if (log_ok()) {
            /* 4U: no route -> 0x918a30(this, 2) at once when W+0x201 != 255. Not reachable here: op 6 is only in g0
             * s1, which g0 s0 runs in area 1 alone (C, the table) */
            logf("dahport: %x 4U op 06 ff 00 in area %u, next %u: no route (4U would change the area at once); "
                 "not done", (uint32_t)self, area, s_ar.next);
        }
        break;
    case DAH_COND_OP5D:          /* `5d`: W+0xb4f = 1 (0x95283c) */
        if (!s_ar.end_ok && log_ok())
            logf("dahport: %x 4U op 5d: route end allowed (route %u, area %u)", (uint32_t)self, s_ar.route, area);
        s_ar.end_ok = 1;
        break;
    }
    return 0;
}

/* 4U 0x92792c..0x930264 on the controlling machine; then the transfer GU's own move handler makes (0x8f73c) */
static void route_end(void *self)
{
    if (!s_ar.route || !s_ar.end_ok || s_ar.next == 255) return;
    uint32_t area = FIELD(uint8_t, self, EN_AREA_B);
    if (area == s_ar.next || area != ROUTE_FROM) return;
    if (!FIELD(uint8_t, self, EN_CONTROLLED)) return;            /* W+0x1d9 */
    float *p = POS(self), dx = k_route4u[0] - p[0], dz = k_route4u[2] - p[2];
    if (dx * dx + dz * dz > k_route4u[3] * k_route4u[3]) return;
    uint8_t *rec = REC(self);
    logf("dahport: %x route end: area %u -> %u at (%d, %d, %d), placed at area %u own point 0 (%d, %d, %d) yaw %u "
         "(4U 0x930264 / 0x918a30; GU transfer 0xb5d6c) action %u/%u", (uint32_t)self, area, s_ar.next, (int)p[0],
         (int)p[1], (int)p[2], s_ar.next, (int)k_route4u[4], (int)k_route4u[5], (int)k_route4u[6],
         (uint32_t)k_route4u[7], FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM));
    FIELD(float, rec, REC_POS_X) = k_route4u[4];
    FIELD(float, rec, REC_POS_X + 4) = k_route4u[5];
    FIELD(float, rec, REC_POS_X + 8) = k_route4u[6];
    FIELD(uint32_t, rec, REC_YAW) = (uint32_t)k_route4u[7];
    FIELD(uint8_t, self, EN_NEXT_AREA) = s_ar.next;
    FIELD(uint8_t, self, EN_DEST_AREA) = s_ar.dest;
    FIELD(uint8_t, self, EN_KEEP_AREA) = s_ar.dest;
    s_ar.route = s_ar.end_ok = 0;                                 /* 0x918a30: W+0xb4f = 0, W+0x1ee = 0 */
    transferArea(self, 0);                                        /* slot 261 runs inside (em092_slot261) */
    for (uint32_t i = 0; i < 2; i++) {                            /* 4U 0x918a30's target step (above) */
        float *t = &FIELD(float, rec, REC_TGT_POS + 16 * i);
        int32_t ox = (int32_t)t[0], oz = (int32_t)t[2];
        tgtUpdate(self, 0, t, rec + REC_TGT_KIND + i, rec + REC_TGT_KIND + 2 + i, rec + REC_TGT_KIND + 4 + i,
                  rec + REC_TGT_KIND + 6 + i, &FIELD(float, rec, REC_TGT_KIND + 8 + 4 * i),
                  &FIELD(uint16_t, rec, REC_TGT_KIND + 16 + 2 * i));
        logf("dahport: %x target slot %u (kind %u sub %u) worked out again in area %u: (%d, %d) -> (%d, %d) (4U "
             "0x918a30 -> 0x93aab4; GU 0xc4ba8)", (uint32_t)self, i, rec[REC_TGT_KIND + i], rec[REC_TGT_KIND + 2 + i],
             FIELD(uint8_t, self, EN_AREA_B), ox, oz, (int32_t)t[0], (int32_t)t[2]);
    }
    if (FIELD(uint8_t, self, EN_AREA_B) == s_ar.dest) s_ar.dest = 255;   /* W+0x202 = 255 on arrival */
    logf("dahport: %x now in area %u (left %u)", (uint32_t)self, FIELD(uint8_t, self, EN_AREA_B),
         FIELD(uint8_t, self, 0x73f7));
}

/* slot 261 (4U slot 55 -> 0x6c6d24): the local hunter is owed the move to area 2 */
void dah_area_hunters(void *self)
{
    mine(self);
    s_ar.hunters = 1;
    s_ar.waits = 0;
}

/* 4U 0x6c6d24's hunter part through GU's own request (above); every machine, its own hunter */
static void hunter_move(void *self)
{
    if (!s_ar.hunters) return;
    uint32_t g = *(uint32_t *)MAIN(G_AREA), st = *(uint32_t *)MAIN(G_STAGE_PTS), q = *(uint32_t *)MAIN(G_QUEST);
    if (!g || !st || !q) return;
    uint32_t from = FIELD(uint8_t, g, 0x49);
    if (from == ROUTE_TO) {                                       /* already there (the camp exit, or GU's change) */
        s_ar.hunters = 0;
        if (log_ok()) logf("dahport: %x hunter move: the local hunter is in area %u already", (uint32_t)self, from);
        return;
    }
    if (FIELD(uint32_t, st, 0x1a4) & 2) {                         /* 4U +0xcc0 bit 0: no move at all (C) */
        s_ar.hunters = 0;
        if (log_ok()) logf("dahport: %x hunter move: an area change of the hunter is pending, none made (4U too)",
                           (uint32_t)self);
        return;
    }
    void *pl = localHunter(*(uint32_t *)MAIN(G_PLAYERS));
    const char *why = questBusy(q, 5, 1) ? "quest state (0x3a5ed0)"
                    : FIELD(uint8_t, q, 0x55) > 12 ? "quest byte +0x55 > 12"
                    : !pl ? "no local hunter"
                    : (hunterNoExit(pl) & 2) ? "hunter action (0x2f722c bit 1)" : 0;
    if (why) {
        if ((s_ar.waits++ % 600) == 0 && log_ok())
            logf("dahport: %x hunter move to area %u waits: %s (frame %u)", (uint32_t)self, ROUTE_TO, why, s_ar.waits);
        return;
    }
    FIELD(uint8_t, g, 0x4a) = ROUTE_TO;                           /* 4U +0xc94 = 2 */
    FIELD(uint8_t, g, 0x51) = 0;                                  /* 4U +0xc9c = 0 (variant) */
    FIELD(uint32_t, st, 0x1a4) |= 2;                              /* 4U +0xcc0 |= 1 */
    s_ar.hunters = 0;
    if (log_ok())
        logf("dahport: %x hunter move: local hunter area %u -> %u requested (4U 0x6c6d24 -> 0x2b16ac; GU exit request "
             "+0x4a / +0x51 / +0x1a4 bit 1) after %u frames", (uint32_t)self, from, ROUTE_TO, s_ar.waits);
}

/* The HUD's map in the second section (#98). GU's HUD map (uUIHud slot 17: +0x4c = the view, 0 whole map (its default)
 * / 1 area map; +0x58 / +0x5c the two maps, C 0x61d794) has one whole-map picture per stage, area 1's ship, so after the
 * move it stayed on the wrong map. 4U has one view on stage 6 (0xb8975c refuses the switch, C) and two ship pictures;
 * GU's area map of area 2 has the second one (maps/4u/great_desert build_great_desert_ui.py PICS). So in area 2 the
 * area map is the only view, through GU's own switch 0x61da9c, once that map is set up (its area +0x98, its icons
 * +0x60, 0x61c63c: a switch before that is lost, 0x61d7ac). Display only, this machine's HUD. */
#define G_UI          0x1899458u   /* *: the UI manager (0x6669f8) */
#define uiPage        FN(void *(*)(uint32_t, uint32_t), 0x55d2b4)
#define uiSlot        FN(void *(*)(void *, uint32_t), 0x65cb3c)
#define mapSwitch     FN(uint32_t (*)(void *), 0x61da9c)

static void hud_map(void *self)
{
    void *hud = uiPage(*(uint32_t *)MAIN(G_UI), 2), *map = hud ? uiSlot(hud, 17) : 0;
    void *am = map ? FIELD(void *, map, 0x5c) : 0;
    if (!am || FIELD(uint32_t, am, 0x98) != ROUTE_TO || !FIELD(void *, am, 0x60) || FIELD(uint32_t, map, 0x4c)) return;
    mapSwitch(map);
    if (log_ok()) logf("dahport: %x HUD map: area %u's area map shown, not the whole map", (uint32_t)self, ROUTE_TO);
}

/* per frame (slot 119) */
void dah_area_frame(void *self)
{
    if (!dah_on_desert()) return;
    mine(self);
    route_end(self);
    hunter_move(self);
    hud_map(self);
}
