/* title.h: title.c's step for wystone_ui.c's rGUI fixup wrapper */
#pragma once
#include <stdint.h>

/* raw .gui of rGUI res, before GU's fixup: HD_title01's texture path becomes the mod's title splash */
void title_gui(uint8_t *res);
