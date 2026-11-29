/* se4u.h: 4U sounds GU has no request for (se4u.c, tools/se4u.py) */
#pragma once
#include <stdint.h>

/* 4U request se (239 overcome, 430 Apex weakening, 431 Wystone ready, 432 Apex start roar) of 4U's quest bank: at the
 * unit's 4U joint when unit != 0 (only while a hunter is in its area, as 4U), else 2D */
void se4u_play(void *unit, uint32_t se);
