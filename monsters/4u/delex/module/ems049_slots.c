/* ems049_slots.c: Delex's class slots and class helpers = 4U uEm062's, literal ports in 4U call order (2026-12-13).
 * C = read in code, S = strong, G = guess; 4U = MH4U v1.1, GU = MHGU 1.4 (all through MAIN / FN).
 *
 * 4U -> GU slots (monsters/4u/dahren_mohran/module/em092_slots.c head has the evidence): 39 0x871620 -> 118 (spawn
 * setup), 40 0x8716dc -> 119 (per frame), 47 0x8722dc -> 129 (action start), 48 0x873378 -> 130 (per frame),
 * 51 0x872458 -> 133 (AI conditions); 46 / 50 are `bx lr` in 4U.
 * 54 0x872674 -> 137 (entry action; Red Khezu em003_01.c point 6): setTargetMode(4), 12 / 0, then by the 4U stage
 *   W+0x14b: 2: position and angles 0, area W+0x14c / W+0x200 from the pack record's +0x18 / +0x19; 6: position and
 *   angles 0; 17 / 18: the area from the pack record; any other: position and angles 0 and 0 / 7.
 * 75 0x871e74 -> 168 (joint 200 turned by the angle W+2; Gogmazios em089.c's slot-75 port).
 * Read in 4U, NOT ported (OPEN: no GU slot known):
 *   87 0x872140: returns 0 / 1: variants 1 / 2: W[0] == 0; variant 0: W+0x34c != 1.
 *   0x872194(this, mode, s0): eases the vertical speed W+384 towards 0 (mode 0) or towards 0x93e7b4's value
 *     (mode 1) by s0 * 0.5 * dt per frame through 0x916140 (used by the handlers).
 *
 * The class's own fields: the 4U ctor 0x876dec stores W = [this+0xe28] into this+0x8d88 too, so "[this+0x8d88] + k"
 * IS W + k (k < 0x30), our block DLX_W (C). Its ctor values (C, 0x876e10..0x876e90):
 *   +0x00 u8 0     "may attack" (slot 40: set while the pack allows it / on firm ground)
 *   +0x02 u16 0    slot 40 (variant 0): != 0 clears bit 0x8000 of the part flags W+0x42c, == 0 sets it
 *   +0x04 u16 0
 *   +0x08, +0x0c, +0x10 float 0.0   (+8 / +12 zeroed by slot 40 while dead)
 *   +0x14 float 0.0   seconds a target has been outside the front cone (0x876c2c)
 *   +0x18 float 0.0   120.0 once +0x14 passed 120.0, then counted down (0x876c2c)
 *   +0x1c, +0x1d u8 0
 *   +0x20 float[3] = the position W+0x198 at construction, +0x2c 0.0
 *
 * 4U base fields used here -> GU (evidence): W+0x1c0 em / W+0x1ca / +0x1cb action -> EN_ACT_CAT / NUM (game.h, C);
 * W+0x1c8 -> rec+0x1ba (game.h, C); W+0x198 position -> rec+0x40 (C); W+0x1ac yaw -> rec+0x54 (C); W+360 = the
 * velocity's z (W+352 = rec+0x10: Tigerstripe missing-actions.md, C) -> rec+0x18; W+0x188 (vec4) -> rec+0x30
 * (Stygian em057_01_mv_a.c, C); W+0x42c part flags -> rec+0x3b4 (em092_slots.c, C); W+0x797e spawn byte 3 ->
 * rec+0x5cb6 and W+0x79ba spawn byte 0 (group) -> rec+0x5ce4 (Gogmazios em089_act.c, C); W+0x79af -> rec+0x5cdc
 * (plan.md phase 5, S); W+0x7a34 (float; 4U 0x9239fc = "W+0x7a34 > 0") -> rec+0x5d24 (Tigerstripe
 * missing-actions.md, read there); W+0x5f8 ground attribute word -> this+0x1068 (Purple Gypceros em009_01.c: C for
 * its bit 3 only, so S here); W+0x14c area -> this+0x1054 (em092.h, S); W+0x958 target count / W+0x820 + 32 i ->
 * rec+0x8f0 / rec+0x7bc + 32 i (Tigerstripe missing-actions.md, read there); W+0x1d9 -> EN_CONTROLLED (game.h, C).
 * W+0x7a3e / +0x7a3f -> rec+0x5d2e / +0x5d2f (S, REC_7A3E below). W+0x14b (4U stage number): dlx_stage6().
 * W+0x79bb / bc / bd -> rec+0x5ce5 / 6 / 7 (C, ems049_ai13.c).
 * UNMAPPED (dlx_unmapped: logged once, a fixed value read, marked below): W+0x7993 (AI condition 0).
 *
 * The pack: 4U gives a Delex the pack kind 3 / 4 / 5 by its variant (0x6834b4); GU's manager has no such kinds
 * (0x62e24 gives 0x1031 the default 1) and no per-kind code. The port runs 4U's pack itself: ems049_pack.c (driver),
 * ems049_pack_cb.c (the three kinds), ems049_ai13.c (the AI's pack query); dlx_pack_rec() is this Delex's record
 * there. Per machine, no network messages: a set-list Delex is each machine's own monster in 4U and in GU
 * (ems049_pack.c file head, "Multiplayer"), so every decision of this file is made where it runs; W+0x1d9 /
 * EN_CONTROLLED (0x8719ec) is 1 on every machine for it. */
#include "game.h"
#include "util.h"
#include "ems049.h"
#include "port.h"

void dlx_stub(void *self, const char *what, uint32_t a, uint32_t b);   /* ems049_act.c */
void dlx_876c2c(void *self, void *pack);
void dlx_8718a8_follow(void *self);
int dlx_8719ec_turn(void *self);
void ems049_slots_register(uint32_t *vt);

#define REC_AIM      0x30     /* float[4] [4U W+0x188] */
#define REC_PARTFLAGS 0x3b4    /* u16 [4U W+0x42c] */
#define REC_SPAWN_B3  0x5cb6   /* u8 [4U W+0x797e] */
#define REC_SPAWN_B2  0x5cb7   /* u8 [4U W+0x797f]: the set record's byte a (GU 0x6fc00, C); 0 = shipped online */
#define REC_EMFLAGS   0x1a8    /* u32 [4U W+0x1b4]: the monster's flag word (GU 0xa4c88 from reg_flags), bit 3 = GU
                                  ships it (set by the spawn reset 0xb9a88, read by 0xb167c / setAction 0x765c4, C) */
#define REC_SPAWN_B0  0x5ce4   /* u8 [4U W+0x79ba] */
#define REC_79AF      0x5cdc   /* u8 [4U W+0x79af] */
#define REC_7A34      0x5d24   /* float [4U W+0x7a34] */
#define REC_7A3E      0x5d2e   /* u8 [4U W+0x7a3e], +1 [W+0x7a3f]: S, between W+0x7a38 = rec+0x5d28 (Tigerstripe
                                  missing-actions.md) and W+0x7a44 = rec+0x5d34 (em092_slots.c REC_7A44, C), which
                                  both lie 0x1d10 lower in GU's record; their own readers were not compared */
#define REC_7A3F      0x5d2f
#define REC_TGT_N     0x8f0    /* u8 [4U W+0x958] */
#define REC_TGT_ANG   0x7bc    /* u32 + 32 i [4U W+0x820 + 32 i] */
#define EN_GROUND_ATTR 0x1068  /* u32 [4U W+0x5f8] */
#define EN_AREA_B     0x1054   /* u8 [4U W+0x14c] */
#define setAction1    FN(setActionNext_t, 0x76ab0)                 /* [0x91f744] (em092_slots.c, C) */
#define isBlendingDlx FN(int (*)(void *), 0xb0a8c)                 /* this+0x4f4 > 0 [0x91ad14] (em092_act6.c, C) */
#define thinkClear   FN(void (*)(void *, uint32_t), 0x82524)     /* [0x932ee4] (em092_slots.c, C) */

/* 4U pack record fields (0x50 bytes; GU's record has the same size, phase 5; fields read here: C in 4U only) */
#define PK_STATE   0x0c   /* u8: 1 = hunting, 5 = ?, other */
#define PK_0F      0x0f   /* u8 */
#define PK_AREA    0x18   /* u8 the pack's area */
#define PK_LEADER  0x1c   /* the leader's object */
#define PK_HOME    0x30   /* float[3] */
#define PK_4B      0x4b   /* u8 */

/* 4U 0x568c8c(s0, s1): atan2 as a u16 angle = GU libm atan2f (em092_act6.c atan_u16, S) */
static uint32_t rad_ang(float r) { return (uint32_t)(int32_t)(r * 10430.378f + 0.5f) & 0xffffu; }

static void dlx_unmapped(const char *what, uint32_t bit)
{
    static uint32_t s_done;
    if (s_done & bit) return;
    s_done |= bit;
    logf("delex: 4U field %s has no GU field yet", what);
}

/* 4U's stage number W+0x14b is only compared with 6 / 11 / 12 / 17 / 18 / 2 by this class. The port knows one of
 * them: the Great Desert (4U stage 6) = the running stage alias with our folder 33 (Dah'ren's dah_on_desert()).
 * Returns 1 there; anywhere else 0 and one log line (the 4U stage of another map is not known here). */
static int dlx_stage6(void)
{
    const struct port_stage *s = port_running_alias();
    if (s && s->folder == DAHREN_MOHRAN_STAGE_FOLDER) return 1;
    dlx_unmapped("W+0x14b (4U stage number) outside the Great Desert", 8);
    return 0;
}

/* 4U 0x94d7a8: the action is category 11 or 14, or 12/255 (C) */
static int dlx_dead(void *self)
{
    uint32_t cat = FIELD(uint8_t, self, EN_ACT_CAT);
    return cat == 11 || cat == 14 || (cat == 12 && FIELD(uint8_t, self, EN_ACT_NUM) == 255);
}

/* the pack record of this Delex: 4U 0x683590(0x6834b4(mgr, em, W+0x797e), W+0x79ba), from the port's own pack
 * (ems049_pack.c; GU's manager has no Delex kinds) */
uint8_t *dlx_pack_rec(void *self)
{
    uint8_t *rec = REC(self);
    return dlx_pack_find(dlx_pack_kind(rec[REC_SPAWN_B3]), rec[REC_SPAWN_B0]);
}

/* 4U 0x876c2c(this, pack record) (C): the pack's home into the aim point, and the "may attack" byte by the pack's
 * state */
void dlx_876c2c(void *self, void *pack)
{
    uint8_t *rec = REC(self), *pk = pack;
    float *aim = (float *)(rec + REC_AIM);
    aim[0] = FIELD(float, pk, PK_HOME); aim[1] = FIELD(float, pk, PK_HOME + 4); aim[2] = FIELD(float, pk, PK_HOME + 8);
    aim[3] = 0.0f;
    uint32_t st = pk[PK_STATE];
    DLX_W(uint8_t, self, 0) = 0;
    if (st == 1) {
        /* 0x876cb0: pack byte +0xf is 0 or 2, W+0x79bc < pack +0x4b, and the pack is in this area -> may attack */
        if (pk[PK_0F] == 0 || pk[PK_0F] == 2) {
            uint32_t w79bc = *dlx_pack_w(self, 0x79bc);
            if (w79bc < pk[PK_4B] && FIELD(uint8_t, self, EN_AREA_B) == pk[PK_AREA]) DLX_W(uint8_t, self, 0) = 1;
        }
        /* 0x876cf8: a target whose angle word is outside 0x2000..0xe000 (in front) */
        int32_t n = (int8_t)rec[REC_TGT_N];
        for (int32_t i = 0; i < n; i++) {
            if (FIELD(uint32_t, rec, REC_TGT_ANG + 32 * i) - 0x2000u <= 0xc000u) continue;
            DLX_W(float, self, 0x14) += FIELD(float, self, 28);                      /* 4U this+20 = GU this+28 (dt) */
            if (DLX_W(float, self, 0x14) > 120.0f) DLX_W(float, self, 0x18) = 120.0f;
            return;
        }
        DLX_W(float, self, 0x14) = 0.0f;
        if (DLX_W(float, self, 0x18) <= 0.0f) { DLX_W(uint32_t, self, 0x1c) = 0; return; }   /* a word store in 4U */
        DLX_W(float, self, 0x18) -= FIELD(float, self, 28);
        if (DLX_W(uint8_t, self, 0x1c) == 2) DLX_W(float, self, 0x18) = 0.0f;
        return;
    }
    DLX_W(float, self, 0x14) = 0.0f;
    if (st == 5) {
        if (rec[REC_79AF] == 1) return;
    } else if (FIELD(uint8_t, self, EN_AREA_B) == pk[PK_AREA]) {
        return;
    }
    dlxSubState(self, 1, 0, 0);          /* 0x91b0c8(this, 1, 0) */
}

/* 4U 0x8718a8(this) (C): the forward speed W+360 by the pack leader: no pack / no leader / the leader itself ->
 * 12.5; else by the squared x / z distance d2 to the leader and whether he is ahead (|angle to him - yaw| < 0x4000):
 * ahead: d2 < 640000 -> 12.5, < 4000000 -> 15, else 17; behind: d2 < 640000 -> 12.5, < 4000000 -> 10, else 8 */
void dlx_8718a8_follow(void *self)
{
    uint8_t *rec = REC(self), *pk = dlx_pack_rec(self);
    float *speed = (float *)(rec + REC_VEL + 8);
    void *leader = pk ? FIELD(void *, pk, PK_LEADER) : 0;
    if (!leader || leader == self) { *speed = 12.5f; return; }
    const float *lp = (const float *)(REC(leader) + REC_POS_X), *p = (const float *)(rec + REC_POS_X);
    float dx = lp[0] - p[0], dz = lp[2] - p[2], d2 = dx * dx + dz * dz;             /* 0xaacdd8 */
    uint32_t diff = (rad_ang(atan2f_gu(dx, dz)) - FIELD(uint32_t, rec, REC_YAW)) & 0xffff;   /* 0x568c8c(dx, dz) */
    if (diff >= 0x8000) diff = 0x10000 - diff;
    if (d2 < 640000.0f) *speed = 12.5f;
    else if (diff < 0x4000) *speed = d2 < 4000000.0f ? 15.0f : 17.0f;
    else *speed = d2 < 4000000.0f ? 10.0f : 8.0f;
}

/* 4U 0x8719ec(this) (C): only while this client controls it (W+0x1d9 == 1) and 0x9276b4 finds nothing of kind
 * 0x08000000: the angle a of a find of kind 0x400, and the ground 1.3 body lengths that way (0x924040) is at most
 * 500 above the own height; or, without such a find, the angle of a kind-0x10000 find and that ground is less than
 * 500 below -> setActionNext(3, 0) (the jump out of the sand), return 1; else 0.
 * 0x924040(this, u16 angle, s0) = GU 0xa77b0 (C, bodies compared 2026-12-13: the body length [0x91df20 / 0x712a4]+48
 * x s0 turned by angle + 0x8000, + position, y + 10000, area kind 0x6c1570 / 0x497cc == 2 ? 0 : 128, the ground
 * probe 0x2ba114 / 0x49b4c). What the kinds 0x08000000 / 0x400 / 0x10000 of 0x9276b4 mean was not traced. */
#define groundAhead FN(float (*)(void *, uint32_t, float), 0xa77b0)
int dlx_8719ec_turn(void *self)
{
    if (FIELD(uint8_t, self, EN_CONTROLLED) != 1) return 0;
    if (findTargetEx(self, 0, 0x08000000, 0x2000, 4) != -1) return 0;
    int32_t a = findTargetEx(self, 0, 0x400, 0x2000, 4);
    float y = FIELD(float, REC(self), REC_POS_X + 4);
    if (a != -1) {
        if (!(groundAhead(self, (uint32_t)a, 1.3f) - y <= 500.0f)) return 0;      /* 0x871a78: signed bit compare */
    } else {
        a = findTargetEx(self, 0, 0x10000, 0x2000, 4);
        if (a == -1) return 0;
        if (!(groundAhead(self, (uint32_t)a, 1.3f) - y > -500.0f)) return 0;      /* 0x871ac8: unsigned bit compare */
    }
    setActionNext(self, 3, 0);
    return 1;
}

/* GU slot 118 = 4U slot 39 0x871620(this, flag) (C): flag 0: setTargetMode(4), setAction(6, 32), think request
 * cleared; flag 3: the same with 6/22; then, variant (spawn byte 3) 2: the two sleep flags; W+0x7a3f = 1 */
static void ems049_spawn_setup(void *self, uint32_t flag)
{
    logf("delex: ems049 %x spawn setup flag %u variant %u group %u", (uint32_t)self, flag,
         REC(self)[REC_SPAWN_B3], REC(self)[REC_SPAWN_B0]);
    /* multiplayer (ems049_pack.c file head): the set record's byte a (rec+0x5cb7) and the flag word's bit 3 decide
     * whether GU ships this monster; a Delex of a set list has a = 1 and no bit: its own on every machine, as in
     * 4U. The class and its pack are built for that case only; anything else is said once per spawn. (The owner
     * pair this+0x7420 / +0x7424 is logged as it stands now: GU sets it in the first update, 0xad890.) */
    {
        uint32_t net = FIELD(uint32_t, REC(self), REC_EMFLAGS) & 8, a = REC(self)[REC_SPAWN_B2];
        static uint32_t s_n;
        if (++s_n <= 40)
            logf("delex: ems049 %x net: set byte a %u, network bit %u, controlled %u owner %d -> %s", (uint32_t)self,
                 a, net >> 3, FIELD(uint8_t, self, EN_CONTROLLED), (int32_t)FIELD(int8_t, self, EN_CONTROLLED + 4),
                 net ? "SHIPPED by GU: not what 4U's set lists give, its pack stays per machine (not built for this)"
                     : "this machine's own (4U and GU: a set-list small monster is not shipped)");
    }
    if (flag == 0 || flag == 3) {
        setTargetMode(self, 4);
        setAction1(self, 6, flag == 0 ? 32 : 22);
        thinkClear(self, 0);
    }
    if (REC(self)[REC_SPAWN_B3] == 2) { sleepFlagA(self); sleepFlagB(self); }
    REC(self)[REC_7A3F] = 1;
    /* port-only (S): 4U's ctor already has the spawn position (it copies it to +0x20); whether GU's ctor has it
     * that early is not checked, so a home still at (0, 0, 0) is taken again here, the first code after the spawn */
    const float *h = &DLX_W(float, self, 0x20);
    if (h[0] == 0.0f && h[1] == 0.0f && h[2] == 0.0f) ems049_home_set(self);
}

/* 4U ctor 0x876e70..0x876e90 (C): own block +0x20 = the position W+0x198 (x, y, z), +0x2c = 0.0 */
void ems049_home_set(void *self)
{
    const float *p = &FIELD(float, REC(self), REC_POS_X);
    float *h = &DLX_W(float, self, 0x20);
    h[0] = p[0]; h[1] = p[1]; h[2] = p[2]; h[3] = 0.0f;
}

/* GU slot 119 = 4U slot 40 0x8716dc(this), per frame (C) */
static void ems049_state_frame(void *self)
{
    uint8_t *rec = REC(self);
    uint32_t variant = rec[REC_SPAWN_B3];
    dlx_pack_frame(self);   /* port-only place: 4U runs the pack driver from its manager's frame (0x68f4e0) */
    dlx_fx_frame(self);     /* its sand effects follow it each frame, as 4U's ground records (ems049_fx.c) */
    if (FIELD(uint32_t, self, F_FRAMES) >= 30 && !FIELD(uint8_t, self, F_NETLOG)) {   /* log only: who decides */
        static uint32_t s_n;
        FIELD(uint8_t, self, F_NETLOG) = 1;
        if (++s_n <= 40)
            logf("delex: ems049 %x net at frame 30: network bit %u, controlled %u owner %d, local player %d, set up %u",
                 (uint32_t)self, (FIELD(uint32_t, rec, REC_EMFLAGS) >> 3) & 1, FIELD(uint8_t, self, EN_CONTROLLED),
                 (int32_t)FIELD(int8_t, self, EN_CONTROLLED + 4), FN(int32_t (*)(void), 0x49694)(), rec[0x5cb5]);
    }
    if (dlx_dead(self)) {
        DLX_W(uint8_t, self, 0) = 0;
        DLX_W(float, self, 8) = 0.0f;
        DLX_W(float, self, 12) = 0.0f;
    } else {
        if (variant == 0) {
            /* 0x871748: part flag 0x8000 off while W+2 != 0, on while it is 0; then the pack */
            if (DLX_W(uint16_t, self, 2)) FIELD(uint16_t, rec, REC_PARTFLAGS) &= (uint16_t)~0x8000u;
            else FIELD(uint16_t, rec, REC_PARTFLAGS) |= 0x8000u;
            uint8_t *pk = dlx_pack_rec(self);
            if (pk) dlx_876c2c(self, pk);
        } else if (variant == 1 || variant == 2) {
            /* 0x8717b8: on the ground (state class 0) on a floor with an attribute other than 0x800 -> may attack */
            DLX_W(uint8_t, self, 0) = rec[REC_STATE] == 0 && (FIELD(uint32_t, self, EN_GROUND_ATTR) & ~0x800u) != 0;
        }
        /* 0x8717e8 */
        if (rec[REC_79AF] != 1) {
            /* the 4U stage is not 11 / 12 (0x871840): true on the Great Desert (4U stage 6), dlx_stage6() logs the rest */
            if ((FIELD(float, rec, REC_7A34) > 0.0f /* 0x9239fc */ || rec[REC_7A3E] || dlxHideGet(self) == 1)
                && dlx_stage6()) {
                dlxHideSet1(self);                /* 0x922090 */
                dlxSubState(self, 1, 1, 0);       /* 0x91b0c8(this, 1, 1) */
            }
        }
    }
    if (variant == 2) { sleepFlagA(self); sleepFlagB(self); }
}

/* GU slot 133 = 4U slot 51 0x872458(this, id): the AI table's op-0x6f conditions, jump table 0x87246c (10 entries),
 * other ids 0 (C):
 *   0: target slot 0's kind W+0x278 == 10 and W+0x7993 != 0 (UNMAPPED byte: read as 0 -> false)
 *   1: the vertical speed W+384 <= -300.0 (4U: its bits >= 0xc3960000 unsigned)      2: W+384 >= 0.0
 *   3: the floor attribute W+0x5f8 has bit 0x800 (the sand)
 *   4: with a pack record: this is on the same side of x = 0 as the pack's home x (record +0x30); none -> 0
 *   5: the pack record's byte +0x48; none -> 0        6: 0x932ed0 (the hide state) != 0        7: 0
 *   8: 4U stage 17 areas 2 / 7 or stage 18 area 7 (UNMAPPED stage byte; the Great Desert is 4U stage 6 -> 0, S)
 *   9: the own byte W+0x1c == 2 */
static int ems049_cond_4u(void *self, uint32_t id);

/* log only (test 10): the answers of the conditions the ship script asks (3 sand floor, 4 home side, 5 zone), each
 * time one changes, at most 150 lines */
static int ems049_cond(void *self, uint32_t id)
{
    static uint8_t s_last[3] = {255, 255, 255};
    static uint32_t s_n;
    int v = ems049_cond_4u(self, id);
    if (id >= 3 && id <= 5 && s_last[id - 3] != (uint8_t)v && s_n < 150) {
        s_n++;
        s_last[id - 3] = (uint8_t)v;
        logf("delex: %x AI condition %u (3 on sand, 4 on the pack home's side, 5 pack zone) now %d: floor %x, at %d %d %d",
             (uint32_t)self, id, v, FIELD(uint32_t, self, EN_GROUND_ATTR), (int32_t)FIELD(float, REC(self), REC_POS_X),
             (int32_t)FIELD(float, REC(self), REC_POS_X + 4), (int32_t)FIELD(float, REC(self), REC_POS_Z));
    }
    return v;
}

static int ems049_cond_4u(void *self, uint32_t id)
{
    uint8_t *rec = REC(self), *pk;
    switch (id) {
    case 0:
        if (rec[REC_TGT_KIND] != 10) return 0;
        dlx_unmapped("W+0x7993 (AI condition 0; read as 0)", 16);
        return 0;
    case 1: return VSPEED(self) <= -300.0f;
    case 2: return VSPEED(self) >= 0.0f;
    case 3: return (FIELD(uint32_t, self, EN_GROUND_ATTR) & 0x800u) != 0;
    case 4:
        if (!(pk = dlx_pack_rec(self))) return 0;
        return (FIELD(float, pk, PK_HOME) >= 0.0f) == (FIELD(float, rec, REC_POS_X) >= 0.0f);
    case 5: return (pk = dlx_pack_rec(self)) ? pk[0x48] : 0;
    case 6: return dlxHideGet(self) != 0;
    case 8: dlx_stage6(); return 0;
    case 9: return DLX_W(uint8_t, self, 0x1c) == 2;
    }
    return 0;
}

/* GU slot 129 = 4U slot 47 0x8722dc(this, cat, num): at every action start (C).
 * Variant 0: W+8 = W+12 = 0.0; 6/20 and 6/21: W+12 = 1.0; 7/5: W+8 = 1.0; category 11 (death) with a pack record in
 * state 1: the pack claim 0x683a00(mgr, record, 2, area W+0x14c).
 * Variants 1 / 2: while W+0x79b0 != 0 and the pack record (if any) has byte +0xf != 1: 0x91b0c8(this, 0, 0). */
static void ems049_action_start(void *self, uint32_t cat, uint32_t num)
{
    uint8_t *rec = REC(self), *pk;
    uint32_t variant = rec[REC_SPAWN_B3];
    if (variant == 0) {
        DLX_W(float, self, 8) = 0.0f;
        DLX_W(float, self, 12) = 0.0f;
        if (cat == 6) {
            if (num == 20 || num == 21) DLX_W(float, self, 12) = 1.0f;
        } else if (cat == 7) {
            if (num == 5) DLX_W(float, self, 8) = 1.0f;
        } else if (cat == 11) {
            /* 4U 0x683a00 on the port's own record (4U layout). NOT GU's twin 0x656b4: it reads the area at +0x14
             * (ours has it at +0x18) and tail-calls GU's pack sender 0x66910, which online would ship a message 6
             * built from our record's bytes to the other machines' GU managers (C, read 2026-12-13; used here
             * until then) */
            if ((pk = dlx_pack_rec(self)) && pk[PK_STATE] == 1) pk_683a00(pk, 2, FIELD(uint8_t, self, EN_AREA_B));
        }
    } else if (variant == 1 || variant == 2) {
        if (!rec[REC_79AF + 1]) return;                    /* W+0x79b0 = rec+0x5cdd (plan.md phase 5, S) */
        if ((pk = dlx_pack_rec(self)) && pk[PK_0F] == 1) return;
        dlxSubState(self, 0, 0, 0);
    }
}

/* GU slot 130 = 4U slot 48 0x873378(this), per frame (C): the u16 value W+2 (an angle; who reads it besides slot 40
 * is not read yet: OPEN). dt = 4U this+20 = GU this+28. Category 13: W+2 = 0.
 * While W+8 > 0 (set 1.0 by 7/5): W+2 rises by 794.25 dt to 6354 (not while the motion blends, 0x91ad14 = GU
 *   0xb0a8c, C); from there W+8 counts up by dt: up to 4.0 W+2 rises by 1365.25 dt (cap 11833), after it falls by
 *   the same (floor 6372); W+8 past 8.0 starts again at 1.0.
 * Else while W+12 > 0 (set 1.0 by 6/20, 6/21): the same with 397.125 dt, then 546.1 dt, turn at 10.0, restart 20.0.
 * Else: W[0] ("may attack") != 0: W+2 rises by 637 dt (cap 12743); == 0: falls by 637 dt (floor 0). */
static uint32_t dlx_u32f(float f) { return f > 0.0f ? (uint32_t)f : 0; }     /* vcvt.u32.f32 */

static void dlx_wave(void *self, float *t, float rise, float swing, float turn, float restart)
{
    float dt = FIELD(float, self, 28);
    uint32_t v = DLX_W(uint16_t, self, 2);
    if (v < 6354) {
        if (isBlendingDlx(self)) return;
        v = (v + dlx_u32f(dt * rise)) & 0xffff;
        DLX_W(uint16_t, self, 2) = v > 6354 ? 6354 : (uint16_t)v;
        return;
    }
    uint32_t inc = dlx_u32f(dt * swing);
    if (*t <= turn) {
        DLX_W(uint16_t, self, 2) = (uint16_t)(v + inc);
        if (DLX_W(int16_t, self, 2) > 11833) DLX_W(uint16_t, self, 2) = 11833;
    } else {
        DLX_W(uint16_t, self, 2) = (uint16_t)(v - inc);
        if (DLX_W(int16_t, self, 2) < 6372) DLX_W(uint16_t, self, 2) = 6372;
    }
    *t += dt;
    if (*t > restart) *t = 1.0f;
}

static void ems049_frame48(void *self)
{
    float dt = FIELD(float, self, 28);
    if (FIELD(uint8_t, self, EN_ACT_CAT) == 13) { DLX_W(uint16_t, self, 2) = 0; return; }
    if (DLX_W(float, self, 8) > 0.0f) { dlx_wave(self, &DLX_W(float, self, 8), 794.25f, 1365.25f, 4.0f, 8.0f); return; }
    if (DLX_W(float, self, 12) > 0.0f) { dlx_wave(self, &DLX_W(float, self, 12), 397.125f, 546.1f, 10.0f, 20.0f); return; }
    uint32_t step = dlx_u32f(dt * 637.0f);
    if (DLX_W(uint8_t, self, 0)) {
        DLX_W(uint16_t, self, 2) = (uint16_t)(DLX_W(uint16_t, self, 2) + step);
        if (DLX_W(int16_t, self, 2) > 12743) DLX_W(uint16_t, self, 2) = 12743;
    } else {
        int32_t v = (int32_t)DLX_W(uint16_t, self, 2) - (int32_t)step;
        DLX_W(uint16_t, self, 2) = v >= 0 ? (uint16_t)v : 0;
    }
}

/* GU slot 137 = 4U slot 54 0x872674(this, u8 *cat, u8 *num): the entry action of a later spawn (GU asks slot 137
 * in its spawn reset 0xb8c54's entry case, kinds 1 / 5: Red Khezu em003_01.c point 6, C there). 4U (C):
 * setTargetMode(4), 12 / 0, then by the 4U stage: 6 (the Great Desert = our stage folder 33, the test Dah'ren's
 * dah_on_desert() makes): position and the three angles 0. Stages 2 / 17 / 18 (area from the pack record) and the
 * rest (position 0 and 0 / 7) are not built: a Delex only spawns on the Great Desert here; logged if it happens. */
static void ems049_entry(void *self, uint8_t *cat, uint8_t *num)
{
    const struct port_stage *s = port_running_alias();
    setTargetMode(self, 4);
    *cat = 12;
    *num = 0;
    if (!(s && s->folder == DAHREN_MOHRAN_STAGE_FOLDER)) {
        logf("delex: entry (4U slot 54) outside the Great Desert: 4U's stage cases 2 / 17 / 18 / other not built");
        return;
    }
    float *p = (float *)(REC(self) + REC_POS_X);
    uint32_t *a = (uint32_t *)(REC(self) + REC_ANGLES);
    p[0] = p[1] = p[2] = 0.0f;
    a[0] = a[1] = a[2] = 0;
    logf("delex: ems049 %x entry 12/0 at the origin (4U slot 54, stage 6)", (uint32_t)self);
}

/* GU slot 168 = 4U slot 75 0x871e74(this), per frame (Gogmazios em089.c registers its 4U slot 75 there, C there).
 * 4U (C): a = W+2 (u16) * 6.2831855 / 65536; the identity matrix 0x10e6448 (Tigerstripe notes/blast.md) times a
 * turn about x (rows (1, 0, 0), (0, cos, sin), (0, -sin, cos); sin 0xd145ac, cos 0xd13278), its last row = the
 * local translation of joint 200 (0xb052ec), written as joint 200's local matrix (0xb05754 = GU 0x72438; the joint
 * table this+0x494 x 160 bytes, ids this+0x498, translation +0x80: Gogmazios em089_efx.c, C there).
 * So slot 48's angle W+2 turns joint 200 (which part of the body that is was not looked up in the model). */
static void ems049_joint200(void *self)
{
    float a = (float)DLX_W(uint16_t, self, 2) * 6.2831855f * (1.0f / 65536.0f), s = sinf_gu(a), c = cosf_gu(a);
    uint8_t *ids = FIELD(uint8_t *, self, 0x498), *joints = FIELD(uint8_t *, self, 0x494);
    if (!ids || !joints || ids[200] == 255) return;
    const float *t = (const float *)(joints + 160u * ids[200] + 0x80);
    float m[16] = {1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, t[0], t[1], t[2], 1.0f};
    FN(void (*)(void *, uint32_t, const float *), 0x72438)(self, 200, m);
}

void ems049_slots_register(uint32_t *vt)
{
    vt[168] = (uint32_t)&ems049_joint200;               /* [4U slot 75] */
    vt[137] = (uint32_t)&ems049_entry;                  /* [4U slot 54] */
    vt[130] = (uint32_t)&ems049_frame48;                /* [4U slot 48] (em092_slots.c head) */
    vt[SLOT_ACTION_START] = (uint32_t)&ems049_action_start;
    vt[SLOT_AI_COND] = (uint32_t)&ems049_cond;
    vt[SLOT_SPAWN_SETUP] =(uint32_t)&ems049_spawn_setup;
    vt[SLOT_STATE_FRAME] = (uint32_t)&ems049_state_frame;
}
