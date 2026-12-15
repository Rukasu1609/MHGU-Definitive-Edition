/* em092_shell012.c: Dah'ren's thrown rocks, 4U uShell012 subtype 2 (factory case 12 via 0x661f6c; class vtable
 * 0xe6d7cc, ctor 0xc636d8, init 0xc61058, per frame 0xc61b80: the class Red Khezu's balls (em003_01_shots.c) and
 * G Crimson's fireballs use, here its subtype 2). Posted by 7.8 (three rocks, 0x82d35c / 0x82d440 / 0x82d524),
 * 0x8317e4 and 0x8348dc. C = read in 4U code, S = strong, G = guess.
 *
 * Ctor 0xc636d8 (C): +0xfd sub; owner (0x9ab158, +0x134); area / position = owner W+0x14c / W+0x198; angles +0x110 =
 * owner W+0x1a8, +0x114 = W+0x1ac (case 0xc63ad8); A (+8), velocity B (+0x140), acceleration C (+0x150) stored.
 * Init 0xc61058 (C): effect (55, 5) = em046_005, mask -1 (table 0x1027488[2]), scale 1.0 (0x10292dc), on the shell
 * (eff +0x228 |= 8); case 0xc616c0: position += A; life +0x26c = 300 (0x10291c8[2]); arm 0x9ab120(records 0x1028958,
 * volumes 0x1028904, record 2 (0x10290b0[2]), 31, 2); group != 0xffff -> +0x19c; no init sound (0x1027b00[2] = -1);
 * +0xf1 = 1, and the frame runs in the same tick.
 * Frame 0xc61b80 (C): owner gone (0x917620) -> attack slots off, state 3; life out -> state 2 (sub 2: no impact);
 * else previous = position, window +448 = 100; sub 2's default path 0xc61e60: the attack connected (+0x16e != 255)
 * -> impact kind 2 at the position; else move (0x9ab0a0: pos += v dt + a dt^2 / 2, v += a dt), angles from the
 * velocity (0xc62514), map segment 0x2b96e4(position -> previous, area, mask 48, flags 0x9aad8c) (the r6 == 0 path:
 * no | 128); a hit -> impact kind (bits & 0x22) ? 0 (wall) : 1 (ground) at the hit point.
 * Impact (C): state 2, +0xf2 = 0, position = the point; 0xc62588: life 36, effect (55, 6) = em046_006, mask -1, scale
 * 1.0 at the point (kind 1: turned by the ground normal; kinds 0 / 2: no turn, S); no sound from its tables for sub 2;
 * 0xc62918: no child shell for sub 2; sub 2's case 0xc62054, kind 1 only: area 1 -> info flags (info +8) & 0x800 ?
 * 203 : 202; area 2 -> info byte +0 == 11 ? 203 : 202 (0x312484 at the position). No flight sound (0x10283a0[2]).
 * No fort / ship damage call anywhere in the class (C): the ship takes no damage from these rocks, only 202
 * (iwa_sentai_hit) plays on its surface.
 * GU info layout: words +0 / +8 as 4U's (S: Stygian's ground ray out +3 / +8 match 4U; the normal moved to +0x20, Red
 * Khezu) - logged at each ground hit for the check. */
#include "em092_shell.h"

typedef uint32_t (*map_segment_t)(void *mgr, const float *from, const float *to, uint32_t area, float *out,
                                  void *info, uint32_t mask, uint32_t flags);
#define mapSegment     FN(map_segment_t, 0x1838fc)    /* = 4U 0x2b96e4 */
typedef uint32_t (*shell_flags_t)(void *self);
#define colFlags       FN(shell_flags_t, 0x4a2a8c)    /* = 4U 0x9aad8c */
typedef void (*shell_fn_t)(void *self);
#define shellMove      FN(shell_fn_t, 0x4a2304)       /* base slot 9: owner gone -> kill [4U state 3] */
#define shellKill      FN(shell_fn_t, 0x4a247c)       /* base slot 16 */
typedef int (*shell_setup_t)(void *self, void *param);
#define shellSetup     FN(shell_setup_t, 0x43b4bc)
#define COL_MGR        (*(void **)MAIN(0x21270e0))
#define SLOT_KILL      16
#define ATK_HIT        6         /* attack slot 0 +6: 255 until the attack connects [4U +0x16e] (Tidal / Berserk, C) */
#define HIT_INFO_N     0x20      /* float[3] the hit normal in GU's map info (Red Khezu em003_01_shots.c, S) */
#define ROCK_LIFE      300.0f    /* 0x10291c8[2] */
#define EFX_DIE_MAX    300.0f

#define B_SUB     (SHELL_FIELDS + 0x00)   /* u8 [+0xfd] */
#define B_STATE   (SHELL_FIELDS + 0x01)   /* u8 0 new, 1 flying, 2 done [+0xf1] */
#define B_ARMED   (SHELL_FIELDS + 0x02)
#define B_DYING   (SHELL_FIELDS + 0x03)   /* u8 1 = killed, waiting for the flight effect */
#define B_LIFE    (SHELL_FIELDS + 0x04)   /* float [+0x26c] */
#define B_EFX     (SHELL_FIELDS + 0x08)   /* void * the flight effect */
#define B_SERIAL  (SHELL_FIELDS + 0x0c)
#define B_DIE_T   (SHELL_FIELDS + 0x10)
#define B_A       (SHELL_FIELDS + 0x14)   /* float[3] offset A [+8] */
#define B_VEL     (SHELL_FIELDS + 0x20)   /* float[3] [+0x140] */
#define B_ACC     (SHELL_FIELDS + 0x2c)   /* float[3] [+0x150] */
#define B_PREV    (SHELL_FIELDS + 0x38)   /* float[3] [+0x120] */
#define B_GROUP   (SHELL_FIELDS + 0x44)   /* u32 */
#define B_SIZE    (SHELL_FIELDS + 0x48)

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

static void rock_angles(void *self)               /* 0xc62514 */
{
    const float *v = VEC(self, B_VEL);
    FIELD(uint32_t, self, SH_ANGLES) = rad_ang(atan2f_gu(-v[1], fsqrt(v[0] * v[0] + v[2] * v[2])));
    FIELD(uint32_t, self, SH_ANGLES + 4) = rad_ang(atan2f_gu(v[0], v[2]));
    FIELD(uint32_t, self, SH_ANGLES + 8) = rad_ang(atan2f_gu(-v[0], v[1]));
}

/* impact (0xc62588 / 0xc62054 for sub 2): effect at the point, kind 1's sound by area and surface */
static void rock_impact(void *self, void *owner, uint32_t kind, const uint8_t *info)
{
    const float *pos = VEC(self, SH_POS);
    uint32_t area = FIELD(uint8_t, self, SH_AREA);
    float rot[3] = {0.0f, 0.0f, 0.0f};
    if (kind == 1 && info) {
        const float *n = (const float *)(info + HIT_INFO_N);
        float l2 = n[0] * n[0] + n[1] * n[1] + n[2] * n[2];
        if (l2 > 0.9f && l2 < 1.1f) {
            rot[0] = atan2f_gu(-n[1], fsqrt(n[0] * n[0] + n[2] * n[2])) + 1.57079633f;   /* + 0x4000 */
            rot[1] = atan2f_gu(n[0], n[2]);
        }
    }
    efx_world(owner, DAH_EFX_ROCK_HIT, pos, rot);
    uint32_t snd = 0;
    if (kind == 1 && info) {
        if (area == 1) snd = (FIELD(uint32_t, info, 8) & 0x800) ? DAH_SND_ROCK_SAND : DAH_SND_ROCK_SHIP;
        else if (area == 2) snd = info[0] == 11 ? DAH_SND_ROCK_SAND : DAH_SND_ROCK_SHIP;
        if (snd) shell_snd_pos(owner, snd, pos, area);
    }
    static uint32_t s_n;
    if (++s_n <= 40)
        logf("dahport: rock %u impact kind %u at %d %d %d area %u info0 %u info8 %x sound %u",
             FIELD(uint32_t, self, B_SERIAL), kind, (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2], area,
             info ? info[0] : 0, info ? FIELD(uint32_t, info, 8) : 0, snd);
}

/* one 4U frame after the owner test; 1 = done (state 2) */
static int rock_step(void *self, void *owner)
{
    if (shell_timer(self, &FIELD(float, self, B_LIFE))) return 1;    /* life out: state 2, no impact (sub 2) */
    float *pos = VEC(self, SH_POS), *prev = VEC(self, B_PREV), *p2 = VEC(self, SH_POS2);
    float *vel = VEC(self, B_VEL), *acc = VEC(self, B_ACC);
    for (int i = 0; i < 3; i++) prev[i] = p2[i] = pos[i];
    FIELD(float, self, SH_ATK0 + ATK_TIME) = 100.0f;                  /* +448 = 100 */
    if (FIELD(uint8_t, self, SH_ATK0 + ATK_HIT) != 255) {             /* 0xc61e60: the attack connected */
        rock_impact(self, owner, 2, 0);
        return 1;
    }
    float dt = shell_dt(self), h = dt * dt * 0.5f;                    /* 0x9ab0a0 */
    for (int i = 0; i < 3; i++) { pos[i] += vel[i] * dt + acc[i] * h; vel[i] += acc[i] * dt; }
    rock_angles(self);
    float out[4] = {0}, info[32] = {0};
    uint32_t hit = mapSegment(COL_MGR, pos, prev, FIELD(uint8_t, self, SH_AREA), out, info, 48, colFlags(self));
    if (!hit) return 0;
    for (int i = 0; i < 3; i++) pos[i] = out[i];
    rock_impact(self, owner, (hit & 0x22) ? 0 : 1, (const uint8_t *)info);
    return 1;
}

static void rock_kill(void *self)
{
    void *e = FIELD(void *, self, B_EFX);
    if (e && !efx_alive(e)) FIELD(void *, self, B_EFX) = e = 0;
    if (!e) { FIELD(uint8_t, self, B_DYING) = 0; shellKill(self); return; }
    if (FIELD(uint8_t, self, B_DYING)) return;
    FIELD(uint8_t, self, B_DYING) = 1;
    FIELD(uint8_t, self, B_STATE) = 2;
    FIELD(float, self, B_DIE_T) = 0.0f;
    shell_slots_off(self);
    efx_finish(e);
}

static void rock_dying(void *self)
{
    void *e = FIELD(void *, self, B_EFX);
    float *t = &FIELD(float, self, B_DIE_T);
    *t += shell_dt(self);
    if (efx_alive(e) && *t >= EFX_DIE_MAX && *t < EFX_DIE_MAX + 1000.0f) {
        efx_kill(e);
        *t = EFX_DIE_MAX + 1000.0f;
        return;
    }
    if (efx_alive(e) && *t < EFX_DIE_MAX + 1000.0f + 30.0f) return;
    FIELD(void *, self, B_EFX) = 0;
    FIELD(uint8_t, self, B_DYING) = 0;
    shellKill(self);
}

static int rock_setup(void *self, void *param)
{
    if (shellSetup(self, param) != 1) return 0;
    void *owner = FIELD(void *, param, 0xc);
    uint8_t *rec = FIELD(uint8_t *, owner, EN_RECORD);
    FIELD(uint8_t, self, SH_AREA) = FIELD(uint8_t, owner, EN_AREA_B);
    float *pos = VEC(self, SH_POS), *p2 = VEC(self, SH_POS2), *prev = VEC(self, B_PREV), *a = VEC(self, B_A);
    for (int i = 0; i < 3; i++) pos[i] = p2[i] = prev[i] = POS(owner)[i] + a[i];   /* W+0x198, then += A */
    FIELD(uint32_t, self, SH_ANGLES) = FIELD(uint32_t, rec, REC_ANGLES) & 0xffff;   /* W+0x1a8 */
    FIELD(uint32_t, self, SH_ANGLES + 4) = YAW(owner) & 0xffff;                     /* W+0x1ac */
    FIELD(uint32_t, self, SH_ANGLES + 8) = 0;
    FIELD(float, self, B_LIFE) = ROCK_LIFE;
    FIELD(uint8_t, self, B_ARMED) =
        (uint8_t)shell_arm(&dah_shells, self, DAH_HDS_U012_2, 31, 2, FIELD(uint32_t, self, B_GROUP));
    /* 4U posts the flight effect first; GU's first effect update reads the shell: posted once it is placed */
    FIELD(void *, self, B_EFX) = efx_on(owner, DAH_EFX_ROCK_FLY, self);
    FIELD(uint8_t, self, B_STATE) = 1;
    static uint32_t s_n;
    if (++s_n <= 40) {
        const float *v = VEC(self, B_VEL);
        logf("dahport: rock %u sub %u at %d %d %d v %d %d %d (x100) area %u hit %u efx %x",
             FIELD(uint32_t, self, B_SERIAL), FIELD(uint8_t, self, B_SUB), (int32_t)pos[0], (int32_t)pos[1],
             (int32_t)pos[2], (int32_t)(v[0] * 100.0f), (int32_t)(v[1] * 100.0f), (int32_t)(v[2] * 100.0f),
             FIELD(uint8_t, self, SH_AREA), FIELD(uint8_t, self, B_ARMED), (uint32_t)FIELD(void *, self, B_EFX));
    }
    if (rock_step(self, owner)) FIELD(uint8_t, self, B_STATE) = 2;   /* the init's frame in the same tick */
    return 1;
}

static void rock_move(void *self)
{
    if (FIELD(void *, self, B_EFX) && !efx_alive(FIELD(void *, self, B_EFX))) FIELD(void *, self, B_EFX) = 0;
    shellMove(self);
    if (FIELD(uint8_t, self, B_DYING)) { rock_dying(self); return; }
    if (!shell_live(self)) return;
    if (FIELD(uint8_t, self, B_STATE) == 2) { VCALL0(self, SLOT_KILL); return; }
    if (FIELD(uint8_t, self, B_STATE) != 1) return;
    void *owner = dah_shell_tracked_owner(self);
    if (!owner) {                                                    /* owner gone: slots off, state 3 */
        shell_slots_off(self);
        FIELD(uint8_t, self, B_STATE) = 2;
        VCALL0(self, SLOT_KILL);
        return;
    }
    if (rock_step(self, owner)) FIELD(uint8_t, self, B_STATE) = 2;
}

static void *rock_new(MtDTI *dti) { (void)dti; return shell_new(&s_cls); }
static MtDTI *rock_dti(void *self) { (void)self; return &s_cls.dti; }
static void rock_delete(void *self)
{
    efx_kill(FIELD(void *, self, B_EFX));          /* deleted without our kill (area / quest teardown) */
    FIELD(void *, self, B_EFX) = 0;
    dah_shell_untrack(self);
    shell_free(&s_cls, self);
}

void *dah_s012_post(void *owner, uint32_t sub, const float *a, const float *b, const float *c, uint32_t group)
{
    static uint32_t s_n;
    if (sub != 2 || !owner || !a || !b || !c) {
        if (++s_n <= 10) logf("dahport: rock sub %u (A %x B %x C %x): only sub 2 is Dah'ren's, dropped", sub,
                              (uint32_t)a, (uint32_t)b, (uint32_t)c);
        return 0;
    }
    if (!s_cls.registered)
        shell_register(&s_cls, &dah_shells, "uShellDah012", B_SIZE, rock_new, rock_delete, rock_dti, rock_move,
                       rock_setup, rock_kill);
    void *param = shell_param(&dah_shells, owner, "rock");
    if (!param) return 0;
    void *shell = shell_new(&s_cls);
    if (!shell) { shell_param_free(param); return 0; }
    FIELD(uint8_t, shell, B_SUB) = (uint8_t)sub;
    for (int i = 0; i < 3; i++) {
        FIELD(float, shell, B_A + 4 * i) = a[i];
        FIELD(float, shell, B_VEL + 4 * i) = b[i];
        FIELD(float, shell, B_ACC + 4 * i) = c[i];
    }
    FIELD(uint32_t, shell, B_GROUP) = group;
    FIELD(uint32_t, shell, B_SERIAL) = ++s_serial;
    dah_shell_track(shell, owner);
    void *sh = shell_start(&dah_shells, shell, param, "rock");
    if (!sh) dah_shell_untrack(shell);
    return sh;
}
