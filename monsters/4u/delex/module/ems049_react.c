/* ems049_react.c: Delex's reactions and death, categories 10 and 11 (4U uEm062 slot 44 0x871b0c -> 0x87081c and
 * 0x871c94). C = read in code, S = strong, G = guess.
 *
 * 4U (C, read 2026-12-13): both functions pick a table by the action number W+0x1cb, in two halves by the spawn
 * byte 3 W+0x797e (1 or 2 / anything else), and tail-call the reaction player 0x9197c0(this, table, flag) = GU
 * 0xa134c (Gogmazios em089_react.c, C; the player uses table / flag on its first frame only, so picking them every
 * frame as 4U does is harmless). Category 10: a number without a case ends the action (vt+0x164 = dlx_end); number
 * 7 calls the hit direction 0x938620 (GU 0x9e994, em092.h, C) and does not use its result. Category 11: every
 * number has a table (255 = the rest).
 * The tables, the case lists and what each op does in both games: monsters/4u/delex/tools/react_delex.py (its
 * docstring), which writes ems049_react.inc. Two things in the tables are NOT 4U's data, both said there: op 7
 * before the end of the death tables (GU's death end, notes/porting-guide.md; S, untested for a small monster), and
 * explicit next actions 10/68, 10/42, 10/43 for the numbers 53 / 54 / 55 (4U's own targets, which GU's player
 * changed to 229 / 230 / 231).
 * Motions are em062's own (the arc carries 4U's motion bank). Effects / sounds: the tables post none themselves. */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "ems049.h"

typedef struct { uint32_t op; const void *arg; } rx_op;
typedef struct {
    uint16_t motion, pad;      /* +0 motion id */
    float blend, start;        /* +4 / +8 (4U s32) */
    uint32_t flags;            /* +0xc */
    uint16_t kind;             /* +0x10 */
    uint8_t move, b13;         /* +0x12 movement type, +0x13 */
    const void *mv;            /* +0x14 movement data */
} rx_desc;
typedef struct { float f[9]; uint32_t w24; } rx_1f;                    /* op 0x1f data (40 bytes) */
typedef struct { uint32_t kind, value; const void *table; } rx_11;     /* op 0x11 record */
typedef struct { uint8_t num, flag, dir; const rx_op *t; } rx_case;
_Static_assert(sizeof(rx_op) == 8, "rx_op");
_Static_assert(sizeof(rx_desc) == 24, "rx_desc");
_Static_assert(sizeof(rx_1f) == 40, "rx_1f");
_Static_assert(sizeof(rx_11) == 12, "rx_11");

#define I(x) ((const void *)(uintptr_t)(x))
#define reactPlay FN(void (*)(void *, const void *, uint32_t), 0xa134c)   /* [0x9197c0] */
#define hitDir    FN(uint32_t (*)(void *), 0x9e994)                       /* [0x938620] */
#define REC_SPAWN_B3 0x5cb6                                               /* u8 [4U W+0x797e] (em089_act.c, C) */

#include "ems049_react.inc"

static const rx_case *rx_find(const rx_case *c, uint32_t n, uint32_t num)
{
    for (uint32_t i = 0; i < n; i++)
        if (c[i].num == num || c[i].num == 255) return &c[i];     /* 255 is the last row of the death lists */
    return 0;
}

static int rx_v12(void *self)
{
    uint32_t v = REC(self)[REC_SPAWN_B3];
    return v == 1 || v == 2;
}

/* category 10 (0x87081c) */
void dlx_cat10(void *self)
{
    uint32_t num = FIELD(uint8_t, self, EN_ACT_NUM);
    const rx_case *c = rx_v12(self) ? rx_find(C10_V12, sizeof C10_V12 / sizeof C10_V12[0], num)
                                    : rx_find(C10_V0, sizeof C10_V0 / sizeof C10_V0[0], num);
    if (!c) { dlx_end(self); return; }
    if (c->dir) hitDir(self);
    reactPlay(self, c->t, c->flag);
}

/* category 11 (0x871c94) */
void dlx_cat11(void *self)
{
    uint32_t num = FIELD(uint8_t, self, EN_ACT_NUM);
    const rx_case *c = rx_v12(self) ? rx_find(C11_V12, sizeof C11_V12 / sizeof C11_V12[0], num)
                                    : rx_find(C11_V0, sizeof C11_V0 / sizeof C11_V0[0], num);
    reactPlay(self, c->t, c->flag);
}
