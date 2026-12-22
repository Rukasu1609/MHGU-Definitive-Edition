/* em092_shell020.c: the rock Dah'ren carries on its back and throws onto the ship, 4U uShell020 kind 0 (factory case
 * 20 via 0x6621a0; 672 B, vtable 0xe6db4c: ctor 0xc74520, slot 22 init 0xc736e4, slot 23 per frame 0xc73808, slot 24
 * kill 0xc744ec; launch method 0xc743a4 called directly by em046). Posted by 0x835cf8 into W+0x20 (em092_move.c).
 * C = read in 4U code, S = strong, G = guess.
 *
 * Ctor 0xc74520 (C): +0xfd kind; area = owner W+0x14c; angles = owner W+0x1a8 / W+0x1ac; joint +0x290 (u16, 101);
 * A +0x270, B +0x280; duration +0x294 = s0; station +0x292 = 255; flag +0x29c = 0; next shake +0x298 = 0.0;
 * +0xf3 = 0; HP +0x26c = 500 (u32).
 * Init 0xc736e4 (C): +0xf1 = 1; effect-model object 0xc0a360(mgr *0x10572a4, {255, group 55, model 0, pos 0, rot 0,
 * scale 1.0 x3, +0x38 this, +0x3c 8 (dies with it), +0x40 255 (the parent's own matrix)}) = table 0xef8c4c ->
 * effect\base\em\em046\em046_missle on the shell; arm 0x9ab120(records 0x102c5e0, volumes 0x102c528, record 1, 31, 2);
 * hurt volume 0xbdc1f8(this+0x200, 0x102c52c, 2, this, 0); +0xf2 = 0; +316 = 0; sound 220 em046_se_rock_reload on the
 * shell (0x304d3c); then slot 23 in the same tick.
 * Here (2026-12-10): the model = a code-made GU uBaseModel (Gogmazios' tar coat / the gong's bachi pattern) of the
 * converted em046_missle (build_em092_arc.py MISSLE, stage material), posed every frame at the shell's position and
 * angles (its own matrix = joint 255; the angles' order is 0xd076b0's: M = Rz Rx Ry for row vectors, C, so the
 * quaternion is qy qx qz), killed with the shell. The hurt volume = GU's uShell base 0x4a2240(this, bodydata i, flag)
 * = 0x169b08(this + 0x1518, def bodydata i, 2, this, flag), the same stores as 4U 0xbdc1f8 (+5 on, +0xc owner, +0x10
 * kind, +0x30 / +0x34 / +0x38 cleared, +0x36 flag, +0x3c record; C), bodydata 0 / 1 = 4U records 0x102c52c /
 * 0x102c584 (build_em092_arc.py SHELL_BDD). The hit damage: 4U adds it to +0x234 (s16, volume +0x34) in 0xbedc78 /
 * 0xbedcd4 = GU 0x16d484 / 0x16d4c0 (kind 2 -> the attacker's damage, the same code, C) = GU shell +0x154c.
 * Frame 0xc73808 (C): owner none or owner area != shell area -> +0xf1 = 2 (ends, nothing posted). By +0xf2:
 *  0 on the back: t +316 += dt while t < duration; local = A + (B - A) t / duration (else B); while moving and
 *    t > +0x298: random r (0x2b568c(*0xfb6b7c, 1)), shake by the +0xf3 cycle (signs x / z: 0 (+,+) -> 1 (-,-) ->
 *    2 (+,-) -> 3 (-,+) -> 0): x += (r & 15) sx, y += ((r >> 2) & 15) 3.2, z += ((r >> 4) & 15) sz, +0x298 = t +
 *    ((r >> 6) & 15) + 1; position = joint matrix (0xb05478, joint +0x290) * local; angles = euler (0xd076b0) of
 *    rotX(-0.349066) * joint matrix, * 10430.4 + 0.5 (u16); +0xfc = owner +0xd2c (G: not ported).
 *  1 flying: +448 = 100, previous = position, move (0x9ab0a0), yaw = atan2(vx, vz), x = atan2(-vy, h) + 0x4000; when
 *    vy < 0 and target y >= y: +0xf2 = 2, position = target - (100, 100, 100), map segment 0x2b96e4(position ->
 *    previous, area, out = the target, mask 16, flags 0x9aad8c), position = target; attack slots off; effect group 55
 *    file 8 (em046_010) or, area 2 with info byte +9 != 1, file 24 (em046_033), mask 0x2101, on the shell
 *    (0xc08698); camera shake 0xbfded0(*0x105729c, 6) (= dah_bfded0_quake, PORTED 2026-12-10 test 4); sound 207 em046_se_Big_Rock on the shell; rank
 *    0x69ae70 == 5 and area 1 and owner W+0xb15 in 80..89 -> em046 0x831d48(owner, 3) (NOT PORTED: a sound manager
 *    call 0x3127f4(id 62), logged).
 *  2 landed: station != 255 -> 0x6c3000(stage *0xfcf45c, station, 0) every frame (ship station blocked, NOT
 *    PORTED: see the station note below); 0x6c6e0c(stage, 2) != 0 -> HP 0 (PORTED 2026-12-10 test 4:
 *    dah_ship_moving, the ship KowareObj's status 3..8 / 10 = the deck moves, C); rank >= 5 and area
 *    2: timer +0x294 (0x9aad4c) out -> HP 0.
 *  Tail 0xc74220: a hit on the hurt volume (+0x206 != 255) -> HP -= s16 +0x234, +0x234 = 0 (here GU +0x151e /
 *    +0x154c); HP <= 0 -> hurt off (+0x205 = 0), +0xf1 = 2, effect group 55 file 10 (em046_012), all elements, at
 *    the position turned by (0, +0x114 * 2 pi / 65536, 0) (0xc08628), sound 208 em046_se_Big_Rock_Crush on the
 *    shell. No drop, no other reward (C: nothing else in the tail).
 * Kill 0xc744ec (C): station != 255 -> 0x6c3000(stage, station, 1) (dah_station_set), base kill.
 * Stations (traced 2026-12-10, test 4, C): 0x6c3000(stage, station, flag) sets (flag 0) / clears (flag 1) bits of
 *   sStage+0x1c (station 1 -> 0x4, 2 -> 0x30, 3 -> 0x2, 4 -> 0x28, 6 -> 0x80, 255 -> 0x40 with the flag reversed), then
 *   0x6c297c rebuilds sStage+0x14, the per-SIS-id enable mask (the same mask 4U's exit check 0x6c6160 reads): id 1 off
 *   while bit 0x4 or 0x40, id 3 off while 0x2 or 0x40, id 4 / 2 / 5 / 6 off while 0x8 / 0x10 / 0x20 / 0x80. So a rock
 *   lying on a station switches that deck gimmick's prompt off until it breaks, and a tilted deck (0x40, cleared at the
 *   end of the level actions 15 / 16 / 23..28, 0x1cf074) switches ids 1 / 3 off.
 *   PORTED 2026-12-17 (Discord report: a rock on a station did not stop the artillery): dah_station_set keeps the
 *   bits as 0x6c3000, dah_station_tick applies 0x6c297c's rule to the ship's GU interaction records. The SIS ids are
 *   the m06a01 / m06a02 points (C, -info SIS): 1 / 3 = the ballistas (kind 3), 2 / 4 = the cannons (kind 4), 5 = the
 *   gong (kind 6), 6 = the Dragonator (kind 5; area 2's is id 0, never blocked). GU (C): every frame 0x31a2d8 offers
 *   the local hunter a record only if 0x319244 passes, which needs bit 4 of record +0x70 clear; GU sets that bit only
 *   on records its shells own (0x449c08, 0x461298), never on the SIS-built ones (0x31aee8) nor on the gong's
 *   (em092_gong.c), so the port owns it there. Records are found by kind and 4U point (x, z). Not ported: the tilt
 *   bit 0x40 (cleared by the KowareObj at 0x1cf074; no setter found: no other 0x6c3000 call with 255, no store of
 *   0x40 to sStage+0x1c) and 0x6c297c's other branch (word *0xfbeffc+0xac164 bit 0x800, meaning not traced; G that
 *   the ship takes the branch read here).
 * Launch 0xc743a4(shell, &target, &velocity, &acceleration, station, flag) (C): +0xf2 = 1, target +0x280, velocity
 * +0x140, acceleration +0x150, station +0x292, +0xfc = 1, flag +0x29c, unit scale +96.. = (1.5, 1.0, 1.5) (G
 * whether the effect model takes the shell's unit scale: not applied, the rock keeps scale 1.0), re-arm
 * 0x9ab120(.., record +0xfd = 0, 31, 2), hurt record +0x23c = 0x102c584 and +0x236 |= 1 (here: 0x4a2240(this, 1,
 * flag | 1) with +0x30 / +0x34 / +0x38 kept, which GU's set-up clears); flag ? (HP 100, +0x294 = 900) : (HP 200; rank
 * >= 5 and area 2 -> +0x294 = 2400).
 * Ship damage: no fort / ship HP call anywhere in the class (C); a landed rock blocks a ship station instead.
 * Part break (4U slot 64, em092_slots_48.c): each uShell020 with +0xf2 == 0 gets HP 0 = dah_shell20_break. AI
 * condition 9 reads +0xf2 = dah_shell20_state. */
#include "em092_shell.h"
#include "port.h"

typedef uint32_t (*map_segment_t)(void *mgr, const float *from, const float *to, uint32_t area, float *out,
                                  void *info, uint32_t mask, uint32_t flags);
#define mapSegment     FN(map_segment_t, 0x1838fc)    /* = 4U 0x2b96e4 */
typedef uint32_t (*shell_flags_t)(void *self);
#define colFlags       FN(shell_flags_t, 0x4a2a8c)    /* = 4U 0x9aad8c */
typedef void (*joint_mtx_t)(void *unit, uint32_t joint, float *out);
#define jointMtx       FN(joint_mtx_t, 0xc1660)       /* = 4U 0x930894 (0xb05478's matrix, S) */
typedef void (*mtxEuler_t)(float *e, const float *m);
#define mtxEuler       FN(mtxEuler_t, 0x7c6914)       /* [0xd076b0] (Stygian em057_01_mv_d.c, C) */
#define rand16         FN(uint32_t (*)(void), 0x496f0) /* [0x2b568c(*0xfb6b7c, 1)] (W pair; em092_slots_48.c) */
typedef int32_t (*questRank_t)(void *quest);
#define questRank      FN(questRank_t, 0x3a8d68)      /* [0x69ae70(sQuest)] (em092_slots.c) */
#define QUEST          (*(uint8_t **)MAIN(0x188ad90))
typedef void (*shell_fn_t)(void *self);
#define shellMove      FN(shell_fn_t, 0x4a2304)
#define shellKill      FN(shell_fn_t, 0x4a247c)
typedef int (*shell_setup_t)(void *self, void *param);
#define shellSetup     FN(shell_setup_t, 0x43b4bc)
#define COL_MGR        (*(void **)MAIN(0x21270e0))
#define SLOT_KILL      16
#define TILT_X         (-0.349066f)                   /* 0xc73c70 */
#define EFX_DIE_MAX    300.0f
#define S20_MAGIC      0x30324144u                    /* "DA20" */

#define R_MAGIC   (SHELL_FIELDS + 0x00)   /* u32 S20_MAGIC (this class) */
#define R_KIND    (SHELL_FIELDS + 0x04)   /* u8 [+0xfd] */
#define R_STATE   (SHELL_FIELDS + 0x05)   /* u8 0 new, 1 alive, 2 done [+0xf1] */
#define R_MODE    (SHELL_FIELDS + 0x06)   /* u8 0 back, 1 flying, 2 landed [+0xf2] */
#define R_CYCLE   (SHELL_FIELDS + 0x07)   /* u8 shake cycle [+0xf3] */
#define R_STATION (SHELL_FIELDS + 0x08)   /* u8 [+0x292] */
#define R_FLAG    (SHELL_FIELDS + 0x09)   /* u8 [+0x29c] */
#define R_ARMED   (SHELL_FIELDS + 0x0a)
#define R_DYING   (SHELL_FIELDS + 0x0b)
#define R_JOINT   (SHELL_FIELDS + 0x0c)   /* u32 [+0x290] */
#define R_HP      (SHELL_FIELDS + 0x10)   /* s32 [+0x26c] */
#define R_T       (SHELL_FIELDS + 0x14)   /* float [+316] */
#define R_DUR     (SHELL_FIELDS + 0x18)   /* float [+0x294] duration, then the landed timer */
#define R_NEXT    (SHELL_FIELDS + 0x1c)   /* float [+0x298] */
#define R_A       (SHELL_FIELDS + 0x20)   /* float[3] [+0x270] */
#define R_B       (SHELL_FIELDS + 0x2c)   /* float[3] [+0x280] B, then the target */
#define R_VEL     (SHELL_FIELDS + 0x38)   /* float[3] [+0x140] */
#define R_ACC     (SHELL_FIELDS + 0x44)   /* float[3] [+0x150] */
#define R_PREV    (SHELL_FIELDS + 0x50)   /* float[3] [+0x120] */
#define R_SERIAL  (SHELL_FIELDS + 0x5c)
#define R_EFX     (SHELL_FIELDS + 0x60)   /* void * the landing effect (on the shell) */
#define R_DIE_T   (SHELL_FIELDS + 0x64)
#define R_MODEL   (SHELL_FIELDS + 0x68)   /* uint8_t * the code-made em046_missle model [4U the 0xc0a360 object] */
#define R_SIZE    (SHELL_FIELDS + 0x70)

/* the hurt volume (GU uShell base, C: see the header) */
#define S_HURT    0x1518                  /* [4U +0x200] */
#define HURT_ON   (S_HURT + 0x05)         /* u8 [+0x205] */
#define HURT_HIT  (S_HURT + 0x06)         /* u8 hitter, 255 = none [+0x206] */
#define HURT_AREA (S_HURT + 0x07)         /* u8 area an attack must share [+0x207] */
#define HURT_T    (S_HURT + 0x30)         /* float [+0x230] */
#define HURT_DMG  (S_HURT + 0x34)         /* s16 damage taken [+0x234] */
#define HURT_FLAG (S_HURT + 0x36)         /* u8 [+0x236] */
#define HURT_38   (S_HURT + 0x38)         /* s16 [+0x238] */
typedef void (*hurt_setup_t)(void *self, uint32_t i, uint32_t flag);
#define hurtSetup FN(hurt_setup_t, 0x4a2240)   /* this, def bodydata i (0x48aab0), flag (Berserk berserk_shell.c) */
#define BDD_INIT  0u                      /* 4U record 0x102c52c */
#define BDD_LAUNCH 1u                     /* 4U record 0x102c584 */

/* The hurt volume's area (C): 4U 0xbdc1f8 takes it by record kind, kind 2 (a shell) = the shell's own area byte +0x130
 * (= GU +0x1054, SH_AREA). GU's 0x169b08 writes the owner's +0x1054 only when the owner is a hunter (DTI 0x1898670,
 * 0x169b70..0x169bb4) and 255 for anything else, and its hunter attacks carry the hunter's area (0x168960, the same
 * test at 0x168b68..0x168bc4). The collision loop needs hurt +7 == attack +7 (0x16b768..0x16b778), so a GU shell is
 * never hit by a hunter: the rocks could not be broken (Discord report, 2026-12-17: no "hit by" line in the player's
 * log, three rocks landed). Written after each set-up, as 4U's. */
static void hurt_area(void *self)
{
    FIELD(uint8_t, self, HURT_AREA) = FIELD(uint8_t, self, SH_AREA);
}

/* code-made model (em092_gong.c's bachi, Gogmazios em089_tarhunter.c) */
#define RES_MGR        0x2126a64u
#define UNIT_MGR       (*(void **)MAIN(0x2126f48))
#define MISSLE_HASH    0x45cc9d44u        /* crc32(DAH_MISSLE_PATH) ^ ~0 (asserted by build_em092_arc.py) */
#define TYPE_MOD       0x58a15856u
#define MODEL_LINE     19u                /* uShellSt008 0x498c48 (GU's code-made stage model) */
#define MODEL_MASK     0x200000ull
#define resRelease     FN(void (*)(void *), 0x887660)
#define modelAlloc     FN(void *(*)(uint32_t, uint32_t), 0x88e6dc)
#define modelCtor      FN(void (*)(void *), 0x88e71c)
#define unitAdd        FN(void (*)(void *, uint32_t, void *, uint64_t), 0xc067ec)
#define VT(o, off)     ((*(uint32_t **)(o))[(off) / 4])
#define M_FLAGS        0xcu
#define M_DRAWN        (1u << 11)         /* draw bit (em092_gong.c bachi_draw) */
#define playerArea     FN(uint32_t (*)(void), 0x4971c)
#define M_POS          0x40u
#define M_QUAT         0x50u

#define VEC(p, off) (&FIELD(float, p, off))

static shcls_t s_cls;
static uint32_t s_serial;

static uint32_t rad_ang(float r) { return (uint32_t)(int32_t)(r * (65536.0f / 6.28318531f)) & 0xffff; }
static float fsqrt(float x)
{
    float r;
    __asm__("vsqrt.f32 %0, %1" : "=t"(r) : "t"(x));
    return r;
}

static void once(void *owner, uint32_t bit, const char *what, uint32_t a, uint32_t b)
{
    static uint32_t s_done;
    if (s_done & bit) return;
    s_done |= bit;
    if (owner) dah_stub(owner, what, a, b);
    else logf("dahport: rock20 stub: %s (%x %x)", what, a, b);
}

static int is_s20(void *sh)
{
    return dah_shell_is_ours(sh) && FIELD(uint32_t, sh, R_MAGIC) == S20_MAGIC;
}

/* ---- the rock's model (4U effect model {55, 0} on the shell, see the header) ---- */
static int model_alive(uint8_t *m) { return m && (FIELD(uint32_t, m, M_FLAGS) & 7) - 1 <= 1; }

static uint8_t *model_make(void)
{
    void *mgr = *(void **)MAIN(RES_MGR);
    if (!mgr) return 0;
    void *(*find)(void *, uint32_t, uint32_t, uint32_t) = (void *(*)(void *, uint32_t, uint32_t, uint32_t))VT(mgr, 0x38);
    void *res = find(mgr, (uint32_t)find, MISSLE_HASH, TYPE_MOD);
    if (!res) return 0;
    uint8_t *m = modelAlloc(1136, 16);
    if (!m) { resRelease(res); return 0; }
    modelCtor(m);
    unitAdd(UNIT_MGR, MODEL_LINE, m, MODEL_MASK);
    ((void (*)(void *, void *))VT(m, 0x58))(m, res);  /* setModel: takes its own reference */
    resRelease(res);
    FIELD(uint32_t, m, M_FLAGS) &= ~(1u << 10);
    return m;
}

static void model_kill(void *self)
{
    uint8_t *m = FIELD(uint8_t *, self, R_MODEL);
    if (model_alive(m)) ((void (*)(void *))VT(m, 0x40))(m);
    FIELD(uint8_t *, self, R_MODEL) = 0;
}

static void qmul(float *o, const float *a, const float *b)   /* Hamilton, (x, y, z, w) */
{
    float x = a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1];
    float y = a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0];
    float z = a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3];
    float w = a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2];
    o[0] = x; o[1] = y; o[2] = z; o[3] = w;
}

/* Drawn only while the local player is in the rock's area: the camp and the ship share one coordinate space, so the
 * rock showed inside the camp (#98). 4U's effect model does the same (C): its frame 0x256fb4 -> 0x34a490 takes the
 * parent shell's area (+0x130, 0x34a31c), and 0x34a3bc shows it only where that is the stage's +0xc90. */
static void model_draw(void *self, uint8_t *m)
{
    static uint32_t s_n;
    uint32_t f = FIELD(uint32_t, m, M_FLAGS), vis = playerArea() == FIELD(uint8_t, self, SH_AREA);
    uint32_t nf = vis ? (f | M_DRAWN) : (f & ~M_DRAWN);
    if (nf == f) return;
    FIELD(uint32_t, m, M_FLAGS) = nf;
    if (++s_n <= 10) logf("dahport: rock20 %u %s (player area %u)", FIELD(uint32_t, self, R_SERIAL),
                          vis ? "shown" : "hidden", playerArea());
}

/* the model on the shell's own matrix: its position, its u16 angles (x, y, z) as 0xd076b0 reads them */
static void model_pose(void *self)
{
    uint8_t *m = FIELD(uint8_t *, self, R_MODEL);
    if (!model_alive(m)) { FIELD(uint8_t *, self, R_MODEL) = 0; return; }
    model_draw(self, m);
    const float *p = VEC(self, SH_POS);
    for (int i = 0; i < 3; i++) FIELD(float, m, M_POS + 4 * i) = p[i];
    FIELD(float, m, M_POS + 12) = 0.0f;
    float h[3];
    for (int i = 0; i < 3; i++)
        h[i] = (float)(FIELD(uint32_t, self, SH_ANGLES + 4 * i) & 0xffff) * (6.28318531f / 65536.0f) * 0.5f;
    float qx[4] = {sinf_gu(h[0]), 0.0f, 0.0f, cosf_gu(h[0])};
    float qy[4] = {0.0f, sinf_gu(h[1]), 0.0f, cosf_gu(h[1])};
    float qz[4] = {0.0f, 0.0f, sinf_gu(h[2]), cosf_gu(h[2])};
    float t[4], q[4];
    qmul(t, qy, qx);
    qmul(q, t, qz);
    for (int i = 0; i < 4; i++) FIELD(float, m, M_QUAT + 4 * i) = q[i];
    ((void (*)(void *))VT(m, 0x4c))(m);           /* code-made models are static: local + world every frame */
    ((void (*)(void *))VT(m, 0x50))(m);
}

/* ---- state 0: on the back (0xc7387c..0xc73e90) ---- */
static void back_step(void *self, void *owner)
{
    float *t = &FIELD(float, self, R_T), dur = FIELD(float, self, R_DUR);
    const float *a = VEC(self, R_A), *b = VEC(self, R_B);
    float l[3] = {b[0], b[1], b[2]};
    if (*t < dur) {
        *t += shell_dt(self);
        if (*t < dur) {
            float k = *t / dur;
            for (int i = 0; i < 3; i++) l[i] = a[i] + (b[i] - a[i]) * k;
            if (*t > FIELD(float, self, R_NEXT)) {
                uint32_t r = rand16();
                float sx, sz;
                switch (FIELD(uint8_t, self, R_CYCLE)) {
                case 0: sx = 1.0f; sz = 1.0f; FIELD(uint8_t, self, R_CYCLE) = 1; break;
                case 1: sx = -1.0f; sz = -1.0f; FIELD(uint8_t, self, R_CYCLE) = 2; break;
                case 2: sx = 1.0f; sz = -1.0f; FIELD(uint8_t, self, R_CYCLE) = 3; break;
                default: sx = -1.0f; sz = 1.0f; FIELD(uint8_t, self, R_CYCLE) = 0; break;
                }
                l[0] += (float)(r & 15) * sx;
                l[1] += (float)((r >> 2) & 15) * 3.2f;
                l[2] += (float)((r >> 4) & 15) * sz;
                FIELD(float, self, R_NEXT) = *t + ((float)((r >> 6) & 15) + 1.0f);
            }
        }
    }
    float m[16];
    jointMtx(owner, FIELD(uint32_t, self, R_JOINT), m);
    float *p = VEC(self, SH_POS);
    for (int i = 0; i < 3; i++) p[i] = l[0] * m[i] + l[1] * m[4 + i] + l[2] * m[8 + i] + m[12 + i];
    /* rotX(-0.349066) * joint matrix (rows: x, y c + z s, -y s + z c), then its euler angles */
    float s = sinf_gu(TILT_X), c = cosf_gu(TILT_X), r[16];
    for (int j = 0; j < 4; j++) {
        r[j] = m[j];
        r[4 + j] = c * m[4 + j] + s * m[8 + j];
        r[8 + j] = -s * m[4 + j] + c * m[8 + j];
        r[12 + j] = m[12 + j];
    }
    float e[4];
    mtxEuler(e, r);
    for (int i = 0; i < 3; i++)
        FIELD(uint32_t, self, SH_ANGLES + 4 * i) = (uint32_t)(int32_t)(e[i] * 10430.4f + 0.5f) & 0xffff;
}

/* ---- state 1: flying (0xc73eb4..0xc741b4) ---- */
static void fly_step(void *self, void *owner)
{
    float *pos = VEC(self, SH_POS), *prev = VEC(self, R_PREV), *p2 = VEC(self, SH_POS2);
    float *vel = VEC(self, R_VEL), *acc = VEC(self, R_ACC), *tg = VEC(self, R_B);
    uint32_t area = FIELD(uint8_t, self, SH_AREA);
    FIELD(float, self, SH_ATK0 + ATK_TIME) = 100.0f;
    for (int i = 0; i < 3; i++) prev[i] = p2[i] = pos[i];
    float dt = shell_dt(self), h = dt * dt * 0.5f;                     /* 0x9ab0a0 */
    for (int i = 0; i < 3; i++) { pos[i] += vel[i] * dt + acc[i] * h; vel[i] += acc[i] * dt; }
    FIELD(uint32_t, self, SH_ANGLES + 4) = rad_ang(atan2f_gu(vel[0], vel[2]));
    FIELD(uint32_t, self, SH_ANGLES) =
        (rad_ang(atan2f_gu(-vel[1], fsqrt(vel[0] * vel[0] + vel[2] * vel[2]))) + 0x4000) & 0xffff;
    if (!(vel[1] < 0.0f) || tg[1] < pos[1]) return;
    FIELD(uint8_t, self, R_MODE) = 2;                                  /* landed */
    for (int i = 0; i < 3; i++) pos[i] = tg[i] - 100.0f;
    float out[4] = {tg[0], tg[1], tg[2], 0.0f};
    uint8_t info[128] = {0};
    uint32_t hit = mapSegment(COL_MGR, pos, prev, area, out, info, 16, colFlags(self));
    for (int i = 0; i < 3; i++) pos[i] = tg[i] = out[i];
    /* 4U 0xc73fec / 0xc73ff0: attack slot 0 off only. Its hurt volume (S_HURT) stays on: GU hits it and pushes hunters
     * out of it (0x17cb48, flag bit 0); shell_slots_off here (until 2026-12-17) also cleared HURT_ON, so the landed
     * rock took no hit and hunters walked through it (the maintainer's test, quest 11150) */
    FIELD(uint8_t, self, SH_ATK0 + 6) = 255;
    FIELD(uint8_t, self, SH_ATK0 + ATK_ACTIVE) = 0;
    uint32_t id = (area == 2 && info[9] != 1) ? DAH_EFX_LAND_SAND : DAH_EFX_LAND;
    if (FIELD(void *, self, R_EFX)) efx_finish(FIELD(void *, self, R_EFX));
    FIELD(void *, self, R_EFX) = efx_on(owner, id, self);
    if (owner) dah_bfded0_quake(owner, 6);   /* 0xbfded0(*0x105729c, 6): the same call as 7.x's (em092_act7a.c, test 4) */
    shell_snd_obj(owner, DAH_SND_BIG_ROCK, self, area);
    if (questRank(QUEST) == 5 && area == 1)
        once(owner, 2, "uShell020 landing (rank 5, area 1): em046 0x831d48(owner, 3) when W+0xb15 in 80..89, not ported",
             3, 0);
    static uint32_t s_n;
    if (++s_n <= 40)
        logf("dahport: rock20 %u landed at %d %d %d area %u hit %x info9 %u efx %u -> %x, hurt %u flag %x area %u",
             FIELD(uint32_t, self, R_SERIAL), (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2], area, hit, info[9], id,
             (uint32_t)FIELD(void *, self, R_EFX), FIELD(uint8_t, self, HURT_ON), FIELD(uint8_t, self, HURT_FLAG),
             FIELD(uint8_t, self, HURT_AREA));
}

/* ---- ship stations (4U 0x6c3000 / 0x6c297c, see the header) ---- */
#define INTER_MGR  0x1889ec0u   /* interaction manager (em092_gong.c): records at +0x24, 128 x 0x80 B */
#define REC_N      128
#define REC_FLAGS  0x70u        /* u8: bit 1 in use (0x31b050), bit 4 = skipped by the hunter's search (0x319244) */
#define REC_OFF    4u

static struct { uint32_t run, bits; uint8_t off[REC_N], seen[REC_N]; uint32_t logs; } s_st;

/* 0x6c3000(stage, station, flag): flag 0 sets, 1 clears the station's bits of sStage+0x1c (255: tilt, not ported) */
void dah_station_set(uint32_t station, uint32_t flag)
{
    static const uint8_t k_bits[7] = {0, 0x04, 0x30, 0x02, 0x28, 0, 0x80};
    uint32_t b = station < 7 ? k_bits[station] : 0u;
    uint32_t was = s_st.bits;
    s_st.bits = flag == 1 ? s_st.bits & ~b : s_st.bits | b;
    if (s_st.bits != was && ++s_st.logs <= 60)
        logf("dahport: station %u %s by a rock: bits %x -> %x", station, flag == 1 ? "released" : "blocked", was,
             s_st.bits);
}

/* 0x6c297c's per-SIS-id rule (branch with bit 0x800 clear, tilt bit 0x40 left out) */
static int station_off(uint32_t id)
{
    static const uint8_t k_mask[7] = {0, 0x04, 0x10, 0x02, 0x08, 0x20, 0x80};
    return id < 7 && (s_st.bits & k_mask[id]);
}

/* the ship's SIS points (4U m06a01d / m06a02d -info): id, GU interaction kind (0x31aee8's table), x, z */
static const struct { uint8_t id, kind; float x, z; } k_station[] = {
    {1, 8, 280.0f, -124.0f}, {3, 8, -280.0f, -137.0f}, {2, 10, 257.0f, 415.0f}, {4, 10, -257.0f, 415.0f},
    {5, 11, 0.0f, 550.0f}, {6, 11, 0.0f, -1422.0f},
    {1, 8, 10241.0f, -124.0f}, {3, 8, 9675.0f, -124.0f}, {4, 10, 9701.0f, 415.0f}, {5, 11, 9958.0f, 550.0f},
};

/* every frame on the desert (em092_gong.c dah_gong_tick, every machine): the stations' records follow the bits */
void dah_station_tick(void)
{
    uint32_t r = port_quest_run();
    if (r != s_st.run) {                     /* a new quest: the records are new, no rock lies anywhere */
        s_st.run = r; s_st.bits = 0; s_st.logs = 0;
        for (int i = 0; i < REC_N; i++) s_st.off[i] = s_st.seen[i] = 0;
    }
    uint8_t *im = *(uint8_t **)MAIN(INTER_MGR);
    uint8_t *recs = im ? FIELD(uint8_t *, im, 0x24) : 0;
    if (!recs) return;
    for (int i = 0; i < REC_N; i++) {
        uint8_t *rec = recs + 0x80 * i;
        if (!(FIELD(uint8_t, rec, REC_FLAGS) & 1u)) { s_st.off[i] = 0; continue; }
        uint32_t kind = FIELD(uint32_t, rec, 0x64);
        float x = FIELD(float, rec, 4), z = FIELD(float, rec, 0xc);
        int id = -1;
        for (unsigned k = 0; k < sizeof k_station / sizeof k_station[0]; k++)
            if (k_station[k].kind == kind && x - k_station[k].x < 1.0f && k_station[k].x - x < 1.0f &&
                z - k_station[k].z < 1.0f && k_station[k].z - z < 1.0f) { id = k_station[k].id; break; }
        if (id < 0) { s_st.off[i] = 0; continue; }
        if (!s_st.seen[i]) {
            s_st.seen[i] = 1;
            logf("dahport: station SIS id %d = interaction record %d (kind %u, area %u) at %d %d", id, i, kind,
                 FIELD(uint8_t, rec, 0x55), (int32_t)x, (int32_t)z);
        }
        uint8_t off = (uint8_t)station_off((uint32_t)id);
        if (off) FIELD(uint8_t, rec, REC_FLAGS) |= REC_OFF;
        else if (s_st.off[i]) FIELD(uint8_t, rec, REC_FLAGS) &= (uint8_t)~REC_OFF;
        if (off != s_st.off[i] && ++s_st.logs <= 60)
            logf("dahport: station SIS id %d (kind %u) at %d %d: prompt %s (bits %x)", id, kind, (int32_t)x, (int32_t)z,
                 off ? "OFF" : "on again", s_st.bits);
        s_st.off[i] = off;
    }
}

/* ---- state 2: landed (0xc741b8..0xc7421c) ---- */
static void landed_step(void *self)
{
    static uint32_t s_t, s_d;
    float hp[3];
    if (++s_t % 60 == 0 && s_d < 20 && shell_listener_pos(hp)) {   /* solid: never much under ~200 + his radius */
        const float *p = VEC(self, SH_POS);
        float dx = hp[0] - p[0], dz = hp[2] - p[2];
        s_d++;
        logf("dahport: rock20 %u landed: hurt %u, hunter %d units from the rock", FIELD(uint32_t, self, R_SERIAL),
             FIELD(uint8_t, self, HURT_ON), (int)fsqrt(dx * dx + dz * dz));
    }
    if (FIELD(uint8_t, self, R_STATION) != 255) dah_station_set(FIELD(uint8_t, self, R_STATION), 0);
    if (dah_ship_moving()) {                   /* 0x6c6e0c(stage, 2) != 0: the deck moves -> HP 0 (test 4: ported) */
        static uint32_t s_n;
        if (FIELD(int32_t, self, R_HP) > 0 && ++s_n <= 20)
            logf("dahport: rock20 %u on a moving deck -> HP 0 (4U 0x6c6e0c / 0x1cf538)", FIELD(uint32_t, self, R_SERIAL));
        FIELD(int32_t, self, R_HP) = 0;
    }
    if (questRank(QUEST) >= 5 && FIELD(uint8_t, self, SH_AREA) == 2 && shell_timer(self, &FIELD(float, self, R_DUR)))
        FIELD(int32_t, self, R_HP) = 0;
}

static void s020_kill(void *self)
{
    model_kill(self);                                                  /* 4U +0x3c 8: it dies with the shell */
    if (FIELD(uint8_t, self, R_STATION) != 255 && !FIELD(uint8_t, self, R_DYING))
        dah_station_set(FIELD(uint8_t, self, R_STATION), 1);
    void *e = FIELD(void *, self, R_EFX);
    if (e && !efx_alive(e)) FIELD(void *, self, R_EFX) = e = 0;
    if (!e) { FIELD(uint8_t, self, R_DYING) = 0; shellKill(self); return; }
    if (FIELD(uint8_t, self, R_DYING)) return;
    FIELD(uint8_t, self, R_DYING) = 1;
    FIELD(uint8_t, self, R_STATE) = 2;
    FIELD(float, self, R_DIE_T) = 0.0f;
    shell_slots_off(self);
    efx_finish(e);
}

static void s020_dying(void *self)
{
    void *e = FIELD(void *, self, R_EFX);
    float *t = &FIELD(float, self, R_DIE_T);
    *t += shell_dt(self);
    if (efx_alive(e) && *t >= EFX_DIE_MAX && *t < EFX_DIE_MAX + 1000.0f) {
        efx_kill(e);
        *t = EFX_DIE_MAX + 1000.0f;
        return;
    }
    if (efx_alive(e) && *t < EFX_DIE_MAX + 1000.0f + 30.0f) return;
    FIELD(void *, self, R_EFX) = 0;
    FIELD(uint8_t, self, R_DYING) = 0;
    shellKill(self);
}

static void s020_end(void *self, const char *why)
{
    static uint32_t s_n;
    if (++s_n <= 40) logf("dahport: rock20 %u end (mode %u): %s", FIELD(uint32_t, self, R_SERIAL),
                          FIELD(uint8_t, self, R_MODE), why);
    FIELD(uint8_t, self, R_STATE) = 2;
    VCALL0(self, SLOT_KILL);
}

/* one 4U slot-23 frame (0xc73808); the tail 0xc74220 */
static void s020_frame(void *self, void *owner)
{
    if (!owner || FIELD(uint8_t, owner, EN_AREA_B) != FIELD(uint8_t, self, SH_AREA)) {
        s020_end(self, owner ? "owner left the area" : "owner gone");
        return;
    }
    switch (FIELD(uint8_t, self, R_MODE)) {
    case 0: back_step(self, owner); break;
    case 1: fly_step(self, owner); break;
    case 2: landed_step(self); break;
    default: break;
    }
    if (FIELD(uint8_t, self, HURT_HIT) != 255) {                      /* 0xc74220: a hit on the hurt volume */
        int32_t dmg = FIELD(int16_t, self, HURT_DMG);
        FIELD(int32_t, self, R_HP) -= dmg;
        FIELD(int16_t, self, HURT_DMG) = 0;
        static uint32_t s_h;
        if (++s_h <= 60)                       /* 0 too: whether GU's hunter attacks carry an object damage (+0x38) */
            logf("dahport: rock20 %u hit by %u in area %u: damage %d -> HP %d (mode %u)", FIELD(uint32_t, self, R_SERIAL),
                 FIELD(uint8_t, self, HURT_HIT), FIELD(uint8_t, self, HURT_AREA), dmg, FIELD(int32_t, self, R_HP),
                 FIELD(uint8_t, self, R_MODE));
    }
    if (FIELD(int32_t, self, R_HP) > 0) return;
    /* broken: hurt volume off (+0x205 = 0), +0xf1 = 2, effect em046_012 at the position, yaw turn; sound 208 */
    FIELD(uint8_t, self, HURT_ON) = 0;
    const float *pos = VEC(self, SH_POS);
    float rot[3] = {0.0f, (float)FIELD(uint32_t, self, SH_ANGLES + 4) * 6.28318531f * (1.0f / 65536.0f), 0.0f};
    efx_world(owner, DAH_EFX_ROCK_BREAK, pos, rot);
    shell_snd_obj(owner, DAH_SND_ROCK_CRUSH, self, FIELD(uint8_t, self, SH_AREA));
    s020_end(self, "HP 0: broken");
}

static int s020_setup(void *self, void *param)
{
    if (shellSetup(self, param) != 1) return 0;
    void *owner = FIELD(void *, param, 0xc);
    uint8_t *rec = FIELD(uint8_t *, owner, EN_RECORD);
    FIELD(uint8_t, self, SH_AREA) = FIELD(uint8_t, owner, EN_AREA_B);
    FIELD(uint32_t, self, SH_ANGLES) = FIELD(uint32_t, rec, REC_ANGLES) & 0xffff;   /* W+0x1a8 */
    FIELD(uint32_t, self, SH_ANGLES + 4) = YAW(owner) & 0xffff;                     /* W+0x1ac */
    float *p = VEC(self, SH_POS), *q = VEC(self, SH_POS2), *pr = VEC(self, R_PREV);
    for (int i = 0; i < 3; i++) p[i] = q[i] = pr[i] = POS(owner)[i];   /* placed on the joint by the first frame */
    FIELD(uint8_t, self, R_STATE) = 1;
    FIELD(uint8_t *, self, R_MODEL) = model_make();                    /* 0xc0a360 {55, 0} on the shell */
    if (!FIELD(uint8_t *, self, R_MODEL))
        once(owner, 32, "uShell020 init: em046_missle model not loaded (hash) or no model memory: the rock is not drawn",
             MISSLE_HASH, 0);
    FIELD(uint8_t, self, R_ARMED) = (uint8_t)shell_arm(&dah_shells, self, DAH_HDS_U020_1, 31, 2, 0xffff);
    hurtSetup(self, BDD_INIT, 0);                                      /* 0xbdc1f8(+0x200, 0x102c52c, 2, this, 0) */
    hurt_area(self);
    if (!FIELD(uint8_t, self, HURT_ON))
        once(owner, 64, "uShell020 init: hurt volume not set up (def bodydata 0 missing?): hunters cannot break it", 0, 0);
    FIELD(uint8_t, self, R_MODE) = 0;
    FIELD(float, self, R_T) = 0.0f;
    shell_snd_obj(owner, DAH_SND_RELOAD, self, FIELD(uint8_t, self, SH_AREA));
    static uint32_t s_n;
    if (++s_n <= 20)
        logf("dahport: rock20 %u kind %u joint %u duration %d area %u hit %u model %x hurt %u area %u", FIELD(uint32_t, self,
             R_SERIAL), FIELD(uint8_t, self, R_KIND), FIELD(uint32_t, self, R_JOINT), (int32_t)FIELD(float, self, R_DUR),
             FIELD(uint8_t, self, SH_AREA), FIELD(uint8_t, self, R_ARMED), (uint32_t)FIELD(uint8_t *, self, R_MODEL),
             FIELD(uint8_t, self, HURT_ON), FIELD(uint8_t, self, HURT_AREA));
    s020_frame(self, owner);                                           /* the init's tail call of slot 23 */
    if (FIELD(uint8_t, self, R_STATE) == 1) model_pose(self);
    return 1;
}

static void s020_move(void *self)
{
    if (FIELD(void *, self, R_EFX) && !efx_alive(FIELD(void *, self, R_EFX))) FIELD(void *, self, R_EFX) = 0;
    shellMove(self);
    if (FIELD(uint8_t, self, R_DYING)) { s020_dying(self); return; }
    if (!shell_live(self) || FIELD(uint8_t, self, R_STATE) != 1) return;
    s020_frame(self, dah_shell_tracked_owner(self));
    if (FIELD(uint8_t, self, R_STATE) == 1) model_pose(self);
}

static void *s020_new(MtDTI *dti) { (void)dti; return shell_new(&s_cls); }
static MtDTI *s020_dti(void *self) { (void)self; return &s_cls.dti; }
static void s020_delete(void *self)
{
    model_kill(self);
    efx_kill(FIELD(void *, self, R_EFX));
    FIELD(void *, self, R_EFX) = 0;
    FIELD(uint32_t, self, R_MAGIC) = 0;
    dah_shell_untrack(self);
    shell_free(&s_cls, self);
}

void *dah_s020_post(void *owner, uint32_t kind, uint32_t joint, const float *a, const float *b, float dur)
{
    static uint32_t s_n;
    if (kind != 0 || !owner || !a || !b) {
        if (++s_n <= 10) logf("dahport: rock20 kind %u (A %x B %x): only kind 0 is Dah'ren's, dropped", kind,
                              (uint32_t)a, (uint32_t)b);
        return 0;
    }
    if (!s_cls.registered)
        shell_register(&s_cls, &dah_shells, "uShellDah020", R_SIZE, s020_new, s020_delete, s020_dti, s020_move,
                       s020_setup, s020_kill);
    void *param = shell_param(&dah_shells, owner, "rock20");
    if (!param) return 0;
    void *shell = shell_new(&s_cls);
    if (!shell) { shell_param_free(param); return 0; }
    FIELD(uint32_t, shell, R_MAGIC) = S20_MAGIC;
    FIELD(uint8_t, shell, R_KIND) = (uint8_t)kind;
    FIELD(uint32_t, shell, R_JOINT) = joint & 0xffff;                  /* u16 +0x290 */
    for (int i = 0; i < 3; i++) {
        FIELD(float, shell, R_A + 4 * i) = a[i];
        FIELD(float, shell, R_B + 4 * i) = b[i];
    }
    FIELD(float, shell, R_DUR) = dur;
    FIELD(uint8_t, shell, R_STATION) = 255;
    FIELD(uint8_t, shell, R_FLAG) = 0;
    FIELD(float, shell, R_NEXT) = 0.0f;
    FIELD(uint8_t, shell, R_CYCLE) = 0;
    FIELD(int32_t, shell, R_HP) = 500;
    FIELD(uint32_t, shell, R_SERIAL) = ++s_serial;
    dah_shell_track(shell, owner);
    void *sh = shell_start(&dah_shells, shell, param, "rock20");
    if (!sh) dah_shell_untrack(shell);
    return sh;
}

/* ---- accessors ---- */
uint32_t dah_shell20_state(void *sh)
{
    return is_s20(sh) ? FIELD(uint8_t, sh, R_MODE) : 0;
}

void dah_shell20_break(void *sh)
{
    if (is_s20(sh) && FIELD(uint8_t, sh, R_MODE) == 0) FIELD(int32_t, sh, R_HP) = 0;
}

void dah_shell20_launch(void *sh, const float *target, const float *vel, const float *acc, uint32_t station,
                        uint32_t flag)
{
    static uint32_t s_n;
    if (!is_s20(sh) || !target || !vel || !acc || FIELD(uint8_t, sh, R_STATE) != 1) {
        if (++s_n <= 10) logf("dahport: rock20 launch on %x refused (not a live rock20 or no vectors)", (uint32_t)sh);
        return;
    }
    FIELD(uint8_t, sh, R_MODE) = 1;
    for (int i = 0; i < 3; i++) {
        FIELD(float, sh, R_B + 4 * i) = target[i];
        FIELD(float, sh, R_VEL + 4 * i) = vel[i];
        FIELD(float, sh, R_ACC + 4 * i) = acc[i];
    }
    FIELD(uint8_t, sh, R_STATION) = (uint8_t)station;
    FIELD(uint8_t, sh, R_FLAG) = (uint8_t)flag;
    FIELD(uint8_t, sh, R_ARMED) = (uint8_t)shell_arm(&dah_shells, sh, DAH_HDS_U020_0, 31, 2, 0xffff);
    /* 0xc74460: hurt record +0x23c = 0x102c584, +0x236 |= 1 (GU's set-up also clears +0x30 / +0x34 / +0x38: kept) */
    float ht = FIELD(float, sh, HURT_T);
    int16_t hd = FIELD(int16_t, sh, HURT_DMG), h38 = FIELD(int16_t, sh, HURT_38);
    uint8_t hon = FIELD(uint8_t, sh, HURT_ON);
    hurtSetup(sh, BDD_LAUNCH, FIELD(uint8_t, sh, HURT_FLAG) | 1u);
    hurt_area(sh);
    FIELD(float, sh, HURT_T) = ht;
    FIELD(int16_t, sh, HURT_DMG) = hd;
    FIELD(int16_t, sh, HURT_38) = h38;
    if (!hon) FIELD(uint8_t, sh, HURT_ON) = 0;                         /* 4U swaps the record only */
    if (flag & 0xff) {
        FIELD(int32_t, sh, R_HP) = 100;
        FIELD(float, sh, R_DUR) = 900.0f;
    } else {
        FIELD(int32_t, sh, R_HP) = 200;
        if (questRank(QUEST) >= 5 && FIELD(uint8_t, sh, SH_AREA) == 2) FIELD(float, sh, R_DUR) = 2400.0f;
    }
    if (++s_n <= 40)
        logf("dahport: rock20 %u launch to %d %d %d v %d %d %d (x100) station %u flag %u hit %u",
             FIELD(uint32_t, sh, R_SERIAL), (int32_t)target[0], (int32_t)target[1], (int32_t)target[2],
             (int32_t)(vel[0] * 100.0f), (int32_t)(vel[1] * 100.0f), (int32_t)(vel[2] * 100.0f), station & 0xff,
             flag & 0xff, FIELD(uint8_t, sh, R_ARMED));
}
