/* wystone_ui.h: the Wystone selection, an entry of GU's Item Box menu (module/wystone_ui.c, notes/apex-wystones.md
 * "Wystone selection UI") */
#pragma once
#include <stdint.h>

/* the loaded character's stone in slot 0 / 1: 1 and *type (WYSTONE_BRACE .. WYSTONE_DRIVE), *level (1 / 2); 0 = no
 * stone (no character, an empty slot, or bytes that are no valid selection) */
int wystone_sel(int slot, int *type, int *level);

/* 4U's item name of a stone (type WYSTONE_BRACE .. WYSTONE_DRIVE, level 1 / 2) in the game's language, 0 = none (the
 * item bar's entries, wystone.c) */
const char *wystone_name(int type, int level);

/* items.c: the language index (items.c LANGS) of the Lb_ItemBoxMsg GMD the game loaded */
void wystone_ui_lang(uint32_t lang);
