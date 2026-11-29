/* wystone.c: the Wystone interface the frenzy engine calls (frenzy.c's Apex bounce). The Wystones themselves (the
 * selection, the item bar use, the timers, the effects) are not ported yet, so no hunter has one active. */
#include "wystone.h"

int wystone_active(void *hunter, uint32_t type)
{
    (void)hunter;
    (void)type;
    return 0;
}
