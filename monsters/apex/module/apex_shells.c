/* apex_shells.c: Apex Deviljho's own shell family (core module/shellswap.c, struct shellswap; tools/shots_apex.py).
 * GU's 7/49 / 7/50 (and 7/6 / 7/7) post family-04 kind 1 / 2 on [this+0xcacc] = 213 while Apex (4U's uShell026
 * stomps, 0x80ebd0), which GU Deviljho's em043_00_shell04 lacks: the stomp hit nothing (issue #67). GU caches one def
 * per shell id for every monster (0x48c388) and a GU Deviljho can share his quests, so row 213 stays GU's: every
 * request of 213 he owns takes his copy (GU's kind 0 + 4U's kinds 1 / 2), found by file ID AD_SHELL04_FILE
 * (tools/build_apex_arc.py asserts it and the row). Log: "mhgu-de: shell swap apex". */
#include <stdint.h>
#include "alloc.h"
#include "shellswap.h"

#define AD_FAM04_ID     213u        /* GU shell table row em043_00_shell04 (setup 0xe75948, variant 0) */
#define AD_SHELL04_FILE 0x10b0au    /* his em043_03_shell04 def (the arc builder's EXTRA, after the fields' IDs) */

static uint32_t ad_fid(uint32_t id) { return id == AD_FAM04_ID ? AD_SHELL04_FILE : 0; }
static int ad_any(uint32_t id) { return id == AD_FAM04_ID; }

const struct shellswap em043_03_shellswap = { APEX_DEVILJHO_EM_ID, "apex", ad_fid, ad_any };
