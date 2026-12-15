/* em092_shell005.c: Dah'ren's tremor, 4U uShell005 subtype 9 (factory case 5 via 0x661d18; ctor 0xc59944, init
 * 0xc59698, per frame as Dalamadur's dala_shell005.c, same class). Posted by 7.9 (0x82db34, scale 6.8) and 7.10
 * (0x82de98, scale 4.0). C = read in 4U code, S = strong, G = guess.
 *
 * Ctor 0xc59944 (C): +0x270 = sizeFactor(owner) (0x923fc8) * scale (owner given, param byte 8 == 1, byte 0 == 0);
 * position = *pos; angles = owner W+424; area = owner W+0x14c; group from the request.
 * Init 0xc59698 (C): life +316 = 100; arm 0x9ab120(records 0x1025bc8, volumes 0x1025b58, record 9, a 5 (subs 5 / 9
 * / 13), b 2); +0x17c (slot scale) = +0x270; the stage-16 effect is for subs 0 / 11 / 12 only: none for 9; no sound.
 * Record 9 (C): window 0 .. 10, attack type 0x13, byte 0x1c = 1 (HDS: 6, build rule GU_HDS_1C).
 * Frame (C): owner gone -> end; life -= dt, <= 0 -> end; the window's end (10 frames) -> end.
 * No effect, no sound (C). */
#include "em092_shell.h"

typedef void (*shell_fn_t)(void *self);
#define shellMove      FN(shell_fn_t, 0x4a2304)   /* base slot 9: owner gone -> kill [4U state 3] */
typedef int (*shell_setup_t)(void *self, void *param);
#define shellSetup     FN(shell_setup_t, 0x43b4bc)
typedef float (*size_factor_t)(void *self);
#define sizeFactor     FN(size_factor_t, 0xbecf0)  /* = 4U 0x923fc8 (C, dala_shell005.c) */
#define SLOT_KILL      16
#define WINDOW_END     10.0f                       /* record 9: s16 +0 = 0, s16 +2 = 10 */

#define S_SUB     (SHELL_FIELDS + 0x00)   /* u8 [+0xfd] */
#define S_STATE   (SHELL_FIELDS + 0x01)   /* u8 0 new, 1 alive, 2 done [+0xf1] */
#define S_ARMED   (SHELL_FIELDS + 0x02)
#define S_LIFE    (SHELL_FIELDS + 0x04)   /* float [+316] */
#define S_SCALE   (SHELL_FIELDS + 0x08)   /* float size factor * scale [+0x270] */
#define S_SERIAL  (SHELL_FIELDS + 0x0c)
#define S_GROUP   (SHELL_FIELDS + 0x10)   /* u32 request group */
#define S_START   (SHELL_FIELDS + 0x14)   /* float[3] request position */
#define SHELL_SIZE (SHELL_FIELDS + 0x20)

#define VEC(p, off) (&FIELD(float, p, off))

static shcls_t s_cls;
static uint32_t s_serial;

static void s005_end(void *self, const char *why)
{
    static uint32_t s_n;
    if (++s_n <= 20) logf("dahport: tremor %u end: %s", FIELD(uint32_t, self, S_SERIAL), why);
    FIELD(uint8_t, self, S_STATE) = 2;
    VCALL0(self, SLOT_KILL);
}

static int s005_setup(void *self, void *param)
{
    if (shellSetup(self, param) != 1) return 0;
    void *owner = FIELD(void *, param, 0xc);
    uint8_t *rec = FIELD(uint8_t *, owner, EN_RECORD);
    FIELD(uint8_t, self, SH_AREA) = FIELD(uint8_t, owner, EN_AREA_B);
    float *p = VEC(self, SH_POS), *q = VEC(self, SH_POS2), *st = VEC(self, S_START);
    for (int i = 0; i < 3; i++) p[i] = q[i] = st[i];
    for (int i = 0; i < 3; i++) FIELD(uint32_t, self, SH_ANGLES + 4 * i) = FIELD(uint32_t, rec, REC_ANGLES + 4 * i);
    FIELD(uint8_t, self, S_STATE) = 1;
    FIELD(float, self, S_LIFE) = 100.0f;
    uint32_t sub = FIELD(uint8_t, self, S_SUB);
    if (shell_arm(&dah_shells, self, DAH_HDS_U005_9, (sub == 5 || sub == 9 || sub == 13) ? 5 : 7, 2,
                  FIELD(uint32_t, self, S_GROUP)))
        FIELD(uint8_t, self, S_ARMED) = 1;
    /* +0x17c = +0x270: the slot scale (times the value GU leaves there after arming, as dala_shell005.c) */
    FIELD(float, self, SH_ATK0 + ATK_F14) = FIELD(float, self, SH_ATK0 + ATK_F14) * FIELD(float, self, S_SCALE);
    static uint32_t s_n;
    if (++s_n <= 20)
        logf("dahport: tremor %u sub %u hit %u at %d %d %d area %u scale %d/1000", FIELD(uint32_t, self, S_SERIAL), sub,
             FIELD(uint8_t, self, S_ARMED), (int32_t)p[0], (int32_t)p[1], (int32_t)p[2], FIELD(uint8_t, self, SH_AREA),
             (int32_t)(FIELD(float, self, SH_ATK0 + ATK_F14) * 1000.0f));
    return 1;
}

static void s005_move(void *self)
{
    shellMove(self);                                        /* owner gone -> kill */
    if (!shell_live(self) || FIELD(uint8_t, self, S_STATE) != 1) return;
    if (!dah_shell_tracked_owner(self)) { s005_end(self, "owner gone"); return; }
    float *life = &FIELD(float, self, S_LIFE);
    *life -= shell_dt(self);
    if (*life <= 0.0f) { s005_end(self, "life out"); return; }
    if (100.0f - *life >= WINDOW_END) s005_end(self, "attack window over");
}

static void *s005_new(MtDTI *dti) { (void)dti; return shell_new(&s_cls); }
static MtDTI *s005_dti(void *self) { (void)self; return &s_cls.dti; }
static void s005_delete(void *self)
{
    dah_shell_untrack(self);
    shell_free(&s_cls, self);
}

void *dah_s005_post(void *owner, uint32_t sub, const float *pos, uint32_t group, float scale)
{
    static uint32_t s_n;
    if (sub != 9 || !owner || !pos) {
        if (++s_n <= 10) logf("dahport: tremor sub %u (pos %x): only sub 9 has hit data here, dropped", sub,
                              (uint32_t)pos);
        return 0;
    }
    if (!s_cls.registered)
        shell_register(&s_cls, &dah_shells, "uShellDah005", SHELL_SIZE, s005_new, s005_delete, s005_dti, s005_move,
                       s005_setup, 0);
    void *param = shell_param(&dah_shells, owner, "tremor");
    if (!param) return 0;
    void *shell = shell_new(&s_cls);
    if (!shell) { shell_param_free(param); return 0; }
    FIELD(uint8_t, shell, S_SUB) = (uint8_t)sub;
    FIELD(float, shell, S_SCALE) = sizeFactor(owner) * scale;   /* ctor 0xc59a20 */
    FIELD(uint32_t, shell, S_GROUP) = group;
    float *st = VEC(shell, S_START);
    st[0] = pos[0]; st[1] = pos[1]; st[2] = pos[2];
    FIELD(uint32_t, shell, S_SERIAL) = ++s_serial;
    dah_shell_track(shell, owner);
    void *sh = shell_start(&dah_shells, shell, param, "tremor");
    if (!sh) dah_shell_untrack(shell);
    return sh;
}
