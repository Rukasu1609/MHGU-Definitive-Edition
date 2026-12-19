/* melody_hud.h: melody_hud.c's step for wystone_ui.c's rGUI fixup wrapper */
#pragma once
#include <stdint.h>

/* raw .gui of rGUI res, before GU's fixup: custom_panel.gui's melody row gets its strip */
void melody_gui(uint8_t *res);
