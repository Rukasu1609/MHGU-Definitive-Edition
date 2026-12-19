/* wystone_ui.h: the Wystone selection, an entry of the Item Box's Manage Equipment list (module/wystone_ui.c, notes/apex-wystones.md
 * "Wystone selection UI") */
#pragma once
#include <stdint.h>

/* the loaded character's stone in slot 0 / 1: 1 and *type (1 .. WYSTONE_TYPES); 0 = no stone (no character, an
 * empty slot, or bytes that are no valid selection) */
int wystone_sel(int slot, int *type);
int wystone_sel_ot(int slot, int *type);

/* items.c: the language index (items.c LANGS) of the Lb_ItemBoxMsg GMD the game loaded */
void wystone_ui_lang(uint32_t lang);
/* items.c: the itemData rGUIMessage the game loaded, its strings appended (the stones' names and descriptions) */
void wystone_ui_items(const uint8_t *msg);

/* the language index of wystone_ui_lang (apex_tab.c's texts) */
uint32_t wui_lang(void);
/* the bottom help line shows text until GU sets its own (apex_tab.c) */
void wui_help(const char *text);

/* the raw .gui helpers (before GU's fixup), also melody_hud.c's: a string at pool offset off, instance i, len bytes
 * inserted at offset at (src or zeros; the section offsets past it move; out has room), n rounded up to 16 */
const char *gui_name(const uint8_t *f, uint32_t off);
uint8_t *gui_inst(uint8_t *f, uint32_t i);
void gui_insert(uint8_t *out, uint32_t *size, uint32_t at, const uint8_t *src, uint32_t len);
uint32_t pad16(uint32_t n);
