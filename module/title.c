/* title.c: the mod's title splash (tools/title.py, module/title.png) in place of GU's HD_title01, the picture of
 * the Press A screen, in every language and whichever title arc is installed (GU's or the HD UI's).
 *
 * Run from the rGUI vtable copy's slot 16 (wystone_ui.c gui_fixup), before GU's fixup 0xb7f988 reads the raw file
 * (res +0x64): a texture entry naming HD_title01 gets our path written over its own in the file's string pool, so
 * the fixup's texture loop (0xb807e0) requests and later releases our texture as it would GU's, and GU's own is
 * never requested. No hook inside 0xb7f988: MHGU Recomp would interpret all of it on every .gui load. */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "title.h"

#define GUI_MAGIC   0x495547u    /* "GUI" */
#define GUI_N_TEX   0x70         /* raw rGUI header: texture entries (64 B: +4 flags, +0x2c path, a string offset) */
#define GUI_TEXES   0xe8
#define GUI_STRINGS 0x104
#define TEX_SIZE    64
#define TEX_PATH    0x2c
#define NONE        0xffffffffu

static const char TITLE_PATH[] = "mhgu_de\\title";                       /* tools/title.py FILES */
static const char GU_TAIL[] = "\\GUI\\99_texture\\HD_title01_BM_NOMIP";   /* after the language folder */

void title_gui(uint8_t *res)
{
    uint8_t *f = FIELD(uint8_t *, res, 0x64);
    if (!f || FIELD(uint32_t, f, 0) != GUI_MAGIC) return;
    for (uint32_t i = 0; i < FIELD(uint32_t, f, GUI_N_TEX); i++) {
        uint32_t off = FIELD(uint32_t, f + FIELD(uint32_t, f, GUI_TEXES) + TEX_SIZE * i, TEX_PATH);
        if (off == NONE) continue;
        char *p = (char *)f + FIELD(uint32_t, f, GUI_STRINGS) + off;
        uint32_t n = 0, t = sizeof GU_TAIL - 1;
        while (p[n]) n++;
        if (n < t) continue;
        uint32_t k = 0;
        while (k < t && p[n - t + k] == GU_TAIL[k]) k++;
        if (k < t) continue;
        logf("mhgu-de: title splash: %s -> %s", p, TITLE_PATH);
        for (k = 0; k < sizeof TITLE_PATH; k++) p[k] = TITLE_PATH[k];   /* shorter than GU's: fits */
    }
}
