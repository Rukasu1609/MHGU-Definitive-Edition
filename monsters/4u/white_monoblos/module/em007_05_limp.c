/* em007_05_limp.c: White Monoblos (GU Diablos variant 5, ID 0x507): his 4U limp while weak. White Monoblos only; normal
 * Monoblos (0x107) is left as he is (user, 2026-12-14).
 *
 * 4U (C): the factory 0x690228 builds em 101 and em 102 with the same constructor 0x8e119c (switch table 0x6902ac,
 * both cases -> 0x691208), which stores Monoblos' vtable 0xe6a5bc. Its slot 46 = 0x8df6c8(this, u8 *cat, u8 *num) has
 * no em test: for category 2, numbers 0, 2 and 9 become 6 when 0x90f9a0(this) is true. 0x90f9a0 = HP ratio (W+1000 /
 * W+1004) at or below the weakened threshold of the tuning data (etd word 24, s8 percent per quest tier). 4U 2/6 =
 * handler 0x8d81d0 kind 0, motion 6 = the limp walk (GU Diablos' own limp 2/1 / 2/25 = 0xd3cc0c plays motion 6).
 * His AI table (monsters/4u/monoblos/tools/build_em007_01_arc.py, case 102 here) starts 4U 2/n as 2/(208 + n), which GU's
 * slot-127 remap (numbers <= 16 only) never touches; so this ports 4U slot 46's weak part as an entry hook on GU slot
 * 127 0xd35318(this, u8 *cat, u8 *num), with GU's own weak test 0x817a4 (GU's op 0x35, the same compare as 4U's
 * 0x90f9a0, reading GU's tuning table +0xb4 = 4U etd word 24's place).
 * Not ported (not the limp): 4U's 2/2 -> 2/4 and 2/3 -> 2/5 on W+0x34c == 1, and 2/8's 0x922c78(this, 0.7).
 * Multiplayer: slot 127 runs inside setAction on the machine that controls him; the changed number travels in GU's
 * own action message (as Stygian's em057_01_remap). Emulators / PC Recomp: only GU calls, no new code path. */
#include "em007_01.h"
#include "alloc.h"

#define PORT_BASE 208                       /* = monsters/4u/monoblos/module/em007_01_moves.c */

typedef int (*selfInt_t)(void *self);
#define hpLow FN(selfInt_t, 0x817a4)        /* [4U 0x90f9a0] HP ratio rec+880 / rec+884 <= 0xbeecc() (op 0x35's test) */

int em007_05_remap_c(uint32_t *regs)
{
    void *self = (void *)regs[0];
    uint8_t *cat = (uint8_t *)regs[1], *num = (uint8_t *)regs[2];
    if (!self || FIELD(uint16_t, self, EN_ID) != WHITE_MONOBLOS_EM_ID || !cat || !num || *cat != 2) return 0;
    uint8_t n = *num;
    if ((n == PORT_BASE + 0 || n == PORT_BASE + 2 || n == PORT_BASE + 9) && hpLow(self))
        *num = PORT_BASE + 6;               /* 4U 2/0 2/2 2/9 -> 2/6, the limp walk */
    return 0;                               /* GU's remap still runs: it only touches numbers <= 16 */
}
