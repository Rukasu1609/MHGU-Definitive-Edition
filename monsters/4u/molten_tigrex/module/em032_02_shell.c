/* em032_02_shell.c: Molten Tigrex's blast shot, 4U uShell041 sub 0, as a GU uShellEnemy subclass on the core framework
 * (module/shell.h). A literal translation of the 4U class (MH4U v1.1); C = read in code, S = strong, G = guess.
 *
 * Post (C): 0x6627b8(mgr [0xef3cf0], owner, sub, subb, [sp] &point, [sp+4] &angles (u32[3]), [sp+8] u16 group) ->
 *   0x660e88 type 41; ctor 0xc86184: +0xfd sub, +0x272 subb, position +0x100, angles +0x110 / +0x114 / +0x118, group
 *   +624, area = the owner's W+0x14c. Every Molten site posts sub 0 (em032_02.c).
 * Init 0xc85da4 (C): owner null -> state 2. State 1. Effect table 0x102fe80[sub]: sub 0 (62, 19) = em080_020, made at
 *   the area, kept at +0x274, attached to the shell (vt+0x48, joint -1) in local space: here MT_EFX_BLAST through
 *   efx_on (a follow record of his PEL u list 2, effects_em032_02.code_fx). Life +0x26c = 0x102fe88[0] = 240. Velocity
 *   (0, 0, 8) (0x10bc134, static init 0xd38704), acceleration 0, turned by the angles z (+0x118), x (+0x110), y
 *   (+0x114). Arm 0x9ab120(this, records 0x102fe98, volumes 0x102fe84, record 0x102fe8c[0] = 0, 31, 2) = MT_HDS_BLAST;
 *   group != 0xffff -> +412 (shell_arm's group). Sound timer +632 = 0. The frame runs in the same tick.
 * Frame 0xc86024 (C): owner null or gone (0x917620) -> attack slots off (+0x16e 255, +0x16d 0), state 2. Life timer
 *   0x9aad4c(+620); second point = position, +300 = 0, window +448 (ATK_TIME) = 100. The attack connected (+0x16e !=
 *   255, sub != 255) or the life ran out -> state 2. Else move 0x9ab0a0 (pos += v dt + a dt^2 / 2, v += a dt) and the
 *   sound timer 0x9aad4c(+632): when it fires, +632 = 30 (subb 0) / 32 (subb != 0) and sound 209 (subb 0) / 210
 *   (subb != 0) on the shell (0x304d3c(mgr, id, shell, -1, owner, area, -2) = shell_snd_obj). No map test in the class:
 *   the shot flies through ground and walls as in 4U (C: no 0x2b96e4 / 0x2bad24 call in init / frame / kill).
 * Kill 0xc8615c (C): attack off (0x9ab16c), the live effect stopped (0xc470dc = efx_finish).
 * The effect follows the shell (GU reads the shell each update): the shell waits for it to end after its kill (as
 * Dah'ren's rocks, em092_shell012.c), at most 300 frames. Multiplayer: no net test in 4U's posters or class (C); GU
 * runs the actions on every machine, so each machine posts its own shots, as the other ports. Logs: "mtig:". */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "shell.h"
#include "efx.h"
#include "em032_02.h"

const struct shell_family mt_shells = {MT_SHELL_FILE, MT_SHELL_ROW, "mtig"};

typedef void (*mt_fn_t)(void *self);
#define mtShellMove    FN(mt_fn_t, 0x4a2304)       /* base slot 9: owner gone -> kill */
#define mtShellKill    FN(mt_fn_t, 0x4a247c)       /* base slot 16 */
typedef int (*mt_setup_t)(void *self, void *param);
#define mtShellSetup   FN(mt_setup_t, 0x43b4bc)    /* uShellEnemy slot 79 */
#define MT_SLOT_KILL   16
#define MT_ATK_HIT     6         /* attack slot 0 +6: 255 until the attack connects [4U +0x16e] (Tidal / Berserk, C) */
#define MT_EN_AREA     0x1054    /* the owner's area byte [4U W+0x14c] (Oroshi's patch, C) */
#define MT_LIFE        240.0f    /* 0x102fe88[0] */
#define MT_SPEED       8.0f      /* 0x10bc134 z */
#define MT_EFX_DIE_MAX 300.0f

#define B_SUBB    (SHELL_FIELDS + 0x00)   /* u8 [+0x272] */
#define B_STATE   (SHELL_FIELDS + 0x01)   /* u8 0 new, 1 flying, 2 done */
#define B_ARMED   (SHELL_FIELDS + 0x02)
#define B_DYING   (SHELL_FIELDS + 0x03)   /* u8 1 = killed, waiting for the effect */
#define B_AREA    (SHELL_FIELDS + 0x04)
#define B_LIFE    (SHELL_FIELDS + 0x08)   /* float [+0x26c] */
#define B_SND_T   (SHELL_FIELDS + 0x0c)   /* float [+632] */
#define B_EFX     (SHELL_FIELDS + 0x10)   /* void * [+0x274] */
#define B_SERIAL  (SHELL_FIELDS + 0x14)
#define B_DIE_T   (SHELL_FIELDS + 0x18)
#define B_GROUP   (SHELL_FIELDS + 0x1c)   /* u32 [+624] */
#define B_START   (SHELL_FIELDS + 0x20)   /* float[3] request point */
#define B_ANG     (SHELL_FIELDS + 0x2c)   /* u32[3] request angles */
#define B_VEL     (SHELL_FIELDS + 0x38)   /* float[3] */
#define B_SIZE    (SHELL_FIELDS + 0x48)

#define VEC(p, off) (&FIELD(float, p, off))

static shcls_t s_cls;
static uint32_t s_serial;

int mt_is_molten(const void *self) { return self && FIELD(uint16_t, self, EN_ID) == MT_EM_ID; }

/* u16 angle -> sin / cos (GU's float functions on radians; 4U's tables 0x568bf0 / 0x568bb8, S) */
static void sc(uint32_t a, float *s, float *c)
{
    float r = (float)(a & 0xffff) * 0x1.921fb6p-14f;
    *s = sinf_gu(r);
    *c = cosf_gu(r);
}
void mt_rot_x(float *v, uint32_t a) { float s, c; sc(a, &s, &c); float y = v[1], z = v[2]; v[1] = c * y - s * z; v[2] = s * y + c * z; }
void mt_rot_y(float *v, uint32_t a) { float s, c; sc(a, &s, &c); float x = v[0], z = v[2]; v[0] = c * x + s * z; v[2] = c * z - s * x; }
void mt_rot_z(float *v, uint32_t a) { float s, c; sc(a, &s, &c); float x = v[0], y = v[1]; v[0] = c * x - s * y; v[1] = s * x + c * y; }

/* 4U 0x917620 (owner gone: W+0x140 == 0 or W+0x143 >= 2): GU's stand-in as Berserk's / Dalamadur's owner_ok: unit
 * state 1 / 2 and not in actions 11/x (death), 14/x (capture) or 12/255 (S) */
static int owner_ok(void *owner)
{
    if (!owner || (FIELD(uint32_t, owner, 0xc) & 7) - 1 >= 2) return 0;
    uint32_t cat = FIELD(uint8_t, owner, EN_ACT_CAT), num = FIELD(uint8_t, owner, EN_ACT_NUM);
    return !(cat == 11 || cat == 14 || (cat == 12 && num == 255));
}

static void b_log_end(void *self, const char *why)
{
    static uint32_t s_n;
    if (++s_n <= 40) logf("mtig: blast %u end (life left %d): %s", FIELD(uint32_t, self, B_SERIAL),
                          (int32_t)FIELD(float, self, B_LIFE), why);
}

/* one 4U frame (0xc86024 after the owner test); 1 = done (state 2) */
static int b_step(void *self, void *owner)
{
    int life_out = shell_timer(self, &FIELD(float, self, B_LIFE));      /* 0x9aad4c(+620) */
    float *pos = VEC(self, SH_POS), *p2 = VEC(self, SH_POS2), *vel = VEC(self, B_VEL);
    for (int i = 0; i < 3; i++) p2[i] = pos[i];
    FIELD(float, self, SH_ATK0 + ATK_TIME) = 100.0f;                    /* +448 = 100 */
    if (FIELD(uint8_t, self, SH_ATK0 + MT_ATK_HIT) != 255) { b_log_end(self, "hit"); return 1; }
    if (life_out) { b_log_end(self, "life 240 over"); return 1; }
    float dt = shell_dt(self);                                          /* 0x9ab0a0, acceleration 0 */
    for (int i = 0; i < 3; i++) pos[i] += vel[i] * dt;
    if (shell_timer(self, &FIELD(float, self, B_SND_T))) {              /* 0x9aad4c(+632) */
        uint32_t subb = FIELD(uint8_t, self, B_SUBB);
        FIELD(float, self, B_SND_T) = subb ? 32.0f : 30.0f;
        shell_snd_obj(owner, subb ? 210 : 209, self, FIELD(uint8_t, self, SH_AREA));
    }
    return 0;
}

/* slot 16 = 4U 0xc8615c; the shell itself goes once its effect has ended (it follows the shell) */
static void b_kill(void *self)
{
    void *e = FIELD(void *, self, B_EFX);
    if (e && !efx_alive(e)) FIELD(void *, self, B_EFX) = e = 0;
    if (!e) { FIELD(uint8_t, self, B_DYING) = 0; shell_slots_off(self); mtShellKill(self); return; }
    if (FIELD(uint8_t, self, B_DYING)) return;
    FIELD(uint8_t, self, B_DYING) = 1;
    FIELD(uint8_t, self, B_STATE) = 2;
    FIELD(float, self, B_DIE_T) = 0.0f;
    shell_slots_off(self);                                              /* 0x9ab16c */
    efx_finish(e);                                                      /* 0xc470dc */
}

static void b_dying(void *self)
{
    void *e = FIELD(void *, self, B_EFX);
    float *t = &FIELD(float, self, B_DIE_T);
    *t += shell_dt(self);
    if (efx_alive(e) && *t >= MT_EFX_DIE_MAX && *t < MT_EFX_DIE_MAX + 1000.0f) {
        efx_kill(e);
        *t = MT_EFX_DIE_MAX + 1000.0f;
        return;
    }
    if (efx_alive(e) && *t < MT_EFX_DIE_MAX + 1000.0f + 30.0f) return;
    FIELD(void *, self, B_EFX) = 0;
    FIELD(uint8_t, self, B_DYING) = 0;
    mtShellKill(self);
}

/* slot 79 = 4U init 0xc85da4 */
static int b_setup(void *self, void *param)
{
    if (mtShellSetup(self, param) != 1) return 0;
    void *owner = FIELD(void *, param, 0xc);
    FIELD(uint8_t, self, SH_AREA) = FIELD(uint8_t, self, B_AREA);
    float *pos = VEC(self, SH_POS), *p2 = VEC(self, SH_POS2), *st = VEC(self, B_START), *vel = VEC(self, B_VEL);
    for (int i = 0; i < 3; i++) pos[i] = p2[i] = st[i];
    for (int i = 0; i < 3; i++) FIELD(uint32_t, self, SH_ANGLES + 4 * i) = FIELD(uint32_t, self, B_ANG + 4 * i);
    FIELD(float, self, B_LIFE) = MT_LIFE;
    FIELD(float, self, B_SND_T) = 0.0f;
    vel[0] = 0.0f; vel[1] = 0.0f; vel[2] = MT_SPEED;
    mt_rot_z(vel, FIELD(uint32_t, self, SH_ANGLES + 8));
    mt_rot_x(vel, FIELD(uint32_t, self, SH_ANGLES));
    mt_rot_y(vel, FIELD(uint32_t, self, SH_ANGLES + 4));
    FIELD(uint8_t, self, B_ARMED) =
        (uint8_t)shell_arm(&mt_shells, self, MT_HDS_BLAST, 31, 2, FIELD(uint32_t, self, B_GROUP));
    FIELD(void *, self, B_EFX) = owner ? efx_on(owner, MT_EFX_BLAST, self) : 0;
    FIELD(uint8_t, self, B_STATE) = 1;
    static uint32_t s_n;
    if (++s_n <= 60)
        logf("mtig: blast %u subb %u at %d %d %d yaw %x v %d %d %d (x100) area %u group %x hit %u efx %x",
             FIELD(uint32_t, self, B_SERIAL), FIELD(uint8_t, self, B_SUBB), (int32_t)pos[0], (int32_t)pos[1],
             (int32_t)pos[2], FIELD(uint32_t, self, SH_ANGLES + 4), (int32_t)(vel[0] * 100.0f),
             (int32_t)(vel[1] * 100.0f), (int32_t)(vel[2] * 100.0f), FIELD(uint8_t, self, SH_AREA),
             FIELD(uint32_t, self, B_GROUP), FIELD(uint8_t, self, B_ARMED), (uint32_t)FIELD(void *, self, B_EFX));
    if (!owner_ok(owner)) { b_log_end(self, "owner gone"); FIELD(uint8_t, self, B_STATE) = 2; }
    else if (b_step(self, owner)) FIELD(uint8_t, self, B_STATE) = 2;   /* the frame in the same tick */
    return 1;
}

/* slot 9 = 4U frame 0xc86024 */
static void b_move(void *self)
{
    if (FIELD(void *, self, B_EFX) && !efx_alive(FIELD(void *, self, B_EFX))) FIELD(void *, self, B_EFX) = 0;
    mtShellMove(self);
    if (FIELD(uint8_t, self, B_DYING)) { b_dying(self); return; }
    if (!shell_live(self)) return;
    if (FIELD(uint8_t, self, B_STATE) == 2) { VCALL0(self, MT_SLOT_KILL); return; }
    if (FIELD(uint8_t, self, B_STATE) != 1) return;
    void *owner = shell_owner(self);
    if (!owner_ok(owner)) {                                             /* slots off, state 2 */
        b_log_end(self, "owner gone");
        shell_slots_off(self);
        FIELD(uint8_t, self, B_STATE) = 2;
        VCALL0(self, MT_SLOT_KILL);
        return;
    }
    if (b_step(self, owner)) { FIELD(uint8_t, self, B_STATE) = 2; VCALL0(self, MT_SLOT_KILL); }
}

static void *b_new(MtDTI *dti) { (void)dti; return shell_new(&s_cls); }
static MtDTI *b_dti(void *self) { (void)self; return &s_cls.dti; }
static void b_delete(void *self)
{
    efx_kill(FIELD(void *, self, B_EFX));          /* deleted without our kill (area / quest teardown) */
    FIELD(void *, self, B_EFX) = 0;
    shell_free(&s_cls, self);
}

void *mt_blast_post(void *owner, uint32_t subb, const float *pos, const uint32_t *angles, uint32_t group)
{
    if (!owner || !pos) return 0;
    if (!s_cls.registered)
        shell_register(&s_cls, &mt_shells, "uShellMt041", B_SIZE, b_new, b_delete, b_dti, b_move, b_setup, b_kill);
    void *param = shell_param(&mt_shells, owner, "blast");
    if (!param) return 0;
    void *shell = shell_new(&s_cls);
    if (!shell) { shell_param_free(param); return 0; }
    FIELD(uint8_t, shell, B_SUBB) = (uint8_t)subb;
    FIELD(uint8_t, shell, B_AREA) = FIELD(uint8_t, owner, MT_EN_AREA);   /* ctor: the owner's W+0x14c */
    FIELD(uint32_t, shell, B_GROUP) = group & 0xffff;
    float *st = VEC(shell, B_START);
    for (int i = 0; i < 3; i++) st[i] = pos[i];
    for (int i = 0; i < 3; i++) FIELD(uint32_t, shell, B_ANG + 4 * i) = angles ? angles[i] & 0xffff : 0;
    FIELD(uint32_t, shell, B_SERIAL) = ++s_serial;
    return shell_start(&mt_shells, shell, param, "blast");
}

/* ---- his 7/58 burst (0.1.4): 4U uShell003 subtype 137 (type 3 via 0x663c58; init 0xc544d0, frame 0xc54b04), C.
 * Posted by 7/58 frame 70 (em032_02.c mt_rock) at joint 50 with the owner's area and the frame's new group. 137 has no
 * case of its own in the init: the default path 0xc54ad4 (angles 0, position = the request's, no effect: 0x101dfcc[137]
 * = ff, no sound: 0x101e7c4[137] = -1) and arms 0x9ab120(shell, 0x101f230, 0x101efbc, 137, 31, 2) = MT_HDS_BURST with
 * the request's group (the rock's: 4U passes the same r6 to both posts, C). Frame (default path):
 * age += dt; done when the attack slot is no longer active (its window 4 + 10 over) or age >= 200; the base kill.
 * G-rank Crimson's stepfire (em013_06_shell003.c) is the same path. Multiplayer: as the blasts. */
#define U3_STATE  (SHELL_FIELDS + 0x00)   /* u8 0 new, 1 active, 2 done */
#define U3_ARMED  (SHELL_FIELDS + 0x01)
#define U3_AREA   (SHELL_FIELDS + 0x02)
#define U3_AGE    (SHELL_FIELDS + 0x04)   /* float */
#define U3_SERIAL (SHELL_FIELDS + 0x08)
#define U3_GROUP  (SHELL_FIELDS + 0x0c)
#define U3_START  (SHELL_FIELDS + 0x10)   /* float[3] */
#define U3_SIZE   (SHELL_FIELDS + 0x20)

static shcls_t s_u3;
static uint32_t s_u3_serial;

static void u3_end(void *self, const char *why)
{
    static uint32_t s_n;
    if (++s_n <= 20) logf("mtig: burst %u end at age %d: %s", FIELD(uint32_t, self, U3_SERIAL),
                          (int32_t)FIELD(float, self, U3_AGE), why);
    FIELD(uint8_t, self, U3_STATE) = 2;
    VCALL0(self, MT_SLOT_KILL);
}

static int u3_setup(void *self, void *param)
{
    if (mtShellSetup(self, param) != 1) return 0;
    FIELD(uint8_t, self, SH_AREA) = FIELD(uint8_t, self, U3_AREA);
    float *pos = VEC(self, SH_POS), *p2 = VEC(self, SH_POS2), *st = VEC(self, U3_START);
    for (int i = 0; i < 3; i++) pos[i] = p2[i] = st[i];
    for (int i = 0; i < 3; i++) FIELD(uint32_t, self, SH_ANGLES + 4 * i) = 0;
    FIELD(uint8_t, self, U3_STATE) = 1;
    FIELD(float, self, U3_AGE) = 0.0f;
    FIELD(uint8_t, self, U3_ARMED) =
        (uint8_t)shell_arm(&mt_shells, self, MT_HDS_BURST, 31, 2, FIELD(uint32_t, self, U3_GROUP));
    static uint32_t s_n;
    if (++s_n <= 20)
        logf("mtig: burst %u at %d %d %d area %u group %x hit %u", FIELD(uint32_t, self, U3_SERIAL), (int32_t)pos[0],
             (int32_t)pos[1], (int32_t)pos[2], FIELD(uint8_t, self, SH_AREA), FIELD(uint32_t, self, U3_GROUP),
             FIELD(uint8_t, self, U3_ARMED));
    return 1;
}

static void u3_move(void *self)
{
    mtShellMove(self);
    if (!shell_live(self) || FIELD(uint8_t, self, U3_STATE) != 1) return;
    float *age = &FIELD(float, self, U3_AGE);
    *age += shell_dt(self);
    if (!FIELD(uint8_t, self, SH_ATK0 + ATK_ACTIVE)) u3_end(self, "attack window over");
    else if (*age >= 200.0f) u3_end(self, "age 200");
}

static void *u3_new(MtDTI *dti) { (void)dti; return shell_new(&s_u3); }
static MtDTI *u3_dti(void *self) { (void)self; return &s_u3.dti; }
static void u3_delete(void *self) { shell_free(&s_u3, self); }

void *mt_burst_post(void *owner, const float *pos, uint32_t area, uint32_t group)
{
    if (!owner || !pos) return 0;
    if (!s_u3.registered)
        shell_register(&s_u3, &mt_shells, "uShellMt003", U3_SIZE, u3_new, u3_delete, u3_dti, u3_move, u3_setup, 0);
    void *param = shell_param(&mt_shells, owner, "burst");
    if (!param) return 0;
    void *shell = shell_new(&s_u3);
    if (!shell) { shell_param_free(param); return 0; }
    FIELD(uint8_t, shell, U3_AREA) = (uint8_t)area;
    FIELD(uint32_t, shell, U3_GROUP) = group & 0xffff;
    float *st = VEC(shell, U3_START);
    for (int i = 0; i < 3; i++) st[i] = pos[i];
    FIELD(uint32_t, shell, U3_SERIAL) = ++s_u3_serial;
    return shell_start(&mt_shells, shell, param, "burst");
}
