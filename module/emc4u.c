/* emc4u.c: 4U's meaning of EMC ops whose GU handler answers otherwise, for the ports that ask for it (PR 89 Nachtrag
 * 4, the user's order "bau alles wie in MH4U", 2026-12-15). C = read in code, S = strong, G = guess.
 *
 * Op 0x8c (an IF block, length class 0x80):
 *  - 4U 0x953b54 (interpreter 0x94f488, compare chain 0x94fb44): mode 0 enters the body iff the work byte W+0x203 == 0
 *    (`ldr r0, [r4, #0xe28]; ldrb r0, [r0, #0x203]; cmp r0, #0; bne 0x953f90` = the advance into the body), else skips
 *    to the block's ELSE / END (0x93555c + 0x95111c). W+0x203 is a spawn-record byte: copied with W+0x1f9..0x205 from
 *    the spawn entry (0x2962d4, 0x29f670), cleared by the enemy init 0x91b7f8 (0x91c61c), and read only under 4U stage
 *    13 tests (0x942ad0, 0x94c544: `+0xc8c & 0xff == 13`), the Everwood's resident monsters (S).
 *  - GU 0x8a3a8 (jump table 0x837ac, case 0x8525c): mode 0 always skips (0x8e044 with the op's offset), so every 4U
 *    block of it is dead in GU (GU keeps the bytes, e.g. the Seltas Queen's g18 s3).
 *  - GU's spawn records carry no such byte: a port's monster stands where 4U's W+0x203 is 0, so 4U enters the body.
 * Hook emc4u_op8c @0x8525C (the case's `mov r0, #0; mov r1, r9`; r8 = the monster, r9 = the op's mode byte): for a
 * port whose data file carries section OP8C (opt-in: u32 0), mode 0 -> advance 0 (MID_EXIT 0x855a0 with [sp+0x1ff] = 0,
 * as the case's own first two instructions): the body runs, 4U's way; ELSE / END keep GU's handler (the same skips).
 * Ops 0x8a / 0x8b need nothing: GU 0x8a278 / 0x8a310 enter iff the area this+0x1054 == 0, which is 4U's 0x953a18 /
 * 0x953ab4 (`0x94865c / 0x94c21c(this) == W+0x14c`, W+0x14c = GU this+0x1054) for every quest without 4U's guild
 * records: both helpers return 0 unless the stage is 13 and 0x6b3c08 finds the unit's record at quest +0xe1ac, which
 * exists only while the quest word +0xad64 holds 0x40000000 or 0x10000 (C; GU has no such quests, S). */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "port.h"
#include "frenzy.h"           /* HI_ENTRY */

enum { R0, R1, R2, R3, R4, R5, R12, LR, SP0 };
#define STACK(regs) ((uint8_t *)&(regs)[8])   /* the hooked function's sp: the trampoline pushed 8 words */
#define OP8C_TAG  "OP8C"
#define EN_INDEX  0xb5f6       /* u8 the registry index (area_kinds.c) */

static uint8_t s_op8c[PORT_N];  /* 0 = not looked, 1 = no, 2 = yes */

static int wants_op8c(void *self)
{
    uint32_t size;
    int m = port_by_index(FIELD(uint8_t, self, EN_INDEX));
    if (m < 0) return 0;
    if (!s_op8c[m]) {
        s_op8c[m] = port_section(m, OP8C_TAG, 0, &size) ? 2 : 1;
        if (s_op8c[m] == 2) logf("emc4u: em %x: op 0x8c the 4U way (W+0x203 = 0: the body runs)", port_monsters[m].em_id);
    }
    return s_op8c[m] == 2;
}

HI_ENTRY(emc4u_op8c)
{
    if (*(const uint8_t *)hi[3] != 0 || !wants_op8c((void *)hi[2])) return 0;
    STACK(regs)[0x1ff] = 0;
    regs[R0] = 0;                                       /* no skip: the block body runs */
    return 1;
}
