/* ems049_ai13.c: the AI command 0x13 (the pack query) for a Delex, answered from the port's own pack.
 * C = read in code.
 *
 * 4U 0x950348 (case 19 of the AI interpreter's table 0x94f8d4) = GU 0x86970(this, args) (C, both bodies read
 * 2026-12-13, line for line the same): record = pack(kind(ID, spawn byte 3), group);
 *   no record: args[0] > 2 -> 0; else 0x925e88 / 0x8e044(this, args + 0x93555c / 0x50c64(19), 19, 1)
 *   args[0] != 0: 0x951f98 / 0x8e144(this, args, 19, 0, 0)
 *   args[1] == 0: 0x8e144(this, args, 19, 3, W+0x79bb); == 1: (.., 3, W+0x79bc); other than 0 / 1 / 2: (.., 3, 0)
 *   args[1] == 2: v = W+0x79bd; when v == 255 or the rank W+0x79bc is not below the record's +0x4b: v = W+0x79bd =
 *     (rank > the record's +0x49) ? 255 : 0; then 0x8e144(this, args, 19, 2, v)
 * (W+0x79bb / bc / bd = GU rec+0x5ce5 / 6 / 7.) em062's AI table uses it in group 0 script 3: `13 00 01`,
 * `13 01 01`, `13 02`, `13 ff` (read with the scratch dump of dump/4u/romfs/data/em062.arc's EMC).
 * GU would ask ITS manager, which has no Delex kinds (0x62e24 gives 0x1031 the default kind 1): the entry hook
 * dlx_pack_ai13 @0x86970 runs the same code on the port's record for objects of our class only and leaves every
 * other monster to GU. GU's record keeps +0x49 / +0x4b where 4U has them (C, 0x86a60 / 0x86a70), so nothing but the
 * record's source differs.
 * Multiplayer: the AI interpreter runs where the monster is controlled (think gate 0x82538); a set-list Delex is
 * controlled on every machine (ems049_pack.c file head), so each machine answers from its own pack record. The
 * hook writes nothing but the member byte W+0x79bd, as 4U's command does.
 * NOT redirected (they would ask GU's manager for a Delex as well; none is read yet, OPEN): the other callers of
 * GU's kind wrapper 0x492d0: 0x866a8, 0x868d8, 0x86aec, 0x86ba0, 0x87140, 0x87200, 0x872cc, 0x87644, 0x87b70,
 * 0x87ed4 (AI interpreter), 0xc56d4, 0xc5ca0, 0xc5d20 (base). */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "ems049.h"

/* the command's length (op, its first argument byte: GU's r1 at 0x869ec still holds args[0], which 0x50c64 reads
 * for a command whose length byte has bit 7) */
#define aiOpLen  FN(uint32_t (*)(uint32_t, uint32_t), 0x50c64)                                    /* [0x93555c] */
#define aiSkip   FN(uint32_t (*)(void *, const uint8_t *, uint32_t, uint32_t), 0x8e044)           /* [0x925e88] */
#define aiBranch FN(uint32_t (*)(void *, const uint8_t *, uint32_t, uint32_t, uint32_t), 0x8e144) /* [0x951f98] */

enum { R0, R1, R2, R3, R4, R5, R12, LR };   /* the trampoline's register block (module/build.py trampoline()) */

int dlx_pack_ai13_c(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    const uint8_t *args = (const uint8_t *)regs[R1];
    if (!ems049_is(self)) return 0;
    uint8_t *pk = dlx_pack_rec(self);
    uint32_t a0 = args[0];
    if (!pk) {                                             /* 0x869e0 */
        regs[R0] = a0 > 2 ? 0 : aiSkip(self, args + aiOpLen(19, a0), 19, 1);
        return 1;
    }
    if (a0 != 0) {                                         /* 0x869c4 */
        regs[R0] = aiBranch(self, args, 19, 0, 0);
        return 1;
    }
    uint32_t a1 = args[1], kind = 3, v = 0;
    if (a1 == 0) v = *dlx_pack_w(self, 0x79bb);            /* 0x86a30 */
    else if (a1 == 1) v = *dlx_pack_w(self, 0x79bc);       /* 0x86a94 */
    else if (a1 == 2) {                                    /* 0x86a48 */
        uint8_t *p = dlx_pack_w(self, 0x79bd);
        uint32_t rank = *dlx_pack_w(self, 0x79bc);
        if (*p == 255 || !(rank < pk[PK_4B])) *p = rank > pk[PK_49] ? 255 : 0;
        kind = 2;
        v = *p;
    }
    regs[R0] = aiBranch(self, args, 19, kind, v);
    return 1;
}
