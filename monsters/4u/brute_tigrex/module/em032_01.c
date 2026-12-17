/* em032_01.c: Brute Tigrex (GU Tigrex variant 1, ID 0x120). C = read in code, S = strong, G = guess. Logs: "btig:".
 *
 * GU Tigrex's slot 132 (0xe25530, every frame) applies the parts states only for variants 0 (0xe25570) and 4
 * (0xe256b4): variant 1 skips both (C, e25540..e2554c). 0xe25570 is GU Tigrex's parts-state code (applyPartsState
 * 0x72d34): states 0 / 1 by rage (0x8172c), 5 / 6, 7 / 8, 9 / 10 by the ranks of parts 0 / 4 / 6, 11 / 12 by the tail
 * cut (C). Without it every mesh group of his model stays drawn: intact and broken head and claws at once, the tail
 * never hidden after the cut, GU's vein layer (group 4) and the frenzy overlay (group 50) always on (a player's
 * report 2026-12-17; quest 651 logged his visibility word ffffffff, C). His XFS rows are Tigrex's (4U em012's rows =
 * em011's, asserted in build_em032_01_arc.py shared_4u), so GU's own variant-0 code is his.
 * Gated on the full ID 0x120: Molten (0x220) draws his groups himself (em032_02.c) and 0xe25570 would hide his glow.
 *
 * Hook em032_01_parts: mid hook at 0xe25538 (`movw r0, #0xb5f5`, replayed; r4 = the monster), returns 0, so GU's
 * gate runs on and skips variant 1 as before: 0xe25570 runs once per frame for him either way. */
#include <stdint.h>
#include "game.h"
#include "util.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };     /* the mid hook's saved registers (module/b0gate.c) */
#define BT_EM_ID       0x120
#define tigrexParts    FN(void (*)(void *), 0xe25570)

int em032_01_parts_c(uint32_t *regs)
{
    void *self = (void *)regs[R4];
    if (FIELD(uint16_t, self, EN_ID) != BT_EM_ID) return 0;
    tigrexParts(self);
    /* words 0 / 1 / 3 hold the veins (4) and breaks (5..15), the frenzy overlay (50) and the tail (101) */
    static uint32_t s_n, s_last[3];
    const uint32_t *vis = &FIELD(uint32_t, self, EN_GROUP_VIS);
    if ((vis[0] != s_last[0] || vis[1] != s_last[1] || vis[3] != s_last[2]) && ++s_n <= 40)
        logf("btig: parts states applied, group words 0 / 1 / 3 = %x %x %x", vis[0], vis[1], vis[3]);
    s_last[0] = vis[0]; s_last[1] = vis[1]; s_last[2] = vis[3];
    return 0;
}
