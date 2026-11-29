/* wystone.h: 4U's Wystones (AntiVirus stones) for GU hunters (module/wystone.c, notes/apex-wystones.md "Wystones in
 * the module") */
#pragma once
#include <stdint.h>

/* 4U's AntiVirus types (4U item table 0xf029e4, C); the level (1 / 2) is the stone's second number */
#define WYSTONE_BRACE 1
#define WYSTONE_ELEMENT 2
#define WYSTONE_FORCE 3
#define WYSTONE_DRIVE 4
#define WYSTONE_PROTO_DRIVE 5

/* 1 = the hunter (GU player object) has a Wystone of that type active now [4U 0xb485b0 / 0xb4820c / 0xb46f90 /
 * 0xb485f8: pw+0x1f8 bit 0x100000 / 0x200000 (slot timer > 0) and the slot's type] */
int wystone_active(void *hunter, uint32_t type);

/* the quest starts (frenzy.c's objective-init hook): every hunter's stones are reset [4U 0xb69884 / 0xb3bc00] */
void wystone_quest_start(void);
