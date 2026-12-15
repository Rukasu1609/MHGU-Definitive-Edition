/* em092_react.c: Dah'ren Mohran's reactions, categories 10 and 11 (4U uEm046 slot 44 0x833164 -> cat 10 0x8320ec,
 * cat 11 n != 0 -> 0x9197c0(this, 0xfe99a4, 0)). C = read in code, S = strong, G = guess.
 *
 * 4U 0x8320ec (C, read 2026-12-10): a switch on the number W+0x1cb; every case tail-calls the reaction-sequence player
 * 0x9197c0(this, table, flag) with a fixed table, the default ends the action (vt+0x164 = dah_end):
 *   7          hit direction 0x938620 (jump table 0x8321d4): 0 / 1 / >= 8 -> T_fe997c, 2..7 -> T_fe9954 (flag 0)
 *   10 140 183 T_fe982c flag 4 (116 too, after a 0x938620 call whose result is unused: two nops)
 *   17         T_fe9884 flag 4
 *   20 139 175 T_fe992c flag 0 (20 calls 0x938620 first, result unused: `sub r0, r0, #3` then r0 overwritten)
 *   106        T_fe998c flag 0;   107 T_fe98fc flag 4
 *   114 180 210 T_fe9954 flag 0 (114 calls 0x938620 first, result unused)
 *   136 138    T_fe991c flag 0;   137 T_fe98b4 flag 4;   141 T_fe98dc flag 4
 *   176        prologue (sQuest+0xad64 & 0x800): story sQuest+0xad20 == 14 or 16 -> T_fe982c, else T_fe9884;
 *              otherwise T_fe9844 (flag 4 in all three)
 * The case code runs every frame, the player uses table / flag only on its first frame (step W+0x144 = GU rec+0x1a1)
 * and continues its stored table later (em089_react.c header, C), so picking the table every frame as 4U does is
 * harmless.
 *
 * GU 0xa134c is the same player (Gogmazios' em089_react.c header, C), so the tables are 4U's converted to GU's format
 * exactly as dala_react.c did: 8-byte ops {u32 op, arg} identical; 24-byte motion descriptors whose blend / start are
 * s32 in 4U and float in GU (4U 0x931a54 vcvt.f32.s32, GU 0x9ff64 vldr, C). Ops used here, each checked in both
 * interpreters (4U 0x93188c jump table 0x931914, GU 0x9ef3c jump table 0x9effc, read 2026-12-10, C):
 *   0 / 1   motion descriptor (shared handler 4U 0x931a54 / GU 0x9f3f8)
 *   3       timer W+468 / rec+0x1bc = arg (4U 0x931b7c, GU 0x9f568)
 *   7       end flag W+0x58c / rec+0x54c |= 4 + 0xb05168 / 0xb1534 (4U 0x931c48, GU 0x9f5d4): the death end
 *   0xa     {float, float, u32} -> W+0x5ac.. / rec+0x56c..; yaw += word 2 when word 0 < 0 (4U 0x931d70, GU 0x9f648)
 *   0xc     W+0x58c / rec+0x54c |= 8, W+0x978 / rec+0x918 = 1 (4U 0x931ddc, GU 0x9f6b8)
 *   0x16    vertSet(this, *(float *)arg) (4U 0x931f70 -> 0x916140, GU 0x9f79c -> 0xbf7bc)
 *   0xfe    {u8 cat, u8 num} -> setActionNext (4U 0x93260c -> 0x94ef9c, GU 0x9ff44 -> 0x76984), then the player
 *           returns 2 (4U 0x932e30, GU 0xa0438): these tables end with 0xfe, no 0xff after it (as in 4U)
 *   0xff    end of table
 * Movement types in the descriptors (4U setup 0x92a8d0 / per frame 0x92ab74, GU 0x9ecac / 0xa06fc, C): type 6 = a
 * piecewise-linear curve {key, value} (negative key ends) read through 0x922288 -> 0x915d7c (GU 0xc10cc -> 0xbf7d8,
 * pairs S), data pointer copied as is; type 8 = 6 floats copied to the velocity / acceleration (both setups) plus
 * the limit float +0x18 and the mode bytes +0x24 / +0x25 read per frame (4U 0x92ae70, GU 0xa0c18). The type-8 data
 * 0xfe985c is .data zeros in the file, filled by 4U's static init 0xd277f0..0xd27870 (C): (0, 0, 0), (0, -0.05, 0),
 * (0, -10, 0), then the file word 0x200 (bytes +0x24 = 0, +0x25 = 2).
 * Motion ids are em046's own (the arc carries 4U's motion bank as is, em092.h).
 *
 * Category 11 (death): 4U's own table T_fe99a4 already ends with op 7 before 0xff (C), which is what GU's death
 * needs to hand the monster to 12/255 (notes/porting-guide.md "Death needs the GU end"): no change needed.
 * Mappings: W+0x1cb = EN_ACT_NUM; 0x938620 = GU 0x9e994 (em092.h, C); sQuest+0xad64 & 0x800 = dah_prologue(),
 * sQuest+0xad20 = dah_story() (em092.h). */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "em092.h"

typedef struct { uint32_t op; const void *arg; } rx_op;
typedef struct {
    uint16_t motion, pad;      /* +0 motion id (bank << 8 | index) */
    float blend, start;        /* +4 / +8 (4U s32) */
    uint32_t flags;            /* +0xc setMotionEx flags */
    uint16_t kind;             /* +0x10 */
    uint8_t move, b13;         /* +0x12 movement type, +0x13 */
    const void *mv;            /* +0x14 movement data */
} rx_desc;
typedef struct { float f[9]; uint8_t mode24, mode25, pad[2]; } rx_mv8;   /* movement type 8 data (40 bytes) */
typedef struct { float a, b; uint32_t c; } rx_opa;                        /* op 0xa argument */
_Static_assert(sizeof(rx_op) == 8, "rx_op");
_Static_assert(sizeof(rx_desc) == 24, "rx_desc");
_Static_assert(sizeof(rx_mv8) == 40, "rx_mv8");

#define hitDir FN(uint32_t (*)(void *), 0x9e994)   /* [0x938620] bits 3..5 of the reaction byte (em092.h, C) */

/* ---- movement data (4U addresses) ---- */
static const rx_mv8 M_fe985c = {{0.0f, 0.0f, 0.0f, 0.0f, -0.05f, 0.0f, 0.0f, -10.0f, 0.0f}, 0, 2, {0, 0}};
static const float K_feaa50[] = {0.0f, 0.0f, 420.0f, 0.0f, 422.0f, -26.0f, 470.0f, -26.0f, -1.0f, 0.0f};
static const float K_feaa78[] = {0.0f, -20.0f, 130.0f, -20.0f, 132.0f, 0.0f, 208.0f, 0.0f, -1.0f, 0.0f};
static const float K_feaad0[] = {0.0f, 0.0f, 420.0f, 0.0f, 422.0f, -26.0f, 470.0f, -26.0f, -1.0f, 0.0f};
static const float K_feaaf8[] = {0.0f, -20.0f, 130.0f, -20.0f, 132.0f, 0.0f, 208.0f, 0.0f, -1.0f, 0.0f};

/* ---- op arguments ---- */
static const float F_fea9e4 = -2200.0f;                      /* op 0x16: vertSet height */
static const float F_fea9ec = 630.0f;
static const float F_feab50 = 630.0f;
static const uint8_t A_fea9e8[4] = {6, 0x16, 0xff, 0xff};    /* op 0xfe: setActionNext(6, 22) */
static const rx_opa A_feac74 = {110.0f, 250.0f, 0xffffd000u};   /* op 0xa */

/* ---- motion descriptors (4U s32 blend / start as float) ---- */
static const rx_desc D_fea9f0 = {0x301, 0, 20.0f, 0.0f, 1, 1, 0, 0, 0};
static const rx_desc D_feaa08 = {0x305, 0, 20.0f, 0.0f, 1, 1, 0, 0, 0};
static const rx_desc D_feaa20 = {0x309, 0, 20.0f, 0.0f, 1, 4, 0, 0, 0};
static const rx_desc D_feaa38 = {0x000, 0, 0.0f, 0.0f, 1, 1, 8, 0, &M_fe985c};
static const rx_desc D_feaaa0 = {0x302, 0, 30.0f, 0.0f, 1, 1, 6, 0, K_feaa50};
static const rx_desc D_feaab8 = {0x306, 0, 4.0f, 0.0f, 1, 1, 6, 0, K_feaa78};
static const rx_desc D_feab20 = {0x302, 0, 30.0f, 0.0f, 1, 1, 6, 0, K_feaad0};
static const rx_desc D_feab38 = {0x306, 0, 4.0f, 0.0f, 1, 1, 6, 0, K_feaaf8};
static const rx_desc D_feab54 = {0x303, 0, 10.0f, 0.0f, 1, 1, 0, 0, 0};
static const rx_desc D_feab6c = {0x304, 0, 20.0f, 0.0f, 1, 1, 0, 0, 0};
static const rx_desc D_feab84 = {0x332, 0, 20.0f, 0.0f, 1, 1, 0, 0, 0};
static const rx_desc D_feab9c = {0x333, 0, 20.0f, 0.0f, 1, 1, 0, 0, 0};
static const rx_desc D_feabb4 = {0x336, 0, 10.0f, 0.0f, 0, 4, 0, 0, 0};
static const rx_desc D_feabcc = {0x334, 0, 30.0f, 0.0f, 1, 1, 0, 0, 0};
static const rx_desc D_feabe4 = {0x33a, 0, 20.0f, 0.0f, 1, 1, 0, 0, 0};
static const rx_desc D_feabfc = {0x33c, 0, 0.0f, 0.0f, 0, 4, 0, 0, 0};
static const rx_desc D_feac14 = {0x33b, 0, 30.0f, 0.0f, 1, 1, 0, 0, 0};
static const rx_desc D_feac2c = {0x337, 0, 10.0f, 0.0f, 1, 1, 0, 0, 0};
static const rx_desc D_feac44 = {0x338, 0, 10.0f, 0.0f, 1, 1, 0, 0, 0};
static const rx_desc D_feac5c = {0x339, 0, 20.0f, 0.0f, 1, 1, 0, 0, 0};
static const rx_desc D_feac80 = {0x335, 0, 0.0f, 0.0f, 1, 1, 0, 0, 0};

/* ---- tables (4U 0xfe982c..0xfe99bc, read word by word 2026-12-10) ---- */
#define END {0xff, (const void *)0}
static const rx_op T_fe982c[] = {{0x16, &F_fea9ec}, {0x0, &D_fea9f0}, END};
static const rx_op T_fe9844[] = {{0x16, &F_fea9ec}, {0x0, &D_feaa08}, END};
static const rx_op T_fe9884[] = {{0x16, &F_fea9ec}, {0x3, (const void *)0x3c}, {0x0, &D_feaa20}, {0x1, &D_feaa38},
                                 {0x16, &F_fea9e4}, END};
static const rx_op T_fe98b4[] = {{0xc, (const void *)0}, {0x0, &D_feaaa0}, {0x0, &D_feaab8}, {0x16, &F_fea9e4},
                                 {0xfe, A_fea9e8}};
static const rx_op T_fe98dc[] = {{0x0, &D_feab20}, {0x0, &D_feab38}, {0x16, &F_fea9e4}, {0xfe, A_fea9e8}};
static const rx_op T_fe98fc[] = {{0x16, &F_feab50}, {0x0, &D_feab54}, {0x0, &D_feab6c}, END};
static const rx_op T_fe991c[] = {{0x0, &D_feab84}, END};
static const rx_op T_fe992c[] = {{0x0, &D_feab9c}, {0x3, (const void *)0x384}, {0x0, &D_feabb4}, {0x0, &D_feabcc},
                                 END};
static const rx_op T_fe9954[] = {{0x0, &D_feabe4}, {0x3, (const void *)0x384}, {0x0, &D_feabfc}, {0x0, &D_feac14},
                                 END};
static const rx_op T_fe997c[] = {{0x0, &D_feac2c}, END};
static const rx_op T_fe998c[] = {{0x0, &D_feac44}, {0x0, &D_feac5c}, END};
/* category 11: 4U's own death table, op 7 included (C) */
static const rx_op T_fe99a4[] = {{0xa, &A_feac74}, {0x0, &D_feac80}, {0x7, (const void *)0}, END};

static void play(void *self, const rx_op *t, uint32_t flag, const char *name)
{
    if (STEP(self) == 0) {   /* first frame of the sequence (the player reads table / flag only then) */
        static uint32_t s_n;
        if (++s_n <= 80)
            logf("dahport: react %u/%u table %s flag %u motion %x HP %d frame %u", FIELD(uint8_t, self, EN_ACT_CAT),
                 FIELD(uint8_t, self, EN_ACT_NUM), name, flag, curMotion(self), FIELD(int32_t, REC(self), REC_HP),
                 FIELD(uint32_t, self, F_FRAMES));
    }
    reactPlay(self, t, flag);
}

/* 4U 0x8320ec */
void dah_cat10(void *self, uint32_t num)
{
    switch (num) {
    case 7: {
        uint32_t d = hitDir(self);
        if (d >= 2 && d <= 7) play(self, T_fe9954, 0, "fe9954");
        else play(self, T_fe997c, 0, "fe997c");
        return;
    }
    case 116:
        (void)hitDir(self);   /* 4U calls it and drops the result (0x832248) */
        /* fall through */
    case 10: case 140: case 183:
        play(self, T_fe982c, 4, "fe982c");
        return;
    case 17:
        play(self, T_fe9884, 4, "fe9884");
        return;
    case 20:
        (void)hitDir(self);   /* 0x83220c, result unused */
        /* fall through */
    case 139: case 175:
        play(self, T_fe992c, 0, "fe992c");
        return;
    case 106:
        play(self, T_fe998c, 0, "fe998c");
        return;
    case 107:
        play(self, T_fe98fc, 4, "fe98fc");
        return;
    case 114:
        (void)hitDir(self);   /* 0x83222c, result unused */
        /* fall through */
    case 180: case 210:
        play(self, T_fe9954, 0, "fe9954");
        return;
    case 136: case 138:
        play(self, T_fe991c, 0, "fe991c");
        return;
    case 137:
        play(self, T_fe98b4, 4, "fe98b4");
        return;
    case 141:
        play(self, T_fe98dc, 4, "fe98dc");
        return;
    case 176:
        if (!dah_prologue()) play(self, T_fe9844, 4, "fe9844");
        else if (dah_story() == 14 || dah_story() == 16) play(self, T_fe982c, 4, "fe982c");
        else play(self, T_fe9884, 4, "fe9884");
        return;
    }
    {
        static uint32_t s_n;
        if (++s_n <= 20) logf("dahport: react 10/%u has no 4U table -> end (4U 0x8321ac)", num);
    }
    dah_end(self);
}

/* 4U slot 44: 11.n (n != 0) -> 0x9197c0(this, 0xfe99a4, 0) */
void dah_cat11(void *self, uint32_t num)
{
    (void)num;
    play(self, T_fe99a4, 0, "fe99a4 (death)");
}
