/* em011_01_shell.c: Oroshi Kirin's own 4U shells (0.5.0) as GU uShellEnemy subclasses on the core framework
 * (module/shell.h), and the three hooks that post them where GU's Kirin class dropped the posts. Literal translations
 * of the 4U code (MH4U v1.1, uEm034 running em 35); C = read in code, S = strong, G = guess. notes/plan.md section 13.
 *
 * (A) uShell003 subtype 108, the ice burst's hit (posted by em011_01.c's ice_attack, 4U 0x7edf2c -> 0x663c58 ->
 *     0x661c5c): uShell003's default init / frame path (init 0xc544d0 -> 0xc54ad4, frame 0xc54b04 -> 0xc54b88; no
 *     case for 108 in either, C): position and angles = the request's (ctor 0xc55b60 / 0xc55b88: request +0x8 the
 *     point, +0xc the monster's angles W+424 -> shell +0x110 = SH_ANGLES, C), arm
 *     0x9ab120(records 0x101f230, volumes 0x101efbc, 108, a 31, b 2) = HDS OK_HDS_BURST (window 0 + 50, power 80,
 *     element byte 0x81 = ice by the 0x41 thunder / 0x21 dragon pattern, S; volume 0x5a = a capsule (type 1) on bone
 *     255, r280, local (0, 0, 210) .. (0, 0, 1000), C: the two ice rows ahead of him), no effect (0x101dfcc[108]
 *     = ffff), no sound (0x101e7c4[108] = -1); per frame age += dt, end when the attack slot is no longer active
 *     (+0x16d) or age >= 200 (as G-rank Crimson Fatalis' em013_06_shell003.c). GU turns a bone-255 volume by the
 *     shell's angles (Tidal Najarala's jet, 0x16f4cc, C): until 0.8.0 they were 0 here and the capsule pointed to
 *     world +z whatever his facing, so the rows hit only when he faced +z (community report 2026-12-19).
 * (B) uShell039, its ice strike (vtable 0xe6e39c, slots 22..24 at +0x58: ctor 0xc850d8, init 0xc84c0c, frame 0xc84d40, kill 0xc84ff4),
 *     posted by the strike processor 0x7ebaa8 with r1 = 1 (em 35) through 0x662728 (type 39) at 0x7ec3ec:
 *     request {owner, subtype (0; 2 for kinds 12 / 13), &pos, &angles, area, byte W+0x5f3 (kept at +0x26c, read by
 *     none of the three functions), group 0xffff}.
 *     init: state 1, age 0, +0xf3 = +0xf4 = 0; em035_002 (group 46 element 4) at the point with the shell's angles,
 *       element mask 1 (subtype != 2) or 2 (subtype 2) (0xc08628); sound 250 at the point.
 *     frame: [owner+0x8d88]+0x14 == 1 (the owner's strike request) -> state 2. age += dt. At age >= T1[subtype]
 *       (table [0xc84fb0]: 46 / 36 / 46) once (+0xf4 0 -> 1): +0xf3 += 1, em035_001 (46/3) on the shell with its angles
 *       (0xc088d8), arm record 0 (31, 2, group 0xffff). At age >= T1 + 20 once (+0xf4 1 -> 2): sound 252 at the point
 *       and camera shake 7 when the shell's area is the local hunter's (0xbfd568). Attack slot inactive and +0xf3 ==
 *       1: +0xf3 = 2, arm record 1, or 2 when the quest rank (0x69ae70 = GU 0x3a8d68) is 4 or more. +0xf3 >= 2: the
 *       slot's window length (4U slot +88 = GU ATK_TIME) = 100 every frame. End at age >= 360 (subtype 0) / 106 (2) /
 *       60 (others).
 *     kill: attack off (0x9ab16c), em035_011 (46/9) at the point with the angles, sound 254.
 * (C) uShell054, its ice patch (init 0xc92904, frame 0xc92ab4, kill 0xc92d18), posted by 7/57 (0x7e9ee0) at the target
 *     through 0x662c20 {owner, subtype 0, &pos, &angles (0, yaw, 0), group 0xffff; area = the owner's}: NO hit (no
 *     0x9ab120 in its code, C).
 *     init: state 1, age 0; y = the ground under the point (0x2bad24(col, pos, 0, area, 0, 0, 0x9aad8c(this)) = GU
 *       0x183ad0, Gogmazios' groundY); em035_202 (46/12) on the shell (request flags 0x500, mask -1); sound 212.
 *     frame: clock +620 += dt and age += dt; owner gone, +0x272 set (by 7/57) or clock >= 1090 -> state 2. +0xf3 0:
 *       at age >= 70: +0xf3 = 1, em035_200 (46/10) on the shell (flags 0x500), sound 217, age = 0. +0xf3 1: age >= 420
 *       -> state 2; age > 30 -> +0xf4 = 1; timer +628 (0x9aad4c) fires with +0xf4 set -> +628 = 60, sound 213.
 *     kill: attack off, em035_201 (46/11) at the point with the angles, sound 216.
 *     What a hunter on the patch suffers is on the hunter's side (0.8.0, ok_patch_hunter_tick below).
 * Effects: the 4U posts "on the shell" are posted here as world records at the shell's point with its angles (the
 * shells never move, S: the same place), finished at the shell's kill (S: a 4U effect ends with its target; their
 * flags 0x100 / 0x500 not traced, G). Sounds through the owner's request (GU em011_00's request holds 212 / 213 / 216 /
 * 217 / 250 / 252 / 254 as own-bank entries, C).
 *
 * Posters (hooks in module/build.py, all gated on the full ID 0x10b):
 *   em011_01_spost (mid, 0xd70b9c) and em011_01_sray (mid, 0xd70f8c): GU's strike processor 0xd707ec (= 4U 0x7ebaa8)
 *     computes 4U's point for every kind on its r1 != 0 path and posts nothing (C: no request call between d707ec and
 *     d70fa8); 0xd70b9c is where every path of it meets after the point (4U 0x7ec3c0, the post), 0xd70f8c the end of
 *     kinds 12 / 13's ground ray (its euler angles at sp+32, radians -> u16 as 4U: x 10430.378 + 0.5, C) whose miss
 *     goes to 0xd70b9c without a post (4U 0x7ec3f0). The frame's sp is regs + 32: point sp+0xd0 (4U sp+24), this at
 *     sp+0x1c (stored at d70864 on every path, C).
 *   em011_01_patch (mid, 0xd76354): GU's 7/57 step 1 (case 0xd761ac of the cat-7 dispatcher; motion 516 as 4U) still
 *     tests frame 27 and drops the result (C); 4U posts the patch there and keeps two (W+0x4c / +0x50 of its request
 *     record; here per monster): both kept -> the one with the larger clock gets +0x272 = 1 and its slot is reused.
 * Multiplayer: no net test in 4U's posters or classes (C); GU runs the processor and 7/57 on every machine from the
 * synced actions, so each machine posts its own shells, as the other ports. Logs: "okport:". */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"
#include "shell.h"
#include "efx.h"
#include "em011_01.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

const struct shell_family ok_shells = {OK_SHELL_FILE, OK_SHELL_ROW, "okport"};

typedef float (*ok_ground_t)(void *mgr, const float *pos, const float *ref, uint32_t area, uint8_t *hit, void *info,
                             uint32_t flags);
#define okGroundY      FN(ok_ground_t, 0x183ad0)    /* [0x2bad24] (Gogmazios' em089_shell016.c) */
typedef uint32_t (*ok_flags_t)(void *self);
#define okColFlags     FN(ok_flags_t, 0x4a2a8c)     /* [0x9aad8c] */
typedef void (*ok_fn_t)(void *self);
#define okShellMove    FN(ok_fn_t, 0x4a2304)        /* base slot 9: owner gone -> kill */
#define okShellKill    FN(ok_fn_t, 0x4a247c)        /* base slot 16 */
typedef int (*ok_setup_t)(void *self, void *param);
#define okShellSetup   FN(ok_setup_t, 0x43b4bc)     /* uShellEnemy slot 79 */
typedef uint32_t (*ok_rank_t)(void *mgr);
#define okQuestRank    FN(ok_rank_t, 0x3a8d68)      /* [0x69ae70] 1 / 3 / 5 (frenzy.c, berserk.c) */
#define OK_QUEST_MGR   (*(void **)MAIN(0x188ad90))
#define OK_COL_MGR     (*(void **)MAIN(0x21270e0))
typedef int (*ok_frame_t)(void *self, float f);
#define okAtFrame2     FN(ok_frame_t, 0xb0a30)      /* [0x941dbc] */
#define OK_SLOT_KILL   16
#define OK_EN_AREA     0x1054
#define OK_W_REQ       0xcac0   /* the strike request record (4U this+0x8d88) */
#define OK_REC_TARGET  464      /* rec+464 target position [4U W+536] (C: GU d70a54) */

#define VEC(p, off) (&FIELD(float, p, off))

int ok_is_oroshi(const void *self) { return self && FIELD(uint16_t, self, EN_ID) == OROSHI_KIRIN_EM_ID; }

static float ang_rad(uint32_t a) { return (float)(a & 0xffff) * 0x1.921fb6p-14f; }
static void rot_of(void *self, float *rot)
{
    for (int i = 0; i < 3; i++) rot[i] = ang_rad(FIELD(uint32_t, self, SH_ANGLES + 4 * i));
}

/* 0.6.2: a kept effect handle is polled every frame, before anything that can stop it, and dropped once its unit is
 * dead (GU's EmBase shells 0x3fa330..0x3fa36c, C; gogmazios port-checklist "Effect handle lifetime"). Without it a
 * handle whose effect had ended on its own was stopped after GU had reused the memory: the crash in 0x32a400 at the
 * patch's end (Ryujinx log 2026-12-14 18:53, P_EFX1 = em035_200 after 420 frames; study-kirin-crash.md, C) */
static void fx_poll(void **h) { if (*h && !efx_alive(*h)) *h = 0; }

/* ---- live shells of ours (so a kept handle is checked before use) ---- */
#define OK_LIVE_MAX 24
static void *s_live[OK_LIVE_MAX];
static void live_add(void *s)
{
    for (int i = 0; i < OK_LIVE_MAX; i++) if (!s_live[i]) { s_live[i] = s; return; }
}
static void live_del(void *s)
{
    for (int i = 0; i < OK_LIVE_MAX; i++) if (s_live[i] == s) s_live[i] = 0;
}

/* ================================================================ (A) uShell003 108 ============================ */
#define B_STATE   (SHELL_FIELDS + 0x00)
#define B_ARMED   (SHELL_FIELDS + 0x01)
#define B_AREA    (SHELL_FIELDS + 0x02)
#define B_AGE     (SHELL_FIELDS + 0x04)
#define B_SERIAL  (SHELL_FIELDS + 0x08)
#define B_START   (SHELL_FIELDS + 0x0c)   /* float[3] request point */
#define B_ANG     (SHELL_FIELDS + 0x18)   /* u32[3] request angles */
#define B_SIZE    (SHELL_FIELDS + 0x30)

static shcls_t s_cls003;
static uint32_t s_serial003;

static void b_end(void *self, const char *why)
{
    static uint32_t s_n;
    if (++s_n <= 20) logf("okport: burst %u end at age %d: %s", FIELD(uint32_t, self, B_SERIAL),
                          (int32_t)FIELD(float, self, B_AGE), why);
    FIELD(uint8_t, self, B_STATE) = 2;
    VCALL0(self, OK_SLOT_KILL);
}

static int b_setup(void *self, void *param)
{
    if (okShellSetup(self, param) != 1) return 0;
    FIELD(uint8_t, self, SH_AREA) = FIELD(uint8_t, self, B_AREA);
    float *pos = VEC(self, SH_POS), *st = VEC(self, B_START), *p2 = VEC(self, SH_POS2);
    for (int i = 0; i < 3; i++) pos[i] = p2[i] = st[i];
    for (int i = 0; i < 3; i++) FIELD(uint32_t, self, SH_ANGLES + 4 * i) = FIELD(uint32_t, self, B_ANG + 4 * i);
    FIELD(uint8_t, self, B_STATE) = 1;
    FIELD(float, self, B_AGE) = 0.0f;
    FIELD(uint8_t, self, B_ARMED) = (uint8_t)shell_arm(&ok_shells, self, OK_HDS_BURST, 31, 2, 0xffff);
    static uint32_t s_n;
    if (++s_n <= 30)
        logf("okport: burst %u (uShell003 108) at %d %d %d yaw %x area %u hit %u", FIELD(uint32_t, self, B_SERIAL),
             (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2], FIELD(uint32_t, self, SH_ANGLES + 4),
             FIELD(uint8_t, self, SH_AREA), FIELD(uint8_t, self, B_ARMED));
    return 1;
}

static void b_move(void *self)
{
    okShellMove(self);
    if (!shell_live(self) || FIELD(uint8_t, self, B_STATE) != 1) return;
    float *age = &FIELD(float, self, B_AGE);
    *age += shell_dt(self);
    if (!FIELD(uint8_t, self, SH_ATK0 + ATK_ACTIVE)) b_end(self, "attack window over");
    else if (*age >= 200.0f) b_end(self, "age 200");
}

static void *b_new(MtDTI *dti) { (void)dti; return shell_new(&s_cls003); }
static MtDTI *b_dti(void *self) { (void)self; return &s_cls003.dti; }
static void b_delete(void *self) { shell_free(&s_cls003, self); }

void *ok_burst_post(void *owner, const float *pos, const uint32_t *angles, uint32_t area)
{
    if (!pos || !angles) return 0;
    if (!s_cls003.registered)
        shell_register(&s_cls003, &ok_shells, "uShellOk003", B_SIZE, b_new, b_delete, b_dti, b_move, b_setup, 0);
    void *param = shell_param(&ok_shells, owner, "burst");
    if (!param) return 0;
    void *shell = shell_new(&s_cls003);
    if (!shell) { shell_param_free(param); return 0; }
    FIELD(uint8_t, shell, B_AREA) = (uint8_t)area;
    float *st = VEC(shell, B_START);
    st[0] = pos[0]; st[1] = pos[1]; st[2] = pos[2];
    for (int i = 0; i < 3; i++) FIELD(uint32_t, shell, B_ANG + 4 * i) = angles[i] & 0xffff;
    FIELD(uint32_t, shell, B_SERIAL) = ++s_serial003;
    return shell_start(&ok_shells, shell, param, "burst");
}

/* ================================================================ (B) uShell039 ================================ */
#define S_SUB     (SHELL_FIELDS + 0x00)   /* u8 [+0xfd] */
#define S_STATE   (SHELL_FIELDS + 0x01)   /* u8 [+0xf1] */
#define S_HITS    (SHELL_FIELDS + 0x02)   /* u8 [+0xf3] */
#define S_PHASE   (SHELL_FIELDS + 0x03)   /* u8 [+0xf4] */
#define S_AREA    (SHELL_FIELDS + 0x04)   /* u8 [+0x130] */
#define S_KILLED  (SHELL_FIELDS + 0x05)
#define S_AGE     (SHELL_FIELDS + 0x08)   /* float [+316] */
#define S_SERIAL  (SHELL_FIELDS + 0x0c)
#define S_START   (SHELL_FIELDS + 0x10)   /* float[3] request point */
#define S_ANG     (SHELL_FIELDS + 0x1c)   /* u32[3] request angles */
#define S_EFX     (SHELL_FIELDS + 0x28)   /* void * em035_001 */
#define S_MARK    (SHELL_FIELDS + 0x2c)   /* void * em035_002 */
#define S_SIZE    (SHELL_FIELDS + 0x40)

static shcls_t s_cls039;
static uint32_t s_serial039;
static const float k_t1[3] = {46.0f, 36.0f, 46.0f};      /* 4U [0xc84fb0] per subtype (C) */

static void s_end(void *self, const char *why)
{
    static uint32_t s_n;
    if (++s_n <= 40) logf("okport: strike %u sub %u end at age %d: %s", FIELD(uint32_t, self, S_SERIAL),
                          FIELD(uint8_t, self, S_SUB), (int32_t)FIELD(float, self, S_AGE), why);
    FIELD(uint8_t, self, S_STATE) = 2;
    VCALL0(self, OK_SLOT_KILL);
}

/* slot 16 = 4U slot 24 0xc84ff4 */
static void s_kill(void *self)
{
    if (!FIELD(uint8_t, self, S_KILLED)) {
        FIELD(uint8_t, self, S_KILLED) = 1;
        shell_slots_off(self);                                              /* 0x9ab16c */
        void *owner = shell_owner(self);
        float rot[3];
        rot_of(self, rot);
        if (owner) {
            efx_world(owner, OK_EFX_SHATTER, VEC(self, SH_POS), rot);       /* 46/9 em035_011 */
            shell_snd_pos(owner, 254, VEC(self, SH_POS), FIELD(uint8_t, self, SH_AREA));
        }
        void **h = &FIELD(void *, self, S_EFX), **m = &FIELD(void *, self, S_MARK);
        if (*h && efx_alive(*h)) efx_finish(*h);
        if (*m && efx_alive(*m)) efx_finish(*m);
        *h = *m = 0;
    }
    okShellKill(self);
}

static int s_setup(void *self, void *param)
{
    if (okShellSetup(self, param) != 1) return 0;
    void *owner = FIELD(void *, param, 0xc);
    FIELD(uint8_t, self, SH_AREA) = FIELD(uint8_t, self, S_AREA);
    float *pos = VEC(self, SH_POS), *st = VEC(self, S_START), *p2 = VEC(self, SH_POS2);
    for (int i = 0; i < 3; i++) pos[i] = p2[i] = st[i];
    for (int i = 0; i < 3; i++) FIELD(uint32_t, self, SH_ANGLES + 4 * i) = FIELD(uint32_t, self, S_ANG + 4 * i);
    FIELD(uint8_t, self, S_STATE) = 1;
    FIELD(float, self, S_AGE) = 0.0f;
    FIELD(uint8_t, self, S_HITS) = 0;
    FIELD(uint8_t, self, S_PHASE) = 0;
    float rot[3];
    rot_of(self, rot);
    uint32_t mark = FIELD(uint8_t, self, S_SUB) == 2 ? OK_EFX_MARK2 : OK_EFX_MARK0;
    FIELD(void *, self, S_MARK) = efx_world(owner, mark, pos, rot);         /* 0xc84cf8: 46/4 em035_002 */
    shell_snd_pos(owner, 250, pos, FIELD(uint8_t, self, SH_AREA));          /* 0xc84d1c */
    live_add(self);
    static uint32_t s_n;
    if (++s_n <= 40)
        logf("okport: strike %u (uShell039 sub %u) at %d %d %d area %u, mark efx %x", FIELD(uint32_t, self, S_SERIAL),
             FIELD(uint8_t, self, S_SUB), (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2],
             FIELD(uint8_t, self, SH_AREA), (uint32_t)FIELD(void *, self, S_MARK));
    return 1;
}

/* slot 9 = 4U slot 23 0xc84d40 */
static void s_move(void *self)
{
    fx_poll(&FIELD(void *, self, S_EFX));                                    /* before any return / kill (0.6.2) */
    fx_poll(&FIELD(void *, self, S_MARK));
    okShellMove(self);
    if (!shell_live(self) || FIELD(uint8_t, self, S_STATE) != 1) return;
    void *owner = shell_owner(self);
    uint8_t *req = owner ? FIELD(uint8_t *, owner, OK_W_REQ) : 0;
    if (req && FIELD(uint8_t, req, 0x14) == 1) { s_end(self, "owner request +0x14 = 1"); return; }   /* 0xc84d5c */
    uint32_t sub = FIELD(uint8_t, self, S_SUB);
    float *age = &FIELD(float, self, S_AGE);
    *age += shell_dt(self);
    float t1 = k_t1[sub < 3 ? sub : 0];
    const float *pos = VEC(self, SH_POS);
    uint32_t area = FIELD(uint8_t, self, SH_AREA);
    if (*age >= t1 && FIELD(uint8_t, self, S_PHASE) == 0) {                 /* 0xc84da4 */
        FIELD(uint8_t, self, S_PHASE) = 1;
        FIELD(uint8_t, self, S_HITS)++;
        float rot[3];
        rot_of(self, rot);
        if (owner) FIELD(void *, self, S_EFX) = efx_world(owner, OK_EFX_STRIKE, pos, rot);   /* 46/3 em035_001 */
        int armed = shell_arm(&ok_shells, self, OK_HDS_STRIKE, 31, 2, 0xffff);
        static uint32_t s_n;
        if (++s_n <= 40) logf("okport: strike %u hit 1 at age %d (armed %d, efx %x)", FIELD(uint32_t, self, S_SERIAL),
                              (int32_t)*age, armed, (uint32_t)FIELD(void *, self, S_EFX));
    }
    if (*age >= t1 + 20.0f && FIELD(uint8_t, self, S_PHASE) == 1) {         /* 0xc84eb4 */
        FIELD(uint8_t, self, S_PHASE) = 2;
        if (owner) {
            shell_snd_pos(owner, 252, pos, area);
            shell_cam_shake_pos(owner, 7, pos, area);
        }
    }
    if (!FIELD(uint8_t, self, SH_ATK0 + ATK_ACTIVE) && FIELD(uint8_t, self, S_HITS) == 1) {   /* 0xc84f1c */
        FIELD(uint8_t, self, S_HITS) = 2;
        uint32_t rank = OK_QUEST_MGR ? okQuestRank(OK_QUEST_MGR) : 0;
        int armed = shell_arm(&ok_shells, self, rank >= 4 ? OK_HDS_STRIKE2_G : OK_HDS_STRIKE2, 31, 2, 0xffff);
        static uint32_t s_n;
        if (++s_n <= 40) logf("okport: strike %u hit 2 at age %d (rank %u, armed %d)", FIELD(uint32_t, self, S_SERIAL),
                              (int32_t)*age, rank, armed);
    }
    if (FIELD(uint8_t, self, S_HITS) >= 2) FIELD(float, self, SH_ATK0 + ATK_TIME) = 100.0f;   /* 0xc84f70 */
    float end = sub == 0 ? 360.0f : sub == 2 ? 106.0f : 60.0f;
    if (*age >= end) s_end(self, "life over");
}

static void *s_new(MtDTI *dti) { (void)dti; return shell_new(&s_cls039); }
static MtDTI *s_dti(void *self) { (void)self; return &s_cls039.dti; }
static void s_delete(void *self)
{
    live_del(self);
    void **h = &FIELD(void *, self, S_EFX), **m = &FIELD(void *, self, S_MARK);
    if (*h && efx_alive(*h)) efx_finish(*h);
    if (*m && efx_alive(*m)) efx_finish(*m);
    *h = *m = 0;
    shell_free(&s_cls039, self);
}

void *ok_strike_post(void *owner, uint32_t subtype, const float *pos, const uint32_t *angles, uint32_t area)
{
    if (!pos) return 0;
    if (!s_cls039.registered)
        shell_register(&s_cls039, &ok_shells, "uShellOk039", S_SIZE, s_new, s_delete, s_dti, s_move, s_setup, s_kill);
    void *param = shell_param(&ok_shells, owner, "strike");
    if (!param) return 0;
    void *shell = shell_new(&s_cls039);
    if (!shell) { shell_param_free(param); return 0; }
    FIELD(uint8_t, shell, S_SUB) = (uint8_t)subtype;
    FIELD(uint8_t, shell, S_AREA) = (uint8_t)area;
    float *st = VEC(shell, S_START);
    for (int i = 0; i < 3; i++) st[i] = pos[i];
    for (int i = 0; i < 3; i++) FIELD(uint32_t, shell, S_ANG + 4 * i) = angles ? angles[i] & 0xffff : 0;
    FIELD(uint32_t, shell, S_SERIAL) = ++s_serial039;
    return shell_start(&ok_shells, shell, param, "strike");
}

/* ================================================================ (C) uShell054 ================================ */
#define P_STATE   (SHELL_FIELDS + 0x00)   /* u8 [+0xf1] */
#define P_STEP    (SHELL_FIELDS + 0x01)   /* u8 [+0xf3] */
#define P_SND_ON  (SHELL_FIELDS + 0x02)   /* u8 [+0xf4] */
#define P_ENDREQ  (SHELL_FIELDS + 0x03)   /* u8 [+0x272] */
#define P_KILLED  (SHELL_FIELDS + 0x04)
#define P_AREA    (SHELL_FIELDS + 0x05)
#define P_AGE     (SHELL_FIELDS + 0x08)   /* float [+316] */
#define P_LIFE    (SHELL_FIELDS + 0x0c)   /* float [+620] */
#define P_SND_T   (SHELL_FIELDS + 0x10)   /* float [+628] */
#define P_SERIAL  (SHELL_FIELDS + 0x14)
#define P_START   (SHELL_FIELDS + 0x18)
#define P_ANG     (SHELL_FIELDS + 0x24)
#define P_EFX0    (SHELL_FIELDS + 0x30)   /* em035_202 */
#define P_EFX1    (SHELL_FIELDS + 0x34)   /* em035_200 */
#define P_SIZE    (SHELL_FIELDS + 0x40)

static shcls_t s_cls054;
static uint32_t s_serial054;

static void p_end(void *self, const char *why)
{
    static uint32_t s_n;
    if (++s_n <= 30) logf("okport: patch %u end at clock %d: %s", FIELD(uint32_t, self, P_SERIAL),
                          (int32_t)FIELD(float, self, P_LIFE), why);
    FIELD(uint8_t, self, P_STATE) = 2;
    VCALL0(self, OK_SLOT_KILL);
}

static void p_fx_off(void *self)
{
    void **a = &FIELD(void *, self, P_EFX0), **b = &FIELD(void *, self, P_EFX1);
    if (*a && efx_alive(*a)) efx_finish(*a);
    if (*b && efx_alive(*b)) efx_finish(*b);
    *a = *b = 0;
}

/* slot 16 = 4U 0xc92d18 */
static void p_kill(void *self)
{
    if (!FIELD(uint8_t, self, P_KILLED)) {
        FIELD(uint8_t, self, P_KILLED) = 1;
        shell_slots_off(self);
        void *owner = shell_owner(self);
        float rot[3];
        rot_of(self, rot);
        if (owner) {
            efx_world(owner, OK_EFX_PATCH_END, VEC(self, SH_POS), rot);     /* 46/11 em035_201 */
            shell_snd_pos(owner, 216, VEC(self, SH_POS), FIELD(uint8_t, self, SH_AREA));
        }
        p_fx_off(self);
    }
    okShellKill(self);
}

static int p_setup(void *self, void *param)
{
    if (okShellSetup(self, param) != 1) return 0;
    void *owner = FIELD(void *, param, 0xc);
    FIELD(uint8_t, self, SH_AREA) = FIELD(uint8_t, self, P_AREA);
    float *pos = VEC(self, SH_POS), *st = VEC(self, P_START), *p2 = VEC(self, SH_POS2);
    for (int i = 0; i < 3; i++) pos[i] = p2[i] = st[i];
    for (int i = 0; i < 3; i++) FIELD(uint32_t, self, SH_ANGLES + 4 * i) = FIELD(uint32_t, self, P_ANG + 4 * i);
    FIELD(uint8_t, self, P_STATE) = 1;
    void *col = OK_COL_MGR;
    if (col) pos[1] = p2[1] = okGroundY(col, pos, 0, FIELD(uint8_t, self, SH_AREA), 0, 0, okColFlags(self));
    float rot[3];
    rot_of(self, rot);
    FIELD(void *, self, P_EFX0) = efx_world(owner, OK_EFX_PATCH0, pos, rot);   /* 0xc92a64: 46/12 em035_202 */
    shell_snd_pos(owner, 212, pos, FIELD(uint8_t, self, SH_AREA));
    live_add(self);
    static uint32_t s_n;
    if (++s_n <= 30)
        logf("okport: patch %u (uShell054) at %d %d %d area %u, efx %x", FIELD(uint32_t, self, P_SERIAL),
             (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2], FIELD(uint8_t, self, SH_AREA),
             (uint32_t)FIELD(void *, self, P_EFX0));
    return 1;
}

/* slot 9 = 4U 0xc92ab4 */
static void p_move(void *self)
{
    fx_poll(&FIELD(void *, self, P_EFX0));                                   /* before any return / kill (0.6.2) */
    fx_poll(&FIELD(void *, self, P_EFX1));
    okShellMove(self);
    if (!shell_live(self) || FIELD(uint8_t, self, P_STATE) != 1) return;
    void *owner = shell_owner(self);
    float dt = shell_dt(self), *life = &FIELD(float, self, P_LIFE), *age = &FIELD(float, self, P_AGE);
    *life += dt;
    *age += dt;
    if (!owner) { p_end(self, "owner gone"); return; }
    if (FIELD(uint8_t, self, P_ENDREQ)) { p_end(self, "replaced by a new patch (7/57)"); return; }
    if (*life >= 1090.0f) { p_end(self, "clock 1090"); return; }
    const float *pos = VEC(self, SH_POS);
    uint32_t area = FIELD(uint8_t, self, SH_AREA);
    if (FIELD(uint8_t, self, P_STEP) == 0) {
        if (*age < 70.0f) return;
        FIELD(uint8_t, self, P_STEP) = 1;
        float rot[3];
        rot_of(self, rot);
        FIELD(void *, self, P_EFX1) = efx_world(owner, OK_EFX_PATCH, pos, rot);  /* 0xc92c58: 46/10 em035_200 */
        shell_snd_pos(owner, 217, pos, area);
        *age = 0.0f;
        return;
    }
    if (FIELD(uint8_t, self, P_STEP) != 1) return;
    int over = *age >= 420.0f;                                               /* 0xc92b38: state 2, frame goes on */
    if (!FIELD(uint8_t, self, P_SND_ON) && *age > 30.0f) FIELD(uint8_t, self, P_SND_ON) = 1;
    if (shell_timer(self, &FIELD(float, self, P_SND_T)) && FIELD(uint8_t, self, P_SND_ON)) {
        FIELD(float, self, P_SND_T) = 60.0f;
        shell_snd_pos(owner, 213, pos, area);
    }
    if (over) p_end(self, "age 420");
}

static void *p_new(MtDTI *dti) { (void)dti; return shell_new(&s_cls054); }
static MtDTI *p_dti(void *self) { (void)self; return &s_cls054.dti; }
static void p_delete(void *self)
{
    live_del(self);
    p_fx_off(self);
    shell_free(&s_cls054, self);
}

void *ok_patch_post(void *owner, const float *pos, const uint32_t *angles)
{
    if (!pos || !owner) return 0;
    if (!s_cls054.registered)
        shell_register(&s_cls054, &ok_shells, "uShellOk054", P_SIZE, p_new, p_delete, p_dti, p_move, p_setup, p_kill);
    void *param = shell_param(&ok_shells, owner, "patch");
    if (!param) return 0;
    void *shell = shell_new(&s_cls054);
    if (!shell) { shell_param_free(param); return 0; }
    FIELD(uint8_t, shell, P_AREA) = FIELD(uint8_t, owner, OK_EN_AREA);     /* 0xc92f04: the owner's W+0x14c */
    float *st = VEC(shell, P_START);
    for (int i = 0; i < 3; i++) st[i] = pos[i];
    for (int i = 0; i < 3; i++) FIELD(uint32_t, shell, P_ANG + 4 * i) = angles ? angles[i] & 0xffff : 0;
    FIELD(uint32_t, shell, P_SERIAL) = ++s_serial054;
    return shell_start(&ok_shells, shell, param, "patch");
}

static int is_live(void *s)
{
    if (!s) return 0;
    for (int i = 0; i < OK_LIVE_MAX; i++) if (s_live[i] == s) return shell_live(s);
    return 0;
}

/* ================================================================ posters (hooks) ============================== */

/* 4U 0x7ec3c0..0x7ec3ec: the strike's post (kinds 0..11, 14.. here; 12 / 13 at their ray's end) */
static void strike(void *self, uint32_t sub, const float *pos, const uint32_t *ang, uint32_t kind)
{
    void *s = ok_strike_post(self, sub, pos, ang, FIELD(uint8_t, self, OK_EN_AREA));
    static uint32_t s_n;
    if (++s_n <= 40)
        logf("okport: strike post kind %u sub %u (action %u/%u) at %d %d %d -> %x", kind, sub,
             FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM), (int32_t)pos[0], (int32_t)pos[1],
             (int32_t)pos[2], (uint32_t)s);
}

/* hook em011_01_spost: GU 0xd70b9c (mid, returns 0) */
int em011_01_spost_c(uint32_t *regs)
{
    uint8_t *sp = (uint8_t *)regs + 32;
    void *self = FIELD(void *, sp, 0x1c);
    if (!ok_is_oroshi(self)) return 0;
    uint8_t *req = FIELD(uint8_t *, self, OK_W_REQ);
    if (!req) return 0;
    uint32_t kind = FIELD(uint8_t, req, 0x21);
    if (kind == 12 || kind == 13) return 0;                 /* their post is at 0xd70f8c; here = the ray missed */
    static const uint32_t zero[3] = {0, 0, 0};
    strike(self, 0, (const float *)(sp + 0xd0), zero, kind);
    return 0;
}

/* hook em011_01_sray: GU 0xd70f8c (mid, returns 0): kinds 12 / 13 hit the ground; euler angles (radians) at sp+32 */
int em011_01_sray_c(uint32_t *regs)
{
    uint8_t *sp = (uint8_t *)regs + 32;
    void *self = FIELD(void *, sp, 0x1c);
    if (!ok_is_oroshi(self)) return 0;
    uint8_t *req = FIELD(uint8_t *, self, OK_W_REQ);
    uint32_t ang[3];
    for (int i = 0; i < 3; i++)
        ang[i] = (uint32_t)(int32_t)(FIELD(float, sp, 0x20 + 4 * i) * 10430.378f + 0.5f) & 0xffff;   /* 0x7ec238.. */
    strike(self, 2, (const float *)(sp + 0xd0), ang, req ? FIELD(uint8_t, req, 0x21) : 255);
    return 0;
}

/* the two kept patches per monster (4U request record +0x4c / +0x50) */
typedef struct { void *self; void *p[2]; } ok_patches;
static ok_patches s_pp[4];
static uint32_t s_pp_next, s_pp_quest = 0xffffffffu;

static ok_patches *patches_of(void *self)
{
    if (port_quest_id() != s_pp_quest) {
        for (int i = 0; i < 4; i++) s_pp[i] = (ok_patches){0, {0, 0}};
        s_pp_quest = port_quest_id();
    }
    for (int i = 0; i < 4; i++) if (s_pp[i].self == self) return &s_pp[i];
    ok_patches *p = &s_pp[s_pp_next++ & 3];
    *p = (ok_patches){self, {0, 0}};
    return p;
}

/* ---- the patch on the local hunter: Snowman (0.8.0) ----
 * 4U (C): the hunter's per-frame function 0xb2f73c, block 0xb30530..0xb306ec, for the local hunter only (0xd04fbc):
 *   skip while snowed (status S+0x224 > 0) or in a snowman action (kind 6: 39, 40, 42..47, 63);
 *   0x689b94: any em 35 whose 0xd01724 finds one of its two kept patches (request +0x4c / +0x50) with 0xd10680: patch
 *     state 1, step 1 (70 frames in), the hunter's area, |hunter - patch|^2 <= 360000 (600 units, x y z);
 *   outside every patch: timer S+556 = 0. Inside: S+0x319 set, kind 2 action 13 (0xd057b4), kind 8 (0xb4f698) or HP
 *   <= 0 -> timer 0; skill 251 Negate Mud/Snow or the flags 0x1000000 / 0x2000000 (0xb3b2c0) -> nothing; else
 *   timer += dt (0xb052c4) and above 60 (0xb301bc): S+0x224 = 1, S+552 = 1800, timer 0, action (6, 0, 0) (0xb23c98).
 * GU (C unless marked): its kinds are 1 << 4U's (64 = 4U 6, 4 = 2, 0x100 = 8); snow flag pl+0x2924, duration +0x2928
 *   (its action 39 sets 1800 too, 0x1629a30); 0x2a0124 = the snowed / snowman-action test (list 39, 40, 42..47, 63);
 *   its own snow reaction (damage reaction 0x2ee508 case 21, 0x2eed3c) guards with skills 15 and 0x142, vt+0x208 with
 *   0x1000000 / 0x2000000 and vt+0x1b0(pl, -, 0, 128) before +0x2924 = 1: those guards stand for 4U's skill 251 and
 *   0xb3b2c0 here (GU's rules, as the tar port takes GU's web rules); +0x3274 = 4U S+0x319 (cleared together by GU
 *   0x2f70f0 = 4U 0xb2b300, S); kind 0x100 test 0x2a67f4; HP s16 +0x13d6; position +0x40; area +0x1054; dt +0x1c
 *   (0x53aa70 = 4U 0xb052c4); action start 0x2831e0(pl, kind, action, flags) -> vt+0x2f8 with GU's network action
 *   message (S). 4U's (6, 0) is not GU's (64, 0): that one is only a fall and the snowman never came (test 1,
 *   2026-12-19). GU starts its snowman where its neutral picker does for +0x2924 >= 1 (0x2adce8): (64, 39) with
 *   +0x13cc bit 0 (0x27bcd0), else (64, 40); both run the snow handler 0x2bf3ac (kind-64 table 0x2b9ac0, C).
 *   GU's hunter has no such block (no partner of 0xb30530): it runs here, once per frame from Oroshi's slot 130
 *   (several Oroshi: one of them, the first to call), not as a hook in GU's 4 KB per-frame hunter function
 *   0x2a49c0 (MHGU Recomp would interpret it). NOT ported: 4U 0xd01724's monster byte W+0x143 test (not traced,
 *   G: a live flag; a patch ends with its owner anyway). */
#define PL_POS        0x40      /* float x, y, z (em092_rope.c, C) [4U [e30]+0x10] */
#define PL_DT         0x1c      /* float frame delta (0x53aa70) */
#define PL_AREA       0x1054    /* u8 [4U [e30]+0x9] */
#define PL_HP         0x13d6    /* s16 [4U [e30]+0x34c] */
#define PL_KIND       0x2506    /* u16 action kind (1 << 4U kind) */
#define PL_ACTION     0x250a    /* u16 action number */
#define PL_SNOW       0x2924    /* s32 snowman [4U S+0x224] */
#define PL_SNOW_TIME  0x2928    /* float snowman duration [4U S+552] */
#define PL_HOLD       0x3274    /* u8 [4U S+0x319] (S) */
#define PL_PICK       0x13cc    /* bit 0 picks snowman action 39 / 40 (GU 0x27bcd0) */
#define PATCH_R2      360000.0f /* 4U [0xd106e4] */
#define SNOW_AFTER    60.0f     /* 4U [0xb301bc] */
#define SNOW_TIME     1800.0f   /* 4U s17 of 0xb2f73c */
typedef int (*ok_pl_t)(void *pl);
#define okPlSnowed    FN(ok_pl_t, 0x2a0124)
#define okPlKind100   FN(ok_pl_t, 0x2a67f4)
typedef int (*ok_skill_t)(void *pl, uint32_t skill);
#define okPlSkill     FN(ok_skill_t, 0x2864c4)      /* [0xd04f5c] */
typedef void (*ok_act_t)(void *pl, uint32_t kind, uint32_t action, uint32_t flags);
#define okPlAction    FN(ok_act_t, 0x2831e0)        /* [0xb23c98] */
typedef int (*ok_vflag_t)(void *pl, uint32_t flag);
typedef int (*ok_v1b0_t)(void *pl, uint32_t a, uint32_t b, uint32_t c);
#define PL_VT(pl, off) ((*(void ***)(pl))[(off) / 4])

/* 4U 0x689b94 -> 0xd01724 -> 0xd10680: a kept patch of any Oroshi holds the point */
static int in_patch(const float *p, uint32_t area)
{
    if (port_quest_id() != s_pp_quest) return 0;
    for (int i = 0; i < 4; i++)
        for (int k = 0; k < 2; k++) {
            void *s = s_pp[i].p[k];
            if (!is_live(s) || FIELD(uint8_t, s, P_STATE) != 1 || FIELD(uint8_t, s, P_STEP) != 1 ||
                FIELD(uint8_t, s, SH_AREA) != area)
                continue;
            const float *q = VEC(s, SH_POS);
            float dx = q[0] - p[0], dy = q[1] - p[1], dz = q[2] - p[2];
            if (dx * dx + dy * dy + dz * dz <= PATCH_R2) return 1;
        }
    return 0;
}

static int snow_blocked(void *pl)   /* GU 0x2eed3c..0x2eedb8: GU's own snow guards (4U skill 251, 0xb3b2c0) */
{
    return okPlSkill(pl, 15) || okPlSkill(pl, 0x142) ||
           ((ok_vflag_t)PL_VT(pl, 0x208))(pl, 0x1000000) || ((ok_vflag_t)PL_VT(pl, 0x208))(pl, 0x2000000) ||
           ((ok_v1b0_t)PL_VT(pl, 0x1b0))(pl, 0, 0, 128);
}

void ok_patch_hunter_tick(void *self)
{
    static void *s_tick, *s_pl;
    static uint32_t s_calls, s_q = 0xffffffffu, s_n;
    static float s_t;                                     /* 4U S+556 */
    if (port_quest_id() != s_q) { s_q = port_quest_id(); s_tick = s_pl = 0; s_calls = 0; s_t = 0.0f; }
    if (self != s_tick) {                                 /* one Oroshi runs it; another takes over when it stops */
        if (s_tick && ++s_calls < 2) return;
        s_tick = self;
    }
    s_calls = 0;
    uint8_t *root = *(uint8_t **)PLAYER_ROOT, *pl = root ? *(uint8_t **)(root + 0x58) : 0;
    if (!pl) return;
    if (pl != s_pl) { s_pl = pl; s_t = 0.0f; }
    if (okPlSnowed(pl)) return;                                                  /* 0xb30544 / 0xb30558 */
    if (!in_patch(VEC(pl, PL_POS), FIELD(uint8_t, pl, PL_AREA))) { s_t = 0.0f; return; }   /* 0xb306e4 */
    uint32_t kind = FIELD(uint16_t, pl, PL_KIND), act = FIELD(uint16_t, pl, PL_ACTION);
    if (FIELD(uint8_t, pl, PL_HOLD) || (kind == 4 && act == 13) || okPlKind100(pl) || FIELD(int16_t, pl, PL_HP) <= 0) {
        s_t = 0.0f;                                                              /* 0xb30584..0xb3063c */
        return;
    }
    if (snow_blocked(pl)) return;                                                /* 0xb30640..0xb30684 */
    s_t += FIELD(float, pl, PL_DT);                                              /* 0xb30694 */
    if (s_t <= SNOW_AFTER) return;
    FIELD(int32_t, pl, PL_SNOW) = 1;                                             /* 0xb306b4 */
    FIELD(float, pl, PL_SNOW_TIME) = SNOW_TIME;
    s_t = 0.0f;
    uint32_t snow = (FIELD(uint32_t, pl, PL_PICK) & 1) ? 39 : 40;                 /* GU 0x2add00 */
    okPlAction(pl, 64, snow, 0);                                                 /* 0xb306d4: 4U (6, 0, 0) */
    if (++s_n <= 20)
        logf("okport: patch: local hunter snowed at %d %d %d (area %u), action 64/%u",
             (int32_t)FIELD(float, pl, PL_POS), (int32_t)FIELD(float, pl, PL_POS + 4),
             (int32_t)FIELD(float, pl, PL_POS + 8), FIELD(uint8_t, pl, PL_AREA), snow);
}

/* hook em011_01_patch: GU 0xd76354 (mid, r4 = this, returns 0) = 4U 0x7e9f18..0x7e9fd0 */
int em011_01_patch_c(uint32_t *regs)
{
    void *self = (void *)regs[R4];
    if (!ok_is_oroshi(self) || !okAtFrame2(self, 27.0f)) return 0;
    uint8_t *rec = FIELD(uint8_t *, self, EN_RECORD);
    if (!rec) return 0;
    ok_patches *pp = patches_of(self);
    for (int i = 0; i < 2; i++) if (!is_live(pp->p[i])) pp->p[i] = 0;   /* a dead one: its slot is empty */
    uint32_t slot = 0;
    if (pp->p[0]) {
        float best = FIELD(float, pp->p[0], P_LIFE) > 0.0f ? FIELD(float, pp->p[0], P_LIFE) : 0.0f;
        if (!pp->p[1]) slot = 1;
        else {
            if (FIELD(float, pp->p[1], P_LIFE) > best) slot = 1;
            FIELD(uint8_t, pp->p[slot], P_ENDREQ) = 1;                          /* 0x7e9f88 */
        }
    }
    uint32_t ang[3] = {0, FIELD(uint32_t, rec, REC_YAW) & 0xffff, 0};
    void *s = ok_patch_post(self, VEC(rec, OK_REC_TARGET), ang);
    pp->p[slot] = s;
    static uint32_t s_n;
    if (++s_n <= 30) logf("okport: 7/57 patch at the target (%d %d %d), slot %u -> %x",
                          (int32_t)FIELD(float, rec, OK_REC_TARGET), (int32_t)FIELD(float, rec, OK_REC_TARGET + 4),
                          (int32_t)FIELD(float, rec, OK_REC_TARGET + 8), slot, (uint32_t)s);
    return 0;
}
