/* apex_alias.c: the Apex monsters' variant alias (notes/apex-wystones.md A4, the maintainer's design; allocations.toml
 * variant_alias). Each Apex is variant 3 of its parent (ID 0x3NN) and runs on the parent's GU class; that class reads its
 * variant byte rec+0xb5f5 at many sites (Diablos' 233 times) to pick a subspecies' code, so the Apex gets its parent's
 * variant there (0, Apex Tidal 1) while the full ID rec+0xb5f0 and the index +0xb5f6 keep 0x3NN for the registry, files
 * and saves. GU's 9 leftover "variant == 3" Apex gates read the full ID's variant instead: the core's frenzy_gate_1..9
 * (module/frenzy.c). C = read in code (GU v1.4 main).
 *
 * Wired in module/build.py HOOKS: one mid hook returning 0, so its two displaced
 * instructions run as GU's:
 *   ('apex_alias_setup', 0x6FB48)   setup 0x6fb14, right after its variant store 0x6fb44 (`strb r0, [r5, r1]`):
 *                                   r5 = this, the ID is at +0xb5f0 since 0x6fb34; displaced `ubfx r0, r7, #12, #1` /
 *                                   `movw r1, #0xb5f7` (no pc use)
 *   ('apex_gravios_s123', 0xD317C4), ('apex_gravios_s124', 0xD317F4): see apex_gravios_slot (MID_EXIT) */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define EN_VARIANT (EN_ID + 5)

static const struct { uint16_t id; uint8_t variant; } k_alias[] = {
    {APEX_RAJANG_EM_ID, APEX_RAJANG_ALIAS_VARIANT}, {APEX_DEVILJHO_EM_ID, APEX_DEVILJHO_ALIAS_VARIANT},
    {APEX_ZINOGRE_EM_ID, APEX_ZINOGRE_ALIAS_VARIANT}, {APEX_GRAVIOS_EM_ID, APEX_GRAVIOS_ALIAS_VARIANT},
    {APEX_DIABLOS_EM_ID, APEX_DIABLOS_ALIAS_VARIANT}, {APEX_TIDAL_NAJARALA_EM_ID, APEX_TIDAL_NAJARALA_ALIAS_VARIANT},
    {APEX_TIGREX_EM_ID, APEX_TIGREX_ALIAS_VARIANT}, {APEX_SEREGIOS_EM_ID, APEX_SEREGIOS_ALIAS_VARIANT},
};

int apex_alias_setup_c(uint32_t *regs)       /* 0x6fb48 (r5 = this) */
{
    uint16_t id = FIELD(uint16_t, (void *)regs[R5], EN_ID);
    for (uint32_t k = 0; k < sizeof k_alias / sizeof k_alias[0]; k++)
        if (k_alias[k].id == id) {
            FIELD(uint8_t, (void *)regs[R5], EN_VARIANT) = k_alias[k].variant;
            static uint32_t s_n;
            if (++s_n <= 16) logf("apex: %x runs as variant %u of its parent", id, k_alias[k].variant);
            break;
        }
    return 0;
}

/* The full ID's users in the 8 parent classes (scan of every rec+0xb5f0 load, GU v1.4, C): only uEm004_00's slots 123 /
 * 124 (0xd317c4 / 0xd317f4, run every frame by 0xa5c40 / 0xadb3c) compare it with a parent's ID: 5 -> Gravios' slots
 * 288 / 289 (vt+0x480 / 0x484: motion speeds by the state bytes this+0xca88), 4 -> Basarios' 286 / 287, any other ID
 * returns. Apex Gravios and Black Gravios (0x105, shipped without it until now: the maintainer, 2026-11-29) take
 * Gravios' (S: 4U runs em115 and em041 on Gravios' class uEm038). Entry hooks on both, r0 = this: 1 = MID_EXIT to the
 * ID-5 tail call (0xd317e8 / 0xd31818, r0 kept). */
static int apex_gravios_slot(uint32_t *regs)
{
    uint16_t id = FIELD(uint16_t, (void *)regs[R0], EN_ID);
    return id == APEX_GRAVIOS_EM_ID || id == BLACK_GRAVIOS_EM_ID;
}

int apex_gravios_s123_c(uint32_t *regs) { return apex_gravios_slot(regs); }
int apex_gravios_s124_c(uint32_t *regs) { return apex_gravios_slot(regs); }
