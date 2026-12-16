/* em092_shell016.c: Dah'ren's 7.21 capsules, 4U uShell016 subtypes 5 / 6 (factory case 16 via 0x6620c4; 704 B,
 * vtable 0xe6d98c: ctor 0xc6f900, slot 22 init 0xc69ddc, slot 23 per frame 0xc6ac64; the class of Dalamadur's beam,
 * dala_shell016.c). Posted by 7.21: 0x82e4d0 sub 5 {joint 101, offset (0, -300, 350)} length 15000, 0x82e508 sub 6
 * {joint 101, offset (0, 0, 600)} length 0. C = read in 4U code, S = strong, G = guess.
 *
 * Ctor 0xc6f900, default case for 5 / 6 (C): x angle +0x290 = spawn +0x1a + owner W+0x1a8, y +0x294 = owner W+0x1ac +
 * spawn +0x1c, +0x298 = 0, life +316 = -1, owner motion at spawn +0x2a0 (u16, 0x90f994), position = the spawn offset,
 * group +0x2ac, joint +0x2a4, +0x2a8 = the stack float, offset +0x270, length +0x29c, +0x280 = the stack vector if
 * any (5 / 6 never read it), byte +0xf3 = spawn +0x18.
 * Init 0xc69ddc (C): life +0x13c = 0x102bbbc[sub] = 225 (5) / 100 (6); sub 5 (case 0xc6a628) posts two uEffect002
 * 0xc0b470(mgr, 26 / 32, area, this, ...) (NOT PORTED: OPEN below); sub 6 none; arm 0x9ab120(records 0x102b3d0,
 * volumes 0x102b370, record 0x102bad8[sub] = 5 / 6, 31, 2): window 0 .. 99; group -> +0x19c; +688 = 600; frame in the
 * same tick (0xc6ac20).
 * Frame 0xc6ac64 (C): owner gone (0x917620) -> slots off, +0xf1 = 2. Sub 5 (0xc6b338): +448 = 100; second point
 * +0x120 = joint matrix (0x930894) * offset (w divide as 4U); point +0x100 = owner W+0x198 + rotY(+0x294) rotX(+0x290)
 * (0, 0, length) (0xaad560 / 0xaad5b0). Sub 6 (0xc6b494): +448 = 100; point = second point = joint matrix * offset.
 * Tail 0xc6e8d4 (C): sound 0xc6e9b4: sub 5 (0xc6ecbc): once (+688 > 0 -> 0): 213 em046_se_fire at the capsule point
 * nearest the listener (0xbdf918 / 0x1dfddc), area, -2; sub 6: none. Life -= owner motion step (0x94460c, r8 = 0 for
 * 5 / 6); the owner's motion != the spawn motion or life <= 0 -> +0xf1 = 2; angles from the segment (0x568c8c).
 * Sub 5's uEffect002 26 / 32 (0xc6a660 / 0xc6a67c: 0xc0b470(mgr, id, area +0x130, this, [sp] &(0, 0, 0, 0), -1,
 * s0 scale 1.0), C): the id table 0xfd0b94 is {u8 group, u8 element} per id (28 -> (0, 2) = cm000_002 as Dalamadur's,
 * 27 -> (55, 1) = em046_001 as 7.21's): 26 -> (55, 0), 32 -> (55, 2); group 55's list (0xef895c[55] = 0xef6e80) names
 * element 0 em046_000 and 2 em046_002: em046's own files (C). Placement: uEffect002's shell branch 0x1b5ba0 puts the
 * effect at the capsule start (+0x120) with the start -> point pitch / yaw every frame; its only id tests are 54 / 50
 * (pitch + 40 / + 35, C), so 26 / 32 get the bare segment angles (S: the same uShell016 class as Gogmazios' beam). It
 * finishes when the shell is gone (0x1b4074, Gogmazios' notes). Port: PEL world records DAH_EFX_JET_A / _B (tools/
 * build_em092_arc.py CODE_FX) posted on the first frame (after the capsule is placed), moved every frame with GU's
 * live-effect setters (GU's own beam 0x10ab3d8, Gogmazios em089_efx.c), finished at the shell's end. S: scale 1.0 as
 * requested (no monster model scale: efx_world). */
#include "em092_shell.h"

typedef void (*joint_mtx_t)(void *unit, uint32_t joint, float *out);
#define jointMtx       FN(joint_mtx_t, 0xc1660)     /* = 4U 0x930894: float[16], rows x, y, z, position */
typedef void (*shell_fn_t)(void *self);
#define shellMove      FN(shell_fn_t, 0x4a2304)
#define shellKill      FN(shell_fn_t, 0x4a247c)
typedef int (*shell_setup_t)(void *self, void *param);
#define shellSetup     FN(shell_setup_t, 0x43b4bc)
#define SLOT_KILL      16

#define S_SUB     (SHELL_FIELDS + 0x00)   /* u8 [+0xfd] */
#define S_STATE   (SHELL_FIELDS + 0x01)   /* u8 0 new, 1 active, 2 done [+0xf1] */
#define S_ARMED   (SHELL_FIELDS + 0x02)
#define S_B18     (SHELL_FIELDS + 0x03)   /* u8 [+0xf3] */
#define S_JOINT   (SHELL_FIELDS + 0x04)   /* u32 [+0x2a4] */
#define S_OFF     (SHELL_FIELDS + 0x08)   /* float[3] [+0x270] */
#define S_LEN     (SHELL_FIELDS + 0x14)   /* float [+0x29c] */
#define S_XANG    (SHELL_FIELDS + 0x18)   /* u32 [+0x290] */
#define S_YANG    (SHELL_FIELDS + 0x1c)   /* u32 [+0x294] */
#define S_LIFE    (SHELL_FIELDS + 0x20)   /* float [+0x13c] */
#define S_MOTION  (SHELL_FIELDS + 0x24)   /* u16 owner motion at spawn [+0x2a0] */
#define S_SERIAL  (SHELL_FIELDS + 0x28)
#define S_SND_T   (SHELL_FIELDS + 0x2c)   /* float [+688] */
#define S_GROUP   (SHELL_FIELDS + 0x30)   /* u32 [+0x2ac] */
#define S_F2A8    (SHELL_FIELDS + 0x34)   /* float [+0x2a8] (kept, 5 / 6 never read it) */
#define S_EFX     (SHELL_FIELDS + 0x38)   /* void *[2]: uEffect002 26 / 32 (sub 5) */
#define SHELL_SIZE (SHELL_FIELDS + 0x40)

/* live effect transform (GU beam update 0x10ab3d8 = 4U 0x1b5ba0, Gogmazios em089_efx.c, C there) */
#define efx_set_pos  FN(void (*)(void *, const float *, int32_t), 0x32a45c)
#define efx_set_rot  FN(void (*)(void *, const float *), 0x8a7dc4)
#define EFX_XF       0x150

#define VEC(p, off) (&FIELD(float, p, off))

static shcls_t s_cls;
static uint32_t s_serial;

static uint32_t rad_ang(float r) { return (uint32_t)(int32_t)(r * (65536.0f / 6.28318531f)) & 0xffff; }
static float ang_rad(uint32_t a) { return (float)(a & 0xffff) * (6.28318531f / 65536.0f); }   /* uxth (0xaad570) */
static float fsqrt(float x)
{
    float r;
    __asm__("vsqrt.f32 %0, %1" : "=t"(r) : "t"(x));
    return r;
}

/* m * (v, 1) with 4U's w divide (0xc6b350..0xc6b410) */
static void mtx_point(const float *m, const float *v, float *out)
{
    float w = v[0] * m[3] + v[1] * m[7] + v[2] * m[11] + m[15];
    float k = w == 0.0f ? 0.0f : 1.0f / w;
    for (int i = 0; i < 3; i++) out[i] = (v[0] * m[i] + v[1] * m[4 + i] + v[2] * m[8 + i] + m[12 + i]) * k;
}

static void s016_place(void *self, void *owner)
{
    float m[16], *p = VEC(self, SH_POS), *q = VEC(self, SH_POS2);
    FIELD(float, self, SH_ATK0 + ATK_TIME) = 100.0f;                       /* +448 = 100 */
    jointMtx(owner, FIELD(uint32_t, self, S_JOINT), m);
    if (FIELD(uint8_t, self, S_SUB) == 5) {
        mtx_point(m, VEC(self, S_OFF), q);                                  /* +0x120 */
        float v[3] = {0.0f, 0.0f, FIELD(float, self, S_LEN)};
        float r = ang_rad(FIELD(uint32_t, self, S_XANG)), s = sinf_gu(r), c = cosf_gu(r);   /* 0xaad560 */
        float y = c * v[1] - s * v[2], z = s * v[1] + c * v[2];
        v[1] = y; v[2] = z;
        r = ang_rad(FIELD(uint32_t, self, S_YANG)); s = sinf_gu(r); c = cosf_gu(r);         /* 0xaad5b0 */
        float x = c * v[0] + s * v[2];
        z = c * v[2] - s * v[0];
        v[0] = x; v[2] = z;
        for (int i = 0; i < 3; i++) p[i] = POS(owner)[i] + v[i];           /* owner W+408 + v */
    } else {
        mtx_point(m, VEC(self, S_OFF), p);                                  /* +0x100 */
        for (int i = 0; i < 3; i++) q[i] = p[i];                            /* +0x120 = +0x100 */
    }
}

/* 0xc6ecbc (sub 5 only): 213 once, at the capsule point nearest the listener */
static void s016_sound(void *self, void *owner)
{
    if (FIELD(uint8_t, self, S_SUB) != 5) return;
    float *t = &FIELD(float, self, S_SND_T);
    if (!(*t > 0.0f)) return;
    *t = 0.0f;
    const float *p = VEC(self, SH_POS), *q = VEC(self, SH_POS2);
    float d[3] = {q[0] - p[0], q[1] - p[1], q[2] - p[2]}, l[4], k = 0.0f, pt[3] = {p[0], p[1], p[2]};
    if (shell_listener_pos(l)) {
        float dd = d[0] * d[0] + d[1] * d[1] + d[2] * d[2];
        if (dd > 0.0f) k = ((l[0] - p[0]) * d[0] + (l[1] - p[1]) * d[1] + (l[2] - p[2]) * d[2]) / dd;
        if (k < 0.0f) k = 0.0f;
        if (k > 1.0f) k = 1.0f;
        for (int i = 0; i < 3; i++) pt[i] = p[i] + k * d[i];
    }
    shell_snd_pos(owner, DAH_SND_FIRE, pt, FIELD(uint8_t, self, SH_AREA));
}

/* uEffect002 26 / 32 (sub 5): post on the first frame, then follow the capsule start with the segment angles */
static void s016_jet(void *self, void *owner, int first)
{
    if (FIELD(uint8_t, self, S_SUB) != 5) return;
    const float *p = VEC(self, SH_POS), *q = VEC(self, SH_POS2);
    float dx = p[0] - q[0], dy = p[1] - q[1], dz = p[2] - q[2];
    float pos[4] = {q[0], q[1], q[2], 0.0f};
    float rot[4] = {atan2f_gu(-dy, fsqrt(dx * dx + dz * dz)), atan2f_gu(dx, dz), 0.0f, 0.0f};
    void **e = &FIELD(void *, self, S_EFX);
    if (first) {
        e[0] = efx_world(owner, DAH_EFX_JET_A, pos, rot);
        e[1] = efx_world(owner, DAH_EFX_JET_B, pos, rot);
        static uint32_t s_n;
        if (++s_n <= 10) logf("dahport: capsule %u: uEffect002 26 / 32 (em046_000 / _002) -> %x %x",
                              FIELD(uint32_t, self, S_SERIAL), (uint32_t)e[0], (uint32_t)e[1]);
        return;
    }
    for (int k = 0; k < 2; k++) {
        if (!e[k]) continue;
        if (!efx_alive(e[k])) { e[k] = 0; continue; }
        efx_set_pos(e[k], pos, 0);
        void *xf = FIELD(void *, e[k], EFX_XF);
        if (xf) efx_set_rot(xf, rot);
    }
}

/* 0x1b4074: the effects finish when the shell is gone */
static void s016_jet_end(void *self)
{
    void **e = &FIELD(void *, self, S_EFX);
    for (int k = 0; k < 2; k++) {
        if (e[k] && efx_alive(e[k])) efx_finish(e[k]);
        e[k] = 0;
    }
}

static void s016_end(void *self, const char *why)
{
    static uint32_t s_n;
    s016_jet_end(self);
    if (++s_n <= 30) logf("dahport: capsule %u (sub %u) end: %s", FIELD(uint32_t, self, S_SERIAL),
                          FIELD(uint8_t, self, S_SUB), why);
    FIELD(uint8_t, self, S_STATE) = 2;
    VCALL0(self, SLOT_KILL);
}

/* one 4U slot-23 frame after the owner test (the sub case + the tail 0xc6e8d4) */
static void s016_frame(void *self, void *owner)
{
    s016_place(self, owner);
    s016_jet(self, owner, FIELD(float, self, S_SND_T) > 0.0f);   /* +688 > 0 only on the first frame (the sound) */
    s016_sound(self, owner);
    float *life = &FIELD(float, self, S_LIFE);
    *life -= shell_owner_step(owner);                                       /* 0x94460c */
    if (*life < 0.0f) *life = 0.0f;
    int end = curMotion(owner) != FIELD(uint16_t, self, S_MOTION) || !(*life > 0.0f);
    const float *p = VEC(self, SH_POS), *q = VEC(self, SH_POS2);
    float dx = p[0] - q[0], dy = p[1] - q[1], dz = p[2] - q[2];
    FIELD(uint32_t, self, SH_ANGLES + 4) = rad_ang(atan2f_gu(dx, dz));
    FIELD(uint32_t, self, SH_ANGLES) = rad_ang(atan2f_gu(-dy, fsqrt(dx * dx + dz * dz)));
    FIELD(uint32_t, self, SH_ANGLES + 8) = 0;
    if (end) s016_end(self, *life > 0.0f ? "owner motion changed" : "life out");
}

static int s016_setup(void *self, void *param)
{
    if (shellSetup(self, param) != 1) return 0;
    void *owner = FIELD(void *, param, 0xc);
    FIELD(uint8_t, self, SH_AREA) = FIELD(uint8_t, owner, EN_AREA_B);
    float *p = VEC(self, SH_POS), *q = VEC(self, SH_POS2), *o = VEC(self, S_OFF);
    for (int i = 0; i < 3; i++) p[i] = q[i] = o[i];                         /* ctor: position = the offset */
    uint32_t sub = FIELD(uint8_t, self, S_SUB);
    FIELD(float, self, S_LIFE) = sub == 5 ? 225.0f : 100.0f;                /* 0x102bbbc[5 / 6] */
    FIELD(void *, self, S_EFX) = FIELD(void *, self, S_EFX + 4) = 0;       /* uEffect002 26 / 32: first frame */
    FIELD(uint8_t, self, S_ARMED) = (uint8_t)shell_arm(&dah_shells, self, sub == 5 ? DAH_HDS_U016_5 : DAH_HDS_U016_6,
                                                       31, 2, FIELD(uint32_t, self, S_GROUP));
    FIELD(float, self, S_SND_T) = 600.0f;                                   /* +688 = 600 */
    FIELD(uint8_t, self, S_STATE) = 1;
    static uint32_t s_n;
    if (++s_n <= 30)
        logf("dahport: capsule %u sub %u joint %u length %d angles %x %x life %d area %u hit %u",
             FIELD(uint32_t, self, S_SERIAL), sub, FIELD(uint32_t, self, S_JOINT), (int32_t)FIELD(float, self, S_LEN),
             FIELD(uint32_t, self, S_XANG) & 0xffff, FIELD(uint32_t, self, S_YANG) & 0xffff,
             (int32_t)FIELD(float, self, S_LIFE), FIELD(uint8_t, self, SH_AREA), FIELD(uint8_t, self, S_ARMED));
    s016_frame(self, owner);                                                /* the init's tail call of slot 23 */
    return 1;
}

static void s016_move(void *self)
{
    /* 0.2.18: the two jet handles are polled every frame before anything else (the base move may end the shell, and
     * s016_delete finishes them later): GU's EmBase rule (C), against Oroshi Kirin's crash in 0x32a400 */
    void **e = &FIELD(void *, self, S_EFX);
    for (int k = 0; k < 2; k++) if (e[k] && !efx_alive(e[k])) e[k] = 0;
    shellMove(self);
    if (!shell_live(self) || FIELD(uint8_t, self, S_STATE) != 1) return;
    void *owner = dah_shell_tracked_owner(self);
    if (!owner) { shell_slots_off(self); s016_end(self, "owner gone"); return; }   /* 0xc6aca4 */
    s016_frame(self, owner);
}

static void *s016_new(MtDTI *dti) { (void)dti; return shell_new(&s_cls); }
static MtDTI *s016_dti(void *self) { (void)self; return &s_cls.dti; }
static void s016_delete(void *self)
{
    s016_jet_end(self);                           /* deleted without our end (area / quest teardown) */
    dah_shell_untrack(self);
    shell_free(&s_cls, self);
}

void *dah_s016_post(void *owner, const dah_spawn016 *sp, uint32_t sub, uint32_t group, float f2a8, float len,
                    const float *v280)
{
    static uint32_t s_n;
    (void)v280;                                   /* +0x280: subs 5 / 6 never read it (C) */
    if ((sub != 5 && sub != 6) || !owner || !sp) {
        if (++s_n <= 10) logf("dahport: capsule sub %u (spawn %x): only subs 5 / 6 are Dah'ren's, dropped", sub,
                              (uint32_t)sp);
        return 0;
    }
    if (!s_cls.registered)
        shell_register(&s_cls, &dah_shells, "uShellDah016", SHELL_SIZE, s016_new, s016_delete, s016_dti, s016_move,
                       s016_setup, 0);
    void *param = shell_param(&dah_shells, owner, "capsule");
    if (!param) return 0;
    void *shell = shell_new(&s_cls);
    if (!shell) { shell_param_free(param); return 0; }
    uint8_t *rec = FIELD(uint8_t *, owner, EN_RECORD);
    FIELD(uint8_t, shell, S_SUB) = (uint8_t)sub;
    FIELD(uint8_t, shell, S_B18) = sp->b18;
    FIELD(uint32_t, shell, S_JOINT) = sp->joint;
    for (int i = 0; i < 3; i++) FIELD(float, shell, S_OFF + 4 * i) = sp->off[i];
    FIELD(float, shell, S_LEN) = len;
    FIELD(uint32_t, shell, S_XANG) = sp->xang + FIELD(uint32_t, rec, REC_ANGLES);   /* + W+0x1a8 */
    FIELD(uint32_t, shell, S_YANG) = YAW(owner) + sp->yang;                        /* W+0x1ac + */
    FIELD(uint16_t, shell, S_MOTION) = (uint16_t)curMotion(owner);
    FIELD(uint32_t, shell, S_GROUP) = group;
    FIELD(float, shell, S_F2A8) = f2a8;
    FIELD(uint32_t, shell, S_SERIAL) = ++s_serial;
    dah_shell_track(shell, owner);
    void *sh = shell_start(&dah_shells, shell, param, "capsule");
    if (!sh) dah_shell_untrack(shell);
    return sh;
}
