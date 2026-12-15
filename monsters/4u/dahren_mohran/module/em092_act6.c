/* em092_act6.c: action category 6 of uEm092_00 (Dah'ren Mohran = 4U uEm046), the scripted / state actions: 4U
 * dispatcher 0x832358 and every handler it reaches, in 4U call order with 4U frames / timers / constants.
 * Marks: C = read in code, S = strong, G = guess. 4U addresses in brackets.
 *
 * Mappings used here beyond game.h / em092.h (C unless marked):
 *   4U 0x911ad0 (setTargetMode(4) + setAction(0, 7, mode 2) unless category 11, think request) = GU slot 250 (base
 *     0x753ec; Monoblos em007_01_mv_h.c / em092_act7a.c SLOT_ACTION_END_7), "end7" below.
 *   4U 0x91ad14 (layer-0 blend frames this+644 > 0) = GU 0xb0a8c (this+0x4f4 > 0), same body.
 *   4U 0x955478 (W+408 += W+352 * this+20) = GU 0x7b5f8 (rec+0x40 += rec+0x10 * this+28), same body.
 *   4U 0x82b3ec (u16 lerp by this+656 / this+660) and 0x940a9c / 0x94a1c8 / 0xbe1de0 / 0xbe1f4c (root motion from
 *     Hermite curve tables) are ported here from their 4U bodies; this+656 / +660 / +588 = GU this+0x500 / +0x504 /
 *     +0x4bc (S: same offsets inside the layer, 4U layer this+576 = GU this+0x4b0, game.h MOT_BLEND / MOT_SPEED).
 *   4U W+568 (target slot 2 .x, a "distance left" float here) = rec+496 = REC_TARGET + 32 (S: slot arrays, game.h).
 *   4U W+0x978 (u8) = rec+0x918 (S: monsters/4u/desert_seltas/module/seltas.c, GU 12/1 0xfdc218 vs 4U 12/1 0x777c6c).
 *   4U W+0x1d9 (u8 controlled) = this+0x7420 EN_CONTROLLED (game.h).
 *   4U 0x568c8c / 0x568bf0 / 0x568bb8 (atan / sin / cos on u16 angles) = GU libm atan2f / sinf / cosf (S, monoblos
 *     em007_01.h atan_u16, em092_act7a.c).
 * Float compares that 4U does on the raw bits (`cmp` of W+0x180 / W+0x198 words) are written as float compares: the
 * same result for every non-NaN value.
 * Not ported (4U-only, logged with dah_stub): HUD QDialog 11 (GU's QuestDialog has no "final showdown" line: 11 =
 * "%d monster(s) left!"), the prologue branches (sQuest+0xad64 & 0x800, dah_prologue() = 0 in the ported quests). */
#include "game.h"
#include "util.h"
#include "em092.h"

#define SLOT_END7     250        /* 4U 0x911ad0 */
typedef int (*isBlending_t)(void *self);
#define isBlending    FN(isBlending_t, 0xb0a8c)    /* [0x91ad14] */
typedef void (*posStep_t)(void *self);
#define posStep       FN(posStep_t, 0x7b5f8)       /* [0x955478] */
#define REC_LEFT      (REC_TARGET + 32)            /* float [4U W+568] */
#define REC_W978      0x918                        /* u8 [4U W+0x978] */
#define MOT_END       0x504                        /* float [4U this+660] */
#define MOT_FLAGS     0x4bc                        /* u32 layer-0 flags [4U this+588] */

#define LEFT(self)    FIELD(float, REC(self), REC_LEFT)
#define TGT(self)     ((float *)(REC(self) + REC_TARGET))   /* [4U W+536] */
#define AIMW(self)    FIELD(float, REC(self), REC_AIM_W)    /* [4U W+916] */
#define DT(self)      FIELD(float, self, EN_DT)             /* [4U this+20] */
#define WV(self, off) (&DAH_W(float, self, off))            /* class vec3 W+off */

/* ---- small 4U helpers ---- */
static float vsqrt(float x)
{
    float r;
    __asm__("vsqrt.f32 %0, %1" : "=t"(r) : "t"(x));    /* 4U vsqrt.f32 (no libm sqrtf in the module) */
    return r;
}

static uint32_t atan_u16(float y, float x)                /* 4U 0x568c8c(s0, s1) */
{
    return (uint32_t)(int32_t)(atan2f_gu(y, x) * 10430.378f + 0.5f) & 0xffff;
}

static void sincos_u16(uint32_t a, float *s, float *c)    /* 4U 0x568bf0 / 0x568bb8 */
{
    float r = (float)(a & 0xffff) * (6.28318531f / 65536.0f);
    *s = sinf_gu(r);
    *c = cosf_gu(r);
}

static void end7(void *self) { VCALL0(self, SLOT_END7); }   /* 4U b 0x911ad0 */

static void flags_ab(void *self)                          /* 4U bl 0x922cd8; bl 0x93c6c8 */
{
    sleepFlagA(self);
    sleepFlagB(self);
}

/* 4U: [vertSet(-2200)]; setTargetMode(4); setActionW(6, 9) 0x935ac8; thinkRequest(0) 0x927730 */
static void chain69(void *self, int vert)
{
    if (vert) vertSet(self, -2200.0f);
    setTargetMode(self, 4);
    setActionW(self, 6, 9);
    thinkRequest(self, 0);
}

/* 4U inline: horizontal distance to target slot 0 (y term 0 * 0) */
static float tgt_dist(void *self)
{
    float *p = POS(self), *t = TGT(self);
    float dx = t[0] - p[0], dz = t[2] - p[2];
    return vsqrt(dx * dx + 0.0f * 0.0f + dz * dz);
}

/* 4U inline: a = 0x568c8c(pos.x - tgt.x, pos.z - tgt.z); W+352 = (0, 0, -s) rotated by a (x' = c x + s z,
 * z' = c z - s x) */
static void swim_vel(void *self, float s)
{
    float *p = POS(self), *t = TGT(self), *v = VEL(self);
    uint32_t a = atan_u16(p[0] - t[0], p[2] - t[2]);
    float sn, cs;
    v[0] = 0.0f;
    v[1] = 0.0f;
    v[2] = -s;
    float vx = v[0], vz = v[2];
    sincos_u16(a, &sn, &cs);
    v[0] = cs * vx + sn * vz;
    v[2] = cs * vz - sn * vx;
}

/* 4U inline: W+408 += v * this+20 */
static void pos_add(void *self, const float *v)
{
    float *p = POS(self), dt = DT(self);
    p[0] += v[0] * dt;
    p[1] += v[1] * dt;
    p[2] += v[2] * dt;
}

/* 4U inline: W+568 -= |v| * this+20; 1 once it is <= 0 (bhi on > 0) */
static int left_done(void *self, const float *v)
{
    float l = vsqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]);
    LEFT(self) = LEFT(self) - l * DT(self);
    return !(LEFT(self) > 0.0f);
}

/* 4U 0x82b3ec(this, from, to): u16 from -> to by f = this+656 / this+660 */
static uint32_t lerp_u16(void *self, uint32_t from, uint32_t to)
{
    float f = FIELD(float, self, 0x500) / FIELD(float, self, MOT_END);
    float r;
    if (from < to) r = (float)from + (float)(to - from) * f;
    else r = (float)from - (float)(from - to) * f;
    return (uint32_t)r & 0xffff;
}

/* ---- 4U curve tables (Hermite keys, 4U 0xbe1de0): {value, s32 frame, in-tangent, out-tangent}, data from the
 * 4U tables named in each comment (header {u16 count, s16 cache, keys *}) ---- */
typedef struct { float v; int32_t f; float tin, tout; } dah_key;
typedef struct { const dah_key *k; uint32_t n; } curve4u;
#define CURVE(t) {t, sizeof(t) / sizeof((t)[0])}

static const dah_key k_fe95cc[19] = {   /* 4U 0xfe99c4 (header 0xfe95cc) */
    {0.0f, 0, 0.0f, 0.0f}, {0.0f, 56, 0.0f, 0.0f}, {5.23392677f, 63, 3.24909759f, 3.24909759f},
    {45.2640457f, 70, 7.6622262f, 7.6622262f}, {184.646194f, 84, 11.6385393f, 11.6385393f},
    {555.020935f, 112, 14.1644125f, 14.1644125f}, {953.594849f, 140, 13.9292383f, 13.9292383f},
    {1141.87476f, 154, 12.8197956f, 12.8197956f}, {1317.03687f, 168, 12.6440544f, 12.6440544f},
    {2065.5625f, 225, 13.2854986f, 13.2854986f}, {2430.97974f, 253, 12.6785603f, 12.6785603f},
    {2762.02832f, 281, 10.9643774f, 10.9643774f}, {3288.77563f, 337, 7.92243433f, 7.92243433f},
    {3865.00806f, 450, 2.2346282f, 2.2346282f}, {3903.02563f, 506, -0.882567227f, -0.882567227f},
    {3795.19409f, 562, -2.62752843f, -2.62752843f}, {3646.90332f, 618, -2.32754946f, -2.32754946f},
    {3572.66357f, 675, 0.0f, 0.0f}, {3572.66357f, 900, 0.0f, 0.0f},
};
static const dah_key k_fe95d4[40] = {   /* 4U 0xfe9af4 (header 0xfe95d4) */
    {0.0f, 0, 0.0f, 0.0f}, {0.0f, 56, 0.0f, 0.0f}, {3.93626595f, 63, 2.44356728f, 2.44356728f},
    {34.043045f, 70, 5.76295233f, 5.76295233f}, {138.883377f, 84, 8.75483894f, 8.75483894f},
    {417.537567f, 112, 10.6587114f, 10.6587114f}, {717.552368f, 140, 10.4888897f, 10.4888897f},
    {859.373779f, 154, 9.66035748f, 9.66035748f}, {928.138733f, 161, 10.8496771f, 10.8496771f},
    {1004.92444f, 168, 11.0801296f, 11.0801296f}, {1651.53271f, 225, 11.0378036f, 11.0378036f},
    {2190.6936f, 281, 7.70890999f, 7.70890999f}, {2554.85522f, 337, 5.06822252f, 5.06822252f},
    {2619.77832f, 351, 4.19195843f, 4.19195843f}, {2647.48779f, 358, 3.80974889f, 3.80974889f},
    {2651.35181f, 359, 3.65229583f, 3.65229583f}, {2654.7915f, 361, -0.0034114907f, -0.0034114907f},
    {2654.68188f, 365, -0.0671279207f, -0.0671279207f}, {2622.98364f, 393, -2.89270163f, -2.89270163f},
    {2453.88477f, 421, -9.88174725f, -9.88174725f}, {2281.3457f, 435, -15.04813f, -15.04813f},
    {1994.33154f, 450, -22.8145981f, -22.8145981f}, {370.22348f, 506, -29.2255344f, -29.2255344f},
    {-611.665649f, 562, 0.0384461768f, 0.0384461768f}, {-20.2913227f, 618, 14.9183197f, 14.9183197f},
    {330.104919f, 646, 8.57673264f, 8.57673264f}, {406.612762f, 660, 1.96631515f, 1.96631515f},
    {382.093079f, 675, -4.1921525f, -4.1921525f}, {316.830231f, 689, -3.96596885f, -3.96596885f},
    {313.195923f, 690, -5.14188051f, -5.14188051f}, {297.49234f, 692, -8.94169235f, -8.94169235f},
    {261.351074f, 696, -9.2849617f, -9.2849617f}, {194.30687f, 703, -9.77068615f, -9.77068615f},
    {-47.6376114f, 731, -5.97772455f, -5.97772455f}, {-96.6573639f, 745, -0.660007f, -0.660007f},
    {-94.9011078f, 759, 0.594721735f, 0.594721735f}, {-58.5505676f, 787, 1.85557246f, 1.85557246f},
    {58.817543f, 843, 1.75254035f, 1.75254035f}, {90.8428116f, 871, 0.388745278f, 0.388745278f},
    {91.9265366f, 900, -4.33186324e-06f, 0.0f},
};
static const dah_key k_fe95dc[21] = {   /* 4U 0xfe9d74 (header 0xfe95dc) */
    {0.0f, 0, 0.0f, 0.0f}, {0.0f, 56, 0.0f, 0.0f}, {-3.96325397f, 63, -2.60170913f, -2.60170913f},
    {-41.203949f, 70, -7.83214331f, -7.83214331f}, {-204.707748f, 84, -14.7244339f, -14.7244339f},
    {-654.657898f, 112, -14.2347021f, -14.2347021f}, {-695.656799f, 115, -13.0533943f, -13.0533943f},
    {-740.353027f, 119, -10.6976299f, -10.6976299f}, {-816.477112f, 126, -11.0478668f, -11.0478668f},
    {-975.655701f, 140, -11.6758118f, -11.6758118f}, {-1317.03687f, 168, -12.6440544f, -12.6440544f},
    {-2065.5625f, 225, -13.2854986f, -13.2854986f}, {-2430.97974f, 253, -12.6785603f, -12.6785603f},
    {-2762.02832f, 281, -10.9643774f, -10.9643774f}, {-3288.77563f, 337, -7.92243433f, -7.92243433f},
    {-3865.00806f, 450, -2.2346282f, -2.2346282f}, {-3903.02563f, 506, 0.882567227f, 0.882567227f},
    {-3795.19409f, 562, 2.62752843f, 2.62752843f}, {-3646.90332f, 618, 2.32754946f, 2.32754946f},
    {-3572.66357f, 675, 0.0f, 0.0f}, {-3572.66357f, 900, 0.0f, 0.0f},
};
static const dah_key k_fe95e4[39] = {   /* 4U 0xfe9ec4 (header 0xfe95e4) */
    {0.0f, 0, 0.0f, 0.0f}, {0.0f, 56, 0.0f, 0.0f}, {2.75525522f, 63, 1.80873275f, 1.80873275f},
    {28.6466599f, 70, 5.44548035f, 5.44548035f}, {142.341599f, 84, 10.2401934f, 10.2401934f},
    {455.432922f, 112, 9.91448879f, 9.91448879f}, {578.3349f, 126, 8.92399025f, 8.92399025f},
    {709.988037f, 140, 9.84893608f, 9.84893608f}, {1004.92444f, 168, 11.0801296f, 11.0801296f},
    {1651.53271f, 225, 11.0378036f, 11.0378036f}, {2190.6936f, 281, 7.70890999f, 7.70890999f},
    {2554.85522f, 337, 5.06822252f, 5.06822252f}, {2619.77832f, 351, 4.19195843f, 4.19195843f},
    {2647.48779f, 358, 3.80974889f, 3.80974889f}, {2651.35181f, 359, 3.65229583f, 3.65229583f},
    {2654.7915f, 361, -0.0034114907f, -0.0034114907f}, {2654.68188f, 365, -0.0671279207f, -0.0671279207f},
    {2622.98364f, 393, -2.89270163f, -2.89270163f}, {2453.88477f, 421, -9.88174725f, -9.88174725f},
    {2281.3457f, 435, -15.04813f, -15.04813f}, {1994.33154f, 450, -22.8145981f, -22.8145981f},
    {370.22348f, 506, -29.2255344f, -29.2255344f}, {-611.665649f, 562, 0.0384461768f, 0.0384461768f},
    {-20.2913227f, 618, 14.9183197f, 14.9183197f}, {330.104919f, 646, 8.57673264f, 8.57673264f},
    {406.612762f, 660, 1.96631515f, 1.96631515f}, {382.093079f, 675, -4.1921525f, -4.1921525f},
    {316.830231f, 689, -3.96596885f, -3.96596885f}, {313.195923f, 690, -5.14188051f, -5.14188051f},
    {297.49234f, 692, -8.94169235f, -8.94169235f}, {261.351074f, 696, -9.2849617f, -9.2849617f},
    {194.30687f, 703, -9.77068615f, -9.77068615f}, {-47.6376114f, 731, -5.97772455f, -5.97772455f},
    {-96.6573639f, 745, -0.660007f, -0.660007f}, {-94.9011078f, 759, 0.594721735f, 0.594721735f},
    {-58.5505676f, 787, 1.85557246f, 1.85557246f}, {58.817543f, 843, 1.75254035f, 1.75254035f},
    {90.8428116f, 871, 0.388745278f, 0.388745278f}, {91.9265366f, 900, -4.33186324e-06f, 0.0f},
};
static const dah_key k_fe95ec[35] = {   /* 4U 0xfea134 (header 0xfe95ec) */
    {0.0f, 0, 0.0f, 0.0f}, {0.0f, 56, 0.0f, 0.0f}, {8.41873264f, 70, 1.60322261f, 1.60322261f},
    {42.062748f, 84, 3.04520655f, 3.04520655f}, {137.098648f, 112, 3.11642098f, 3.11642098f},
    {156.028549f, 119, 1.55093968f, 1.55093968f}, {166.488083f, 126, 1.4333961f, 1.4333961f},
    {184.52507f, 140, 1.12739754f, 1.12739754f}, {204.437912f, 168, 0.231755659f, 0.231755659f},
    {193.978073f, 196, -1.04207945f, -1.04207945f}, {179.87883f, 210, -0.705112755f, -0.705112755f},
    {171.603104f, 225, -0.529431283f, -0.529431283f}, {138.518402f, 253, -2.28774667f, -2.28774667f},
    {95.0741272f, 267, -3.585711f, -3.585711f}, {45.6998978f, 281, -3.48751616f, -3.48751616f},
    {-158.180542f, 337, -4.03147364f, -4.03147364f}, {-282.938904f, 365, -4.99855709f, -4.99855709f},
    {-449.532501f, 393, -7.2808218f, -7.2808218f}, {-568.830811f, 407, -10.3037968f, -10.3037968f},
    {-751.393311f, 421, -15.4226341f, -15.4226341f}, {-1286.43457f, 450, -20.3350372f, -20.3350372f},
    {-1851.68872f, 478, -19.1044846f, -19.1044846f}, {-2101.53955f, 492, -16.3328609f, -16.3328609f},
    {-2300.90308f, 506, -12.1084595f, -12.1084595f}, {-2560.61304f, 534, -7.4673605f, -7.4673605f},
    {-2611.6582f, 541, -6.6973958f, -6.6973958f}, {-2646.3689f, 548, -3.46504521f, -3.46504521f},
    {-2672.64062f, 562, -1.23978353f, -1.23978353f}, {-2696.14136f, 576, -1.8065027f, -1.8065027f},
    {-2721.56836f, 590, -1.82454908f, -1.82454908f}, {-2772.89282f, 618, -1.8359884f, -1.8359884f},
    {-2875.96069f, 675, -1.75770593f, -1.75770593f}, {-3046.89844f, 787, -1.19669783f, -1.19669783f},
    {-3069.43091f, 843, -0.155508906f, -0.155508906f}, {-3050.0f, 900, 0.0193816144f, 0.0f},
};
static const dah_key k_fe95f4[32] = {   /* 4U 0xfea364 (header 0xfe95f4) */
    {0.0f, 0, 0.0f, 0.0f}, {0.0f, 56, 0.0f, 0.0f}, {2.37820578f, 63, 1.56203806f, 1.56203806f},
    {24.7842426f, 70, 4.72018194f, 4.72018194f}, {123.861397f, 84, 8.9697361f, 8.9697361f},
    {404.049438f, 112, 9.20191193f, 9.20191193f}, {461.376892f, 119, 6.01455212f, 6.01455212f},
    {504.10376f, 126, 6.19309425f, 6.19309425f}, {593.304077f, 140, 6.54970741f, 6.54970741f},
    {786.660583f, 168, 7.26119852f, 7.26119852f}, {1250.0343f, 225, 9.20715046f, 9.20715046f},
    {1520.24768f, 253, 9.77518749f, 9.77518749f}, {1653.81409f, 267, 10.0393286f, 10.0393286f},
    {1794.22913f, 281, 9.67246628f, 9.67246628f}, {2293.27441f, 337, 7.87775517f, 7.87775517f},
    {2643.0979f, 393, 4.29127264f, 4.29127264f}, {2728.21313f, 421, 1.68197334f, 1.68197334f},
    {2735.44604f, 450, -0.89064455f, -0.89064455f}, {2581.99805f, 506, -4.55737114f, -4.55737114f},
    {2431.89893f, 534, -6.12040329f, -6.12040329f}, {2242.43896f, 562, -7.13087511f, -7.13087511f},
    {2222.79517f, 565, -6.54492712f, -6.54492712f}, {2192.11133f, 569, -8.12749767f, -8.12749767f},
    {2135.29492f, 576, -8.11126709f, -8.11126709f}, {2021.44812f, 590, -8.17392254f, -8.17392254f},
    {1786.68408f, 618, -8.675457f, -8.675457f}, {1283.24512f, 675, -8.83939075f, -8.83939075f},
    {1160.94458f, 689, -8.38852119f, -8.38852119f}, {1050.59399f, 703, -7.42480326f, -7.42480326f},
    {863.446655f, 731, -6.02472305f, -6.02472305f}, {584.53717f, 787, -4.03240776f, -4.03240776f},
    {340.0f, 900, -0.073273994f, 0.0f},
};
static const dah_key k_fe95fc[34] = {   /* 4U 0xfea564 (header 0xfe95fc) */
    {0.0f, 0, 0.0f, 0.0f}, {0.0f, 56, 0.0f, 0.0f}, {-9.02805424f, 70, -1.71405995f, -1.71405995f},
    {-44.6920204f, 84, -3.20131612f, -3.20131612f}, {-141.175415f, 112, -2.9778893f, -2.9778893f},
    {-166.488083f, 126, -1.4333961f, -1.4333961f}, {-184.52507f, 140, -1.12739754f, -1.12739754f},
    {-204.437912f, 168, -0.231755659f, -0.231755659f}, {-193.978073f, 196, 1.04207945f, 1.04207945f},
    {-179.87883f, 210, 0.705112755f, 0.705112755f}, {-171.603104f, 225, 0.529431283f, 0.529431283f},
    {-138.518402f, 253, 2.28774667f, 2.28774667f}, {-95.0741272f, 267, 3.585711f, 3.585711f},
    {-45.6998978f, 281, 3.48751616f, 3.48751616f}, {158.180542f, 337, 4.03147364f, 4.03147364f},
    {282.938904f, 365, 4.99855709f, 4.99855709f}, {449.532501f, 393, 7.2808218f, 7.2808218f},
    {568.830811f, 407, 10.3037968f, 10.3037968f}, {751.393311f, 421, 15.4226341f, 15.4226341f},
    {1286.43457f, 450, 20.3350372f, 20.3350372f}, {1851.68872f, 478, 19.1044846f, 19.1044846f},
    {2101.53955f, 492, 16.3328609f, 16.3328609f}, {2300.90308f, 506, 12.1084595f, 12.1084595f},
    {2560.61304f, 534, 7.4673605f, 7.4673605f}, {2611.6582f, 541, 6.6973958f, 6.6973958f},
    {2646.3689f, 548, 3.46504521f, 3.46504521f}, {2672.64062f, 562, 1.23978353f, 1.23978353f},
    {2696.14136f, 576, 1.8065027f, 1.8065027f}, {2721.56836f, 590, 1.82454908f, 1.82454908f},
    {2772.89282f, 618, 1.8359884f, 1.8359884f}, {2875.96069f, 675, 1.75770593f, 1.75770593f},
    {3046.89844f, 787, 1.19669783f, 1.19669783f}, {3069.43091f, 843, 0.155508906f, 0.155508906f},
    {3050.0f, 900, -0.0193816144f, 0.0f},
};
static const dah_key k_fe9604[38] = {   /* 4U 0xfea784 (header 0xfe9604) */
    {0.0f, 0, 0.0f, 0.0f}, {0.0f, 56, 0.0f, 0.0f}, {2.54294896f, 63, 1.66883981f, 1.66883981f},
    {26.4028263f, 70, 5.01332426f, 5.01332426f}, {130.743362f, 84, 9.36856842f, 9.36856842f},
    {413.437469f, 112, 8.74415302f, 8.74415302f}, {438.50589f, 115, 7.15660191f, 7.15660191f},
    {463.496918f, 119, 6.27399588f, 6.27399588f}, {507.736267f, 126, 6.36581087f, 6.36581087f},
    {598.142578f, 140, 6.54936075f, 6.54936075f}, {786.660583f, 168, 6.93034363f, 6.93034363f},
    {1000.85596f, 196, 8.135849f, 8.135849f}, {1250.0343f, 225, 8.92992496f, 8.92992496f},
    {1520.24768f, 253, 9.60187531f, 9.60187531f}, {1654.09387f, 267, 10.1730967f, 10.1730967f},
    {1794.22913f, 281, 9.23291111f, 9.23291111f}, {2293.27441f, 337, 7.58625889f, 7.58625889f},
    {2643.0979f, 393, 5.12226915f, 5.12226915f}, {2728.21313f, 421, 2.25304008f, 2.25304008f},
    {2741.04688f, 435, 0.0120465858f, 0.0120465858f}, {2740.07153f, 442, -0.321967483f, -0.321967483f},
    {2735.44604f, 450, -1.44307423f, -1.44307423f}, {2684.42627f, 478, -2.43667102f, -2.43667102f},
    {2639.21045f, 492, -3.68646622f, -3.68646622f}, {2581.99805f, 506, -5.67138624f, -5.67138624f},
    {2414.56152f, 534, -6.11823177f, -6.11823177f}, {2242.43896f, 562, -6.13420248f, -6.13420248f},
    {2135.14282f, 576, -8.14098644f, -8.14098644f}, {2020.79565f, 590, -8.20704746f, -8.20704746f},
    {1786.68408f, 618, -8.56573391f, -8.56573391f}, {1283.24512f, 675, -8.83810711f, -8.83810711f},
    {1050.59399f, 703, -7.12626171f, -7.12626171f}, {863.446655f, 731, -6.08024788f, -6.08024788f},
    {710.190186f, 759, -4.98547935f, -4.98547935f}, {584.53717f, 787, -3.61377668f, -3.61377668f},
    {408.22818f, 843, -2.66146803f, -2.66146803f}, {358.985077f, 871, -1.46255624f, -1.46255624f},
    {340.0f, 900, -0.0284612887f, 0.0f},
};
static const curve4u c_fe95cc = CURVE(k_fe95cc), c_fe95d4 = CURVE(k_fe95d4), c_fe95dc = CURVE(k_fe95dc),
                     c_fe95e4 = CURVE(k_fe95e4), c_fe95ec = CURVE(k_fe95ec), c_fe95f4 = CURVE(k_fe95f4),
                     c_fe95fc = CURVE(k_fe95fc), c_fe9604 = CURVE(k_fe9604);

/* 4U 0xbe1de0(mgr, table, t): before / after the keys the end key's value, at a key frame its value, else cubic
 * Hermite between keys i and i + 1 (out-tangent of i, in-tangent of i + 1, both per frame) */
static float curve_eval(const curve4u *c, float t)
{
    const dah_key *k = c->k;
    uint32_t n = c->n;
    if (!(t > (float)k[0].f)) return k[0].v;
    if (!(t < (float)k[n - 1].f)) return k[n - 1].v;
    uint32_t i = 0;
    while (i + 1 < n && !(t < (float)k[i + 1].f)) i++;
    if (t == (float)k[i].f) return k[i].v;
    /* 4U 0xbe1e78..0xbe1ecc operation order (inv = 1 / d) */
    float f0 = (float)k[i].f;
    float x = t - f0, inv = 1.0f / ((float)k[i + 1].f - f0);
    float x2 = x * x, inv2 = inv * inv, x3 = x2 * x;
    float a = x3 * inv2, b = (x2 * 3.0f) * inv2, xd = x2 * inv;
    float h11 = a - xd;
    float h10 = (h11 - xd) + x;
    float t2 = (a * 2.0f) * inv;
    float h00 = (t2 - b) + 1.0f;
    float h01 = b - t2;
    float r = h00 * k[i].v;
    r += k[i + 1].v * h01;
    r += k[i].tout * h10;
    r += k[i + 1].tin * h11;
    return r;
}

/* 4U 0xbe1f4c(mgr, table, t): the last key's frame when it is before t, else -1 */
static float curve_end(const curve4u *c, float t)
{
    float last = (float)c->k[c->n - 1].f;
    return last < t ? last : -1.0f;
}

/* 4U 0x940a9c(this, out, x, y, [sp] z) -> 0x94a1c8: unless layer flag 4, the frame is clamped to one before the
 * end of the first table given; out = curve(f + 1) - curve(f) per axis (no table: 0, the .bss default 0x10e6378),
 * out[3] = 0 */
static void root_motion(void *self, float *out, const curve4u *x, const curve4u *y, const curve4u *z)
{
    float f = motionFrame(self);
    if (!(FIELD(uint32_t, self, MOT_FLAGS) & 4)) {
        const curve4u *c = x ? x : y ? y : z;
        if (c) {
            float e = curve_end(c, f + 1.0f);
            if (e > 0.0f) f = e - 1.0f;
        }
    }
    float a0 = 0.0f, a1 = 0.0f, a2 = 0.0f, b0 = 0.0f, b1 = 0.0f, b2 = 0.0f;
    if (x) a0 = curve_eval(x, f);
    if (y) a1 = curve_eval(y, f);
    if (z) a2 = curve_eval(z, f);
    f += 1.0f;
    if (x) b0 = curve_eval(x, f);
    if (y) b1 = curve_eval(y, f);
    if (z) b2 = curve_eval(z, f);
    out[0] = b0 - a0;
    out[1] = b1 - a1;
    out[2] = b2 - a2;
    out[3] = 0.0f;
}

/* 4U 0x835cf8(this, s0): uShell020 via wrapper 0x6621a0 into W+0x20; one post at every rank = em092_move.c
 * dah_835cf8_post (the one copy) */
#define rearm020 dah_835cf8_post

/* 4U piecewise-linear curves (0xaac930 format: {frame, value}, negative frame ends) */
static const float k_fe9774[] = {0, 0, 300, 1, 500, 0, 645, -5, 720, -6, 780, -16, 880, -4, 1045, 0, 1200, 4, -1, 0};
static const float k_fe97c4[] = {0, 10, 100, 10, 200, 7, -1, 0};
static const float k_fe97e4[] = {0, 8, 70, 7, 170, 4, 210, 2.20000005f, 240, 1, 520, 0, -1, 0};

/* ================= handlers (r2 is never passed by 0x832358) ================= */

/* 0x82f0f8 (6.1 / 6.2 / 6.3 / 6.4 / 6.5 / 6.37): swim to the target point, speed table 0xfe981c[r1], ease-in over
 * 30 frames, aim layer 10 / 11 */
static void dah_h_82f0f8(void *self, uint32_t r1, uint32_t r2)
{
    static const float k_speed_fe981c[4] = {1.0f, 0.5f, 2.0f, 3.25f};
    (void)r2;
    switch (STEP(self)) {
    case 0:
        dah_begin(self);
        setTargetMode(self, 4);
        dah_motion_keep(self, 1, 1, 30.0f, 0.0f);
        vertSet(self, 630.0f);
        stopMove(self);
        LEFT(self) = tgt_dist(self);
        TIMER(self) = 30.0f;
        return;
    case 1: {
        float s = k_speed_fe981c[r1 & 3];
        if (!dah_timer(self)) s = (30.0f - TIMER(self)) * 0.0333333351f * s;
        swim_vel(self, s);
        aimSmooth(self, VEL(self)[0] * -0.2f, 0.5f);
        layer1Pair(self, 10, 11, (float)(int32_t)motionFrame(self), AIMW(self));
        pos_add(self, VEL(self));
        if (!left_done(self, VEL(self))) return;
        STEP(self)++;
        TIMER(self) = 30.0f;
        return;
    }
    case 2:
        aimSmooth(self, 0.0f, 0.01f);
        layer1Pair(self, 10, 11, (float)(int32_t)motionFrame(self), AIMW(self));
        if (dah_timer(self)) STEP(self)++;
        return;
    case 3:
        if (!isBlending(self)) end7(self);
        return;
    }
}

/* 0x82f428 (6.6 / 6.25): surface (motion 2), vertical curve 0xfe9774, r1 = 1 at motion speed 2 */
static void dah_h_82f428(void *self, uint32_t r1, uint32_t r2)
{
    (void)r2;
    if (STEP(self) == 0) {
        dah_begin(self);
        setTargetMode(self, 4);
        setMotionEx(self, 2, 1, 30.0f, 0.0f);
        vertSet(self, 630.0f);
        stopMove(self);
        if (r1 == 1) setMotionSpeed(self, 2.0f);
        return;
    }
    if (STEP(self) != 1) return;
    vertAccel(self, dah_curve_motion(self, k_fe9774));
    if (motionCheck(self, 1, 0, 370.0f, 0.0f)) flags_ab(self);
    if (isMotionEnd(self)) chain69(self, 1);
}

/* 0x82f570 (6.7): dive (motion 7 -> 9), vertical curves 0xfe97c4 / 0xfe97e4 */
static void dah_h_82f570(void *self, uint32_t r1, uint32_t r2)
{
    (void)r1;
    (void)r2;
    if (STEP(self) == 0) {
        dah_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 7, 0.0f, 0.0f);
        vertSet(self, -1930.0f);
        stopMove(self);
        flags_ab(self);
        return;
    }
    if (STEP(self) != 1) return;
    float s = 10.0f;
    if (curMotion(self) == 7) s = dah_curve_motion(self, k_fe97c4);
    else if (curMotion(self) == 9) s = dah_curve_motion(self, k_fe97e4);
    vertAccel(self, s);
    if (curMotion(self) == 7 || (curMotion(self) == 9 && motionCheck(self, 2, 0, 270.0f, 0.0f))) {
        flags_ab(self);
    } else if (dah_prologue()) {
        /* W+0xb15 == 54 -> 0xbe28e8(sQuest+0xe220, 44, 1, 0.0): prologue script, W+0xb15 unmapped */
        dah_stub(self, "6.7 prologue W+0xb15 == 54 -> 0xbe28e8(44)", 44, 0);
    }
    if (VSPEED(self) > 630.0f) VSPEED(self) = 630.0f;      /* 4U: W+0x180 = min(W+0x180, 630) */
    if (isMotionEnd(self) && curMotion(self) == 7) {
        setMotionEx(self, 9, 1, 4.0f, 0.0f);
        return;
    }
    if (isMotionEnd(self)) end7(self);
}

/* 0x82f7bc (6.8 / 6.17): swim to the target deep (speed 25 / 75), then 6.9 */
static void dah_h_82f7bc(void *self, uint32_t r1, uint32_t r2)
{
    (void)r2;
    flags_ab(self);
    FIELD(uint8_t, REC(self), REC_W978) = 1;
    float s17 = r1 == 1 ? 75.0f : 25.0f;
    if (STEP(self) == 0) {
        dah_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 1, 0.0f, 0.0f);
        vertSet(self, -2200.0f);
        stopMove(self);
        LEFT(self) = tgt_dist(self);
        return;
    }
    if (STEP(self) != 1) return;
    swim_vel(self, s17);
    pos_add(self, VEL(self));
    if (left_done(self, VEL(self))) chain69(self, 0);
}

/* 0x82f9d4 (6.9 / 6.22 / 6.24 / 6.26): wait deep; r1 2 / 3 show QDialog 11 once (DW_FLAGS bit 0) */
static void dah_h_82f9d4(void *self, uint32_t r1, uint32_t r2)
{
    (void)r2;
    flags_ab(self);
    if (STEP(self) == 0) {
        dah_begin(self);
        setTargetMode(self, 4);
        vertSet(self, -2200.0f);
        setMotion(self, 1, 0.0f, 0.0f);
        TIMER(self) = 0.0f;
        if (r1 == 0) {
            TIMER(self) = 1.0f;
        } else if (r1 == 1) {
            TIMER(self) = 60.0f;
        } else if (r1 == 2 || r1 == 3) {
            TIMER(self) = r1 == 2 ? 300.0f : 120.0f;
            if (!(DAH_W(uint16_t, self, DW_FLAGS) & 1)) {
                DAH_W(uint16_t, self, DW_FLAGS) |= 1;
                /* 0x5aa0f0(11, 0): QDialog 11 "Entering the final showdown."; GU has no such line */
                dah_stub(self, "HUD QDialog 11 (final showdown) 0x5aa0f0", 11, r1);
            }
        }
        return;
    }
    if (STEP(self) != 1) return;
    if (r1 >= 1 && r1 <= 3) dah_timer(self);
    if (isMotionEnd(self) || !(TIMER(self) > 0.0f)) chain69(self, 1);
}

/* 0x82fb78 (6.10 / 6.28): surface swim toward the target with W+0x30 velocity (5 / 5.5), then brake with W+0x40 */
static void dah_h_82fb78(void *self, uint32_t r1, uint32_t r2)
{
    (void)r2;
    float s18 = r1 == 1 ? 5.5f : 5.0f;
    int r7 = 0;
    float *w30 = WV(self, 0x30), *w40 = WV(self, 0x40);
    DAH_W(uint16_t, self, DW_FLAGS) |= 8;
    switch (STEP(self)) {
    case 0:
        setTargetMode(self, 4);
        setMotionLoop(self, 1, 30.0f, 0.0f);
        dah_busy(self);
        STEP(self)++;
        return;
    case 1:
        if (!motionCheck(self, 1, 0, 30.0f, 0.0f)) return;
        STEP(self)++;
        AIMW(self) = 0.0f;
        vertSet(self, 630.0f);
        w30[0] = w30[1] = w30[2] = 0.0f;
        w40[0] = w40[1] = w40[2] = 0.0f;
        LEFT(self) = tgt_dist(self);
        TIMER(self) = 10.0f;
        return;
    case 2: {
        float *p = POS(self), *t = TGT(self), sn, cs;
        uint32_t a = atan_u16(t[0] - p[0], t[2] - p[2]);
        sincos_u16(a, &sn, &cs);
        float s20 = cs * 0.0f + sn * 1.0f, s21 = cs * 1.0f - sn * 0.0f, k = s18 * 0.005f;
        w30[0] += s20 * k;
        w30[1] += 0.0f * k;
        w30[2] += s21 * k;
        if (vsqrt(w30[0] * w30[0] + w30[1] * w30[1] + w30[2] * w30[2]) > s18) {
            w30[0] = s20 * s18;
            w30[1] = 0.0f * s18;
            w30[2] = s21 * s18;
        }
        aimSmooth(self, w30[0] * -0.2f, 0.5f);
        layer1Pair(self, 5, 6, (float)(int32_t)motionFrame(self), AIMW(self));
        YAW(self) = turnStep(self, ((uint32_t)(int32_t)(0.5f + AIMW(self) * 30.0f * 182.044449f) + 0x8000) & 0xffff,
                             YAW(self) & 0xffff, 32);
        pos_add(self, w30);
        if (!left_done(self, w30)) return;
        STEP(self)++;
        float kb = s18 * -0.005f;
        w40[0] = s20 * kb;
        w40[1] = 0.0f * kb;
        w40[2] = s21 * kb;
        return;
    }
    case 3: {
        float dt = DT(self);
        float *p = POS(self);
        p[0] += w30[0] * dt;
        p[1] += w30[1] * dt;
        p[2] += w30[2] * dt;
        w30[0] += w40[0] * dt;
        w30[1] += w40[1] * dt;
        w30[2] += w40[2] * dt;
        if (w40[0] * w30[0] + w40[1] * w30[1] + w40[2] * w30[2] > 0.0f) {
            stopMove(self);
            r7 = 1;
        }
        aimSmooth(self, w30[0] * -0.2f, 0.5f);
        layer1Pair(self, 5, 6, (float)(int32_t)motionFrame(self), AIMW(self));
        YAW(self) = turnStep(self, ((uint32_t)(int32_t)(0.5f + AIMW(self) * 30.0f * 182.044449f) + 0x8000) & 0xffff,
                             YAW(self) & 0xffff, 32);
        if (FIELD(uint8_t, self, EN_CONTROLLED) == 1 && r7) end7(self);
        return;
    }
    }
}

/* 0x8300dc (6.15 / 6.23): surface idle 480 / 300 frames (prologue-only timer overrides) */
static void dah_h_8300dc(void *self, uint32_t r1, uint32_t r2)
{
    (void)r2;
    if (STEP(self) == 0) {
        dah_begin(self);
        setTargetMode(self, 4);
        setMotionLoop(self, 1, 30.0f, 0.0f);
        vertSet(self, 630.0f);
        TIMER(self) = r1 ? 300.0f : 480.0f;
        STEP1(self) = 0;
        return;
    }
    if (STEP(self) != 1) return;
    if (dah_prologue()) {
        /* W+0xb15 == 20 && story >= 9 -> STEP1 = 1, TIMER = 0; == 22 && story >= 11 -> STEP1 = 1, TIMER = 60
         * (W+0xb15 unmapped) */
        dah_stub(self, "6.15 prologue W+0xb15 timer override", (uint32_t)dah_story(), r1);
    }
    dah_timer(self);
    if (!(TIMER(self) > 0.0f)) end7(self);
}

/* 0x830264 (6.18): back-off swim (motion 3 at speed 1.5) */
static void dah_h_830264(void *self, uint32_t r1, uint32_t r2)
{
    (void)r1;
    (void)r2;
    if (STEP(self) == 0) {
        dah_begin(self);
        setTargetMode(self, 4);
        setMotionEx(self, 3, 0, 30.0f, 0.0f);
        vertSet(self, 630.0f);
        stopMove(self);
        VEL(self)[2] = FIELD(float, self, MOT_SPEED) * -1.5f;
        setMotionSpeed(self, 1.5f);
        return;
    }
    if (STEP(self) != 1) return;
    if (motionCheck(self, 1, 0, 572.0f, 0.0f)) vertAccel(self, FIELD(float, self, MOT_SPEED) * -7.0f);
    if (motionCheck(self, 1, 0, 2.0f, 0.0f)) rotateVel(self, REC(self) + REC_ANGLES, 0);
    if (motionCheck(self, 1, 0, 570.0f, 0.0f)) flags_ab(self);
    if (isMotionEnd(self)) chain69(self, 1);
}

/* 0x830430 (6.20 / 6.21): sink (r1 0, to 6.9) / rise (r1 1, to surface) */
static void dah_h_830430(void *self, uint32_t r1, uint32_t r2)
{
    (void)r2;
    flags_ab(self);
    if (STEP(self) == 0) {
        dah_begin(self);
        setTargetMode(self, 4);
        dah_motion_keep(self, 1, 0, 30.0f, 0.0f);
        stopMove(self);
        return;
    }
    if (STEP(self) != 1) return;
    if (r1) {
        vertAccel(self, 4.0f);
        if (VSPEED(self) >= 630.0f) {
            vertSet(self, 630.0f);
            end7(self);
        }
    } else {
        vertAccel(self, -5.0f);
        if (VSPEED(self) <= -1500.0f) chain69(self, 1);
    }
}

/* 0x830554 (6.29 / 6.38): swim past the ship, tilt it (ship actions 10 / 11) when crossing x = +-1800 */
static void dah_h_830554(void *self, uint32_t r1, uint32_t r2)
{
    (void)r2;
    FIELD(uint8_t, REC(self), REC_W978) = 1;
    switch (STEP(self)) {
    case 0:
        dah_begin(self);
        setTargetMode(self, 4);
        vertSet(self, 630.0f);
        stopMove(self);
        LEFT(self) = tgt_dist(self);
        setMotionEx(self, POS(self)[0] > 0.0f ? 12 : 13, 1, 30.0f, 0.0f);
        STEP1(self) = r1 ? 1 : 0;
        dah_attack(self, 1, 41, 0);
        return;
    case 1:
        swim_vel(self, 5.0f);
        pos_add(self, VEL(self));
        if (STEP1(self) == 0) {
            if (VEL(self)[0] < 0.0f) {
                if (POS(self)[0] < 1800.0f) {
                    STEP1(self) = 1;
                    dah_ship_act(self, 10);
                }
            } else if (POS(self)[0] > -1800.0f) {
                STEP1(self) = 1;
                dah_ship_act(self, 11);
            }
        }
        if (!left_done(self, VEL(self))) return;
        STEP(self)++;
        TIMER(self) = 360.0f;
        return;
    case 2:
        dah_timer(self);
        if (FIELD(uint8_t, self, EN_CONTROLLED) == 1 && !(TIMER(self) > 0.0f)) end7(self);
        return;
    }
}

/* 0x830864 (6.30 / 6.39): swim away from the ship, tilt it (ship actions 14 / 15) past x = +-1600 when 0x6c6618 */
static void dah_h_830864(void *self, uint32_t r1, uint32_t r2)
{
    (void)r2;
    FIELD(uint8_t, REC(self), REC_W978) = 1;
    switch (STEP(self)) {
    case 0:
        dah_begin(self);
        setTargetMode(self, 4);
        dah_motion_keep(self, 1, 0, 120.0f, 0.0f);
        vertSet(self, 630.0f);
        stopMove(self);
        LEFT(self) = tgt_dist(self);
        STEP1(self) = (r1 != 1 && dah_ship_obj(self)) ? 0 : 1;   /* 0x6c6618(stage, 2) != 0 -> 0 */
        {   /* test 9: the ship's answer (busy = it is held tilted by 6/29's action 19 / 20: he levels it past x 1600) */
            static uint32_t s_n;
            if (++s_n <= 30)
                logf("dahport: 6/%u swim away: ship busy %u -> %s", FIELD(uint8_t, self, EN_ACT_NUM),
                     STEP1(self) == 0, STEP1(self) == 0 ? "sends ship action 14 / 15 past x +-1600 (4U 0x830954)"
                                                         : "no ship action");
        }
        dah_attack(self, 1, 41, 0);
        return;
    case 1:
        swim_vel(self, 5.0f);
        pos_add(self, VEL(self));
        if (STEP1(self) == 0) {
            if (VEL(self)[0] > 0.0f) {
                if (POS(self)[0] > 1600.0f) {
                    STEP1(self) = 1;
                    dah_ship_act(self, 14);
                }
            } else if (POS(self)[0] < -1600.0f) {
                STEP1(self) = 1;
                dah_ship_act(self, 15);
            }
        }
        if (left_done(self, VEL(self))) STEP(self)++;
        return;
    case 2:
        if (!isBlending(self)) end7(self);
        return;
    }
}

/* 0x830b40 / 0x830d50 share this body (C: same instructions, other motions / yaw / tables): turn with root motion
 * from the 4U curves, yaw W+0x50 -> target, then W+0x30 drift (filled by slot 47) once the blend is over */
static void turn_root(void *self, uint32_t mot, uint32_t yaw_to, const curve4u *x, const curve4u *z)
{
    if (STEP(self) == 0) {
        dah_begin(self);
        setTargetMode(self, 4);
        setMotion(self, mot, 60.0f, 0.0f);
        vertSet(self, 630.0f);
        setMotionSpeed(self, 0.75f);
        return;
    }
    if (STEP(self) != 1) return;
    YAW(self) = lerp_u16(self, DAH_W(uint16_t, self, DW_YAW50), yaw_to);
    root_motion(self, VEL(self), x, 0, z);
    posStep(self);
    if (!isBlending(self)) {
        float *w30 = WV(self, 0x30), *p = POS(self);
        float dt = DT(self), sp = FIELD(float, self, MOT_SPEED);
        p[0] += w30[0] * dt * sp;
        p[1] += w30[1] * dt * sp;
        p[2] += w30[2] * dt * sp;
    }
    if (isMotionEnd(self)) {
        YAW(self) = yaw_to;
        end7(self);
    }
}

/* 0x830b40 (6.31 / 6.32): motions 14 / 15, yaw to 0xa800 / 0x5800, curves x 0xfe95cc / 0xfe95dc, z 0xfe95d4 /
 * 0xfe95e4 */
static void dah_h_830b40(void *self, uint32_t r1, uint32_t r2)
{
    (void)r2;
    if (r1) turn_root(self, 15, 0x5800, &c_fe95dc, &c_fe95e4);
    else turn_root(self, 14, 0xa800, &c_fe95cc, &c_fe95d4);
}

/* 0x830d50 (6.33 / 6.34): motions 16 / 17, yaw to 0x8000, curves x 0xfe95ec / 0xfe95fc, z 0xfe95f4 / 0xfe9604 */
static void dah_h_830d50(void *self, uint32_t r1, uint32_t r2)
{
    (void)r2;
    if (r1) turn_root(self, 17, 0x8000, &c_fe95fc, &c_fe9604);
    else turn_root(self, 16, 0x8000, &c_fe95ec, &c_fe95f4);
}

/* 0x830f44 (6.35): dive as 6.7, then motion 549, then surface as 6.6 */
static void dah_h_830f44(void *self, uint32_t r1, uint32_t r2)
{
    (void)r1;
    (void)r2;
    switch (STEP(self)) {
    case 0:
        dah_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 7, 0.0f, 0.0f);
        vertSet(self, -1930.0f);
        stopMove(self);
        flags_ab(self);
        return;
    case 1: {
        float s = 10.0f;
        if (curMotion(self) == 7) s = dah_curve_motion(self, k_fe97c4);
        else if (curMotion(self) == 9) s = dah_curve_motion(self, k_fe97e4);
        vertAccel(self, s);
        if (curMotion(self) == 7 || (curMotion(self) == 9 && motionCheck(self, 2, 0, 270.0f, 0.0f))) flags_ab(self);
        if (VSPEED(self) > 630.0f) VSPEED(self) = 630.0f;
        if (isMotionEnd(self) && curMotion(self) == 7) {
            setMotionEx(self, 9, 1, 4.0f, 0.0f);
            return;
        }
        if (!isMotionEnd(self)) return;
        STEP(self)++;
        setMotion(self, 549, 60.0f, 0.0f);
        vertSet(self, 630.0f);
        return;
    }
    case 2:
        if (!isMotionEnd(self)) return;
        STEP(self)++;
        setMotionEx(self, 2, 1, 30.0f, 0.0f);
        return;
    case 3:
        vertAccel(self, dah_curve_motion(self, k_fe9774));
        if (motionCheck(self, 1, 0, 370.0f, 0.0f)) flags_ab(self);
        if (isMotionEnd(self)) chain69(self, 1);
        return;
    }
}

/* 0x831270 (6.40 / 6.41): motion 18 for 480 frames, then (r1 0) motion 19 and 6.42 */
static void dah_h_831270(void *self, uint32_t r1, uint32_t r2)
{
    (void)r2;
    switch (STEP(self)) {
    case 0:
        dah_begin(self);
        setTargetMode(self, 4);
        dah_motion_keep(self, 18, 1, 200.0f, 0.0f);
        vertSet(self, 630.0f);
        TIMER(self) = 480.0f;
        STEP1(self) = r1 ? 1 : 0;
        return;
    case 1:
        if (dah_prologue()) {
            /* W+0xb15 == 22: story >= 11 -> TIMER = 0 (STEP1 0); else not blending && sQuest+0xad20 == 9 -> 10,
             * 0xbe28e8(sQuest+0xe220, 24, 1, 0.0) (W+0xb15 / 0xbe28e8 unmapped) */
            dah_stub(self, "6.40 prologue W+0xb15 == 22 script 0xbe28e8(24)", (uint32_t)dah_story(), r1);
        }
        if (!dah_timer(self)) return;
        if (STEP1(self)) {
            end7(self);
            return;
        }
        STEP(self)++;
        setMotionEx(self, 19, 1, 30.0f, 0.0f);
        return;
    case 2:
        if (isMotionEnd(self)) dah_chain(self, 6, 42);
        return;
    }
}

/* ================= 4U 0x832358: category 6 (action number W+0x1cb) ================= */
static const seq_rec k_seq_e0cbb8 = {0.0f, 180.0f, 180.0f, 0x8000,
                                     {{1, 0.0f, 0.0f, 0}, {1, 0.0f, 0.0f, 0}, {1, 0.0f, 0.0f, 0}}};   /* 4U 0xe0cbb8 */

void dah_cat6(void *self, uint32_t num)
{
    switch (num) {
    case 0:                                   /* 0x832460: approach (setStopDist 0) */
        if (STEP(self) == 0) {
            dah_begin(self);
            setTargetMode(self, 4);
            dah_motion_keep(self, 1, 1, 30.0f, 0.0f);
            vertSet(self, 630.0f);
            setStopDist(self, 0, 0, 0.0f);
        } else if (STEP(self) == 1 && inRange(self, 0, 0)) {
            end7(self);
        }
        return;
    case 1: case 4: case 5: dah_h_82f0f8(self, 0, 0); return;
    case 2: dah_h_82f0f8(self, 1, 0); return;
    case 3: dah_h_82f0f8(self, 2, 0); return;
    case 37: dah_h_82f0f8(self, 3, 0); return;
    case 6: dah_h_82f428(self, 0, 0); return;
    case 25: dah_h_82f428(self, 1, 0); return;
    case 7: dah_h_82f570(self, 7, 0); return;
    case 8: dah_h_82f7bc(self, 0, 0); return;
    case 17: dah_h_82f7bc(self, 1, 0); return;
    case 9: dah_h_82f9d4(self, 0, 0); return;
    case 22: dah_h_82f9d4(self, 1, 0); return;
    case 24: dah_h_82f9d4(self, 2, 0); return;
    case 26: dah_h_82f9d4(self, 3, 0); return;
    case 10: dah_h_82fb78(self, 0, 0); return;
    case 28: dah_h_82fb78(self, 1, 0); return;
    case 11:                                  /* 0x832580: turn sequence 0xe0cbb8 deep, then 6.9 */
        flags_ab(self);
        if (STEP(self) == 0) {
            dah_begin(self);
            setTargetMode(self, 4);
            seqStart1(self, &k_seq_e0cbb8, 0, 16, 0);
            vertSet(self, -2200.0f);
        } else if (STEP(self) == 1 && seqPoll1(self, &k_seq_e0cbb8)) {
            chain69(self, 1);
        }
        return;
    case 12:                                  /* 0x832620: motion 513 */
        if (STEP(self) == 0) {
            dah_begin(self);
            setTargetMode(self, 4);
            setMotion(self, 513, 60.0f, 0.0f);
            vertSet(self, 630.0f);
        } else if (STEP(self) == 1 && isMotionEnd(self)) {
            end7(self);
        }
        return;
    case 13:                                  /* 0x832680: motion 520, attack slot 0 = 3 */
        flags_ab(self);
        if (STEP(self) == 0) {
            dah_begin(self);
            setTargetMode(self, 4);
            setMotionEx(self, 520, 1, 40.0f, 0.0f);
            vertSet(self, 630.0f);
            dah_attack(self, 0, 3, 0);
        } else if (STEP(self) == 1 && isMotionEnd(self)) {
            end7(self);
        }
        return;
    case 14:                                  /* 0x832720: motion 518 at speed 0.4, pushed back */
        if (STEP(self) == 0) {
            dah_begin(self);
            setTargetMode(self, 4);
            setMotion(self, 518, 60.0f, 0.0f);
            setMotionSpeed(self, 0.4f);
            vertSet(self, 630.0f);
            stopMove(self);
            VEL(self)[2] = FIELD(float, self, MOT_SPEED) * -1.25f;
        } else if (STEP(self) == 1) {
            accelVel(self, REC(self) + REC_ANGLES, 0);
            if (isMotionEnd(self)) end7(self);
        }
        return;
    case 15: dah_h_8300dc(self, 0, 0); return;
    case 23: dah_h_8300dc(self, 1, 0); return;
    case 16:                                  /* 0x832814: wait deep 300 frames, then 6.9 */
        flags_ab(self);
        if (STEP(self) == 0) {
            dah_begin(self);
            setTargetMode(self, 4);
            setMotionLoop(self, 1, 30.0f, 0.0f);
            vertSet(self, -2200.0f);
            TIMER(self) = 300.0f;
        } else if (STEP(self) == 1) {
            dah_timer(self);
            if (!(TIMER(self) > 0.0f)) chain69(self, 1);
        }
        return;
    case 18: dah_h_830264(self, 0, 0); return;
    case 19:                                  /* 0x83291c: face the target on the surface */
        if (STEP(self) == 0) {
            dah_begin(self);
            setTargetMode(self, 4);
            setMotionLoop(self, 1, 30.0f, 0.0f);
            vertSet(self, 630.0f);
        } else if (STEP(self) == 1) {
            if (turnToTarget(self, 32, 0)) STEP(self)++;
        } else if (STEP(self) == 2 && !isBlending(self)) {
            end7(self);
        }
        return;
    case 20: dah_h_830430(self, 0, 0); return;
    case 21: dah_h_830430(self, 1, 0); return;
    case 27: return;                          /* 4U: no body */
    case 29: dah_h_830554(self, 0, 0); return;
    case 38: dah_h_830554(self, 1, 0); return;
    case 30: dah_h_830864(self, 0, 0); return;
    case 39: dah_h_830864(self, 1, 0); return;
    case 31: dah_h_830b40(self, 0, 0); return;
    case 32: dah_h_830b40(self, 1, 0); return;
    case 33: dah_h_830d50(self, 0, 0); return;
    case 34: dah_h_830d50(self, 1, 0); return;
    case 35: dah_h_830f44(self, 0, 0); return;
    case 36:                                  /* 0x832b30: motion 543 / 550 by side, uShell020 re-arm at 270 */
        if (STEP(self) == 0) {
            dah_begin(self);
            setTargetMode(self, 4);
            setMotion(self, POS(self)[0] > 0.0f ? 543 : 550, 60.0f, 0.0f);
            vertSet(self, 630.0f);
        } else if (STEP(self) == 1) {
            if (atFrame(self, 270.0f)) rearm020(self, 120.0f);
            if (isMotionEnd(self)) end7(self);
        }
        return;
    case 40: dah_h_831270(self, 0, 0); return;
    case 41: dah_h_831270(self, 1, 0); return;
    case 42:                                  /* 0x832ca8: motion 20 */
        if (STEP(self) == 0) {
            dah_begin(self);
            setTargetMode(self, 4);
            setMotionEx(self, 20, 1, 30.0f, 0.0f);
            vertSet(self, 630.0f);
        } else if (STEP(self) == 1 && isMotionEnd(self)) {
            end7(self);
        }
        return;
    }
    /* 43..: 4U returns */
}
