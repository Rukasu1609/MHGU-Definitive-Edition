/* em093_react.c: Great Jaggi's reactions, categories 10 and 11 (4U uEm015 slot 44 0x71b534 -> 0x71b07c and
 * 0x71b5d0). C = read in code, S = strong, G = guess.
 *
 * 4U (C, read 2026-12-15): both pick a table by the action number W+0x1cb and tail-call the reaction player
 * 0x9197c0(this, table, flag) = GU 0xa134c (Gogmazios em089_react.c, C; the player uses table / flag on its first
 * frame only, so picking them every frame as 4U does is harmless). Category 10: a number without a case ends the
 * action (vt+0x164 = gj_end); number 7 calls the hit direction 0x938620 (GU 0x9e994) and plays 0xfd6170 for 0,
 * 0xfd6180 for 1 and does nothing for any other value (4U 0x71b4bc returns: kept). Category 11: every number has a
 * table (255 = the rest).
 * The tables, the case lists and what each op does in both games: monsters/4u/great_jaggi/tools/react_jaggi.py (its
 * docstring), which writes em093_react.inc from 4U's data with nothing added.
 * Motions are em015's own (the arc carries 4U's motion bank). Effects / sounds: the tables post none themselves. */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "em093.h"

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
typedef struct { uint8_t num, flag, dir; const rx_op *t; } rx_case;    /* dir: hit direction + 1, 0 = no test */
_Static_assert(sizeof(rx_op) == 8, "rx_op");
_Static_assert(sizeof(rx_desc) == 24, "rx_desc");
_Static_assert(sizeof(rx_1f) == 40, "rx_1f");
_Static_assert(sizeof(rx_11) == 12, "rx_11");

#define I(x) ((const void *)(uintptr_t)(x))

#include "em093_react.inc"

/* category 10 (0x71b07c) */
void gj_cat10(void *self, uint32_t num)
{
    if (num == 7) {                                   /* 0x71b0a8: by the hit direction */
        uint32_t d = hitDir(self);
        for (uint32_t i = 0; i < sizeof C10 / sizeof C10[0]; i++)
            if (C10[i].num == 7 && C10[i].dir == d + 1) { reactPlay(self, C10[i].t, C10[i].flag); return; }
        return;                                       /* 0x71b4bc: 4U returns */
    }
    for (uint32_t i = 0; i < sizeof C10 / sizeof C10[0]; i++)
        if (C10[i].num == num) { reactPlay(self, C10[i].t, C10[i].flag); return; }
    gj_end(self);                                     /* 0x71b248: vt+0x164 */
}

/* category 11 (0x71b5d0) */
void gj_cat11(void *self, uint32_t num)
{
    for (uint32_t i = 0; i < sizeof C11 / sizeof C11[0]; i++)
        if (C11[i].num == num || C11[i].num == 255) { reactPlay(self, C11[i].t, C11[i].flag); return; }
}
