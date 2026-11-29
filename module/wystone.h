/* wystone.h: 4U's Wystones (notes/apex-wystones.md B; not ported yet: module/wystone.c is the interface only) */
#pragma once
#include <stdint.h>

/* 4U's AntiVirus item types (4U item table 0xf029e4, C) */
#define WYSTONE_BRACE 1
#define WYSTONE_ELEMENT 2
#define WYSTONE_FORCE 3
#define WYSTONE_DRIVE 4
#define WYSTONE_PROTO_DRIVE 5

/* 1 = the hunter (GU player object) has a Wystone of that type active now [4U 0xb485f8 tests types 4 / 5] */
int wystone_active(void *hunter, uint32_t type);
