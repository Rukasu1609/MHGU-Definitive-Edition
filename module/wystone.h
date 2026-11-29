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

/* the character's chosen stone of a slot (0 / 1): nonzero with *type 1..4 and *level 1 / 2 when one is chosen
 * (module/wystone_ui.c, the Item Box menu's selection; weak here: no stones without it) */
int wystone_sel(int slot, int *type, int *level) __attribute__((weak, visibility("hidden")));

/* 1 = the hunter (GU player object) has a Wystone of that type active now [4U 0xb485b0 / 0xb4820c / 0xb46f90 /
 * 0xb485f8: pw+0x1f8 bit 0x100000 / 0x200000 (slot timer > 0) and the slot's type] */
int wystone_active(void *hunter, uint32_t type);

/* the hunter's stone in a slot for the item bar: its type (0 = none) and level; *state 0 = ready, 1 = active,
 * 2 = recharging (the entry greys out unless 0: 4U 0xb3e0d8 refuses a stone with either timer > 0) */
int wystone_slot(void *hunter, int slot, int *level, int *state);

/* use the slot's stone (the item bar's use): 1 = GU's Whetstone action (90) started as 4U's shortened swipe, the
 * stone activates at its frame 260; 0 = no stone, not ready, or already using one */
int wystone_use(void *hunter, int slot);

/* the overcome / weaken bonus of the hunter's best active slot (4U 0xb46708: Lv1 0.16, Lv2 0.28), 0 for none */
float wystone_overcome_bonus(void *hunter);

/* the hunter hit on that monster the damage hooks saw last (frenzy_hit's Wystone term): 1 with its hunter, motion
 * value (attack +56) and attack kind (+0x3a), then forgotten; 0 = none for that monster */
int wystone_hit_take(void *monster, void **hunter, int32_t *mv, uint32_t *kind);
/* a hit from another source than a hunter reached the monster damage add (frenzy.c's site marks): the Apex status
 * block of the last hunter hit ends */
void wystone_hit_other(void);

/* the quest starts (frenzy.c's objective-init hook): every hunter's stones are reset [4U 0xb69884 / 0xb3bc00] */
void wystone_quest_start(void);
