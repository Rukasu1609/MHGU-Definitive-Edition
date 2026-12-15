/* em024_01.c: Rusted Kushala Daora (GU Kushala Daora variant 1, ID 0x118): his body and wing colour on the Polar Field
 * (log prefix "rkport:"). notes/plan.md "Polar Field look"; C = read in code / data, S = strong, G = guess.
 *
 * The problem (user tests 3 / 4, 2026-12-11 / 12, and 2026-12-14): even warm rust brown on Battlequarters (approved, the
 * user's image 14), pale lavender, later with a pink / magenta sheen on his body and wing arms on the Polar Field (GU
 * stage 20, quest 11148; image 13 with 0.1.8). Rusted never fights on the Polar Field in 4U, so this look cannot be proven
 * from 4U: it is a look of our own for this one map, asked for by the user ("as on Battlequarters").
 *
 * Cause (0.1.9, side-session study-rusted-polar-3.md, 2026-12-14): the pink sheen is the SPECULAR colour of the GU Teostra
 * template his materials were built on (teo_body = GU em027_00 mat 1: $Globals fSpecularColor 0.3 / 0.1 / 0.18, R > B > G;
 * teo_alpha, the wing: 0.3 / 0.16 / 0.1; C in the built MRL). A pixel fit of the light his body ADDS in image 13 (top 10 %
 * minus darkest 20 % of a patch, sRGB decoded to linear) matches that colour best (1 : 0.35 : 0.54 against 1 : 0.33 :
 * 0.60; albedo, wing spec and reflection fit worse) and is almost all of it (C, from the pixel fit). The stage's lights are
 * white (C), so the highlight takes the spec colour's hue. 0.1.8 scaled only fAlbedoColor, so the sheen kept the full Polar
 * strength over a darkened body. On Battlequarters the same split shows no magenta part (<= 0.009) on body and wing.
 * He is NOT see-through (study-rusted-polar-2.md, C: body / tail mat 0 BSSolid with FTransparency 1, albedo alpha 255).
 *
 * The numbers (S, +-20 %, blue the least certain): measured from the user's Battlequarters (14) and Polar Field (13)
 * screenshots, one motion-blurred shot per map, per lit material and per channel (scratch rustpolar3 bq.py / bqfit.py /
 * pofit.py):
 *  - fAlbedoColor F = 0.93 / 0.66 / 0.55 on body, wing and severed tail (R, G: body and wing agree within 5 %; B: the
 *    midpoint of body 0.27 and wing 0.83, G: the one knob for "too blue / too orange" is POLAR_ALBEDO_B);
 *  - fSpecularColor x 0.05 (Battlequarters' visible magenta / the Polar Field's, 0.009 / 0.175): body + tail 0.015 /
 *    0.005 / 0.009, wing 0.015 / 0.008 / 0.005;
 *  - CBMaterial fReflectiveColor 0.12 / 0.092 / 0.08 x Battlequarters / Polar ambient = 0.052 / 0.049 / 0.034 (same cube
 *    map and attenuation on both maps, C; so only the ambient-scaled part goes, S). 0.1.2 wrote this field the same way.
 * Body and wing get the same rule, so their brightness relation is their albedo ratio, as on Battlequarters (C).
 * The eye (fSpecularColor 0 / 0 / 0, 'unlit') is skipped. Battlequarters and every other stage: the stage test returns at
 * once (C), nothing changes there.
 *
 * GU runtime (C, MHGU 1.4 main): a model's materials are this+0xf8[i], i < this+0xfc (0x890adc). The model setup 0x88f024
 * clones each material of its rModel through the material's vt slot 0x1c (0xb0cc8c: a new object, its parameter block
 * copied by 0xb0cf3c into a new allocation, its +0x34), so the constants written here are his model's own (S: the copy
 * read, not the allocator). Constant set = the material's vt slot 0x5c (0xb12948; GU's material animation evaluator
 * 0xb0ea4c calls it per track): (mat, constant-buffer state word, variable word, float *): it finds the descriptor whose
 * a >> 20 is the word's record (count +0x94, index table +0x84, 12-byte descriptors at +0x34; linear for <= 2, else a
 * binary search) and stores into its data (descriptor +4 & ~0xF) at float (var >> 12) & 0x3ff, (var >> 10 & 3) + 1
 * columns, (var >> 8 & 3) + 1 rows. The read below walks the same descriptors. No dirty flag: the draw-time apply
 * 0xb10b3c -> 0xb124c4 copies the data into a transient ring each time it applies the material (S, close to C). Slot 0x2c
 * (0xb0dcd4, GU's own albedo tint, 0x72c08) is not used: it also writes CBMaterial fTransparency.
 * Which material: recognised by its fSpecularColor, the template's or ours (body or wing kind); anything else (the eye, or
 * a GU tint running through the spec field) is skipped this frame. Then each of the three fields on its own, per frame:
 * template value -> write ours; ours -> nothing; anything else (a GU tint running through it) -> left alone, written
 * again once GU returns it to the template (S).
 * Severed tail (S): GU Kushala's cut object 0 is embedded in the monster at this+0x7720 (spawnCutPart 0xc2330, C in
 * monsters/4u/gogmazios/module/em089_break.h / em089_pile.c), type byte +0x1474 = 1 when manifest field 1 (his tail model,
 * build_em024_01_arc.py MODELS) exists; it is a uModel (mesh-group bits +0x110, C there), so its materials are +0xf8 /
 * +0xfc as the monster's (S: same base layout, not read for this class). Guarded by count 1..16 and non-null pointers.
 * Hook: GU Kushala Daora's slot 132 0xdffdd8 entry (per frame on every machine, as Monoblos' em007_01_mat.c; return 0 =
 * GU's body runs on). Visual and local only: nothing goes online, no fixed address beyond GU's vtables. */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define POLAR_FIELD   20u              /* GU stage of quest 11148 (EN_STAGE; no map package is an alias of it) */
#define CB_GLOBALS    0x7b2c216du      /* $Globals' state word (tools/mrl_build.py state_word) */
#define GL_RECORD     (CB_GLOBALS & 0xfffu)
#define CB_MATERIAL   0x6c801214u      /* CBMaterial's state word (tools/mrl_build.py state_word): record 0x214 */
#define MAT_RECORD    (CB_MATERIAL & 0xfffu)
#define ALBEDO_AT     1u               /* fAlbedoColor: $Globals float 1, 1 x 3 (tools/mrl.py cb_layout) */
#define SPEC_AT       44u              /* fSpecularColor: $Globals float 44, 1 x 3 */
#define REFL_AT       4u               /* fReflectiveColor: CBMaterial float 4, 1 x 3 */
#define VAR3(rec, at) (((rec) << 22) | ((at) << 12) | (2u << 10) | (0u << 8) | 1u)   /* tools/mrl_anim.py */
#define ALBEDO_VAR    VAR3(GL_RECORD, ALBEDO_AT)
#define SPEC_VAR      VAR3(GL_RECORD, SPEC_AT)
#define REFL_VAR      VAR3(MAT_RECORD, REFL_AT)
#define CUT_TAIL      0x7720u          /* embedded cut object 0 (spawnCutPart 0xc2330; em089_break.h) */
#define CUT_TYPE      0x1474u          /* u8 1 = tail (manifest field 1) */

typedef void (*setConst_t)(void *mat, uint32_t cb_word, uint32_t var_word, const float *v);

/* fAlbedoColor on the Polar Field, all lit materials (0.1.9, S from the user's screenshots, +-20 %). Blue is the least
 * certain number: raise POLAR_ALBEDO_B if he looks too orange, lower it if he looks too blue. */
#define POLAR_ALBEDO_R  0.93f
#define POLAR_ALBEDO_G  0.66f
#define POLAR_ALBEDO_B  0.55f
#define SPEC_SCALE      0.05f   /* Battlequarters' visible magenta spec / the Polar Field's (0.009 / 0.175) */
static const float k_albedo_ours[3] = {POLAR_ALBEDO_R, POLAR_ALBEDO_G, POLAR_ALBEDO_B};
static const float k_albedo_tpl[3] = {1.0f, 1.0f, 1.0f};               /* GU's template fAlbedoColor */
/* fReflectiveColor: teo's 0.12 / 0.092 / 0.08 x Battlequarters / Polar AmbientLight (0.55 / 0.73 / 0.73 over 1.275 /
 * 1.365 / 1.725, m26a02d-f / m20a01d-f, C) = 0.052 / 0.049 / 0.034 */
static const float k_refl_tpl[3] = {0.12f, 0.092f, 0.08f};
static const float k_refl_ours[3] = {0.12f * 0.55f / 1.275f, 0.092f * 0.73f / 1.365f, 0.08f * 0.73f / 1.725f};

/* the two lit kinds, recognised by their fSpecularColor (template = teo_body / teo_alpha, C in the built MRL) */
static const float k_spec_tpl[2][3] = {{0.3f, 0.1f, 0.18f}, {0.3f, 0.16f, 0.1f}};   /* body (and tail), wing */
static const float k_spec_ours[2][3] = {{0.3f * SPEC_SCALE, 0.1f * SPEC_SCALE, 0.18f * SPEC_SCALE},
                                        {0.3f * SPEC_SCALE, 0.16f * SPEC_SCALE, 0.1f * SPEC_SCALE}};

/* the material's data of constant buffer `record`, or 0 (the descriptor walk of vt slot 0x5c) */
static float *cb_data(void *m, uint32_t record)
{
    uint32_t n = FIELD(uint32_t, m, 0x94);
    const uint32_t *idx = FIELD(const uint32_t *, m, 0x84);
    const uint8_t *desc = FIELD(const uint8_t *, m, 0x34);
    if (!idx || !desc) return 0;
    for (uint32_t k = 0; k < n; k++) {
        const uint8_t *d = desc + 12 * idx[k];
        if (FIELD(uint32_t, d, 0) >> 20 == record)
            return (float *)(uintptr_t)(FIELD(uint32_t, d, 4) & ~0xfu);
    }
    return 0;
}

static int near(float a, float b)
{
    float d = a - b;
    return d < 0.0005f && d > -0.0005f;
}

static int near3(const float *a, const float *b)
{
    return near(a[0], b[0]) && near(a[1], b[1]) && near(a[2], b[2]);
}

/* one field: template -> write ours (returns 1); ours or anything else (a GU tint) -> nothing (returns 0) */
static uint32_t set_field(void *m, const float *cur, const float *tpl, const float *ours, uint32_t cb, uint32_t var)
{
    float v[4];
    if (!near3(cur, tpl)) return 0;                   /* ours already, or a GU tint running: left alone */
    v[0] = ours[0]; v[1] = ours[1]; v[2] = ours[2]; v[3] = 0.0f;
    FIELD(setConst_t *, m, 0)[0x5c / 4](m, cb, var, v);
    return 1;
}

/* 0.1.11 (2026-12-14 night, study-rusted-polar-fog-2.md section 3): the pale "ghost" body at a distance is stage 20's
 * ColorFog (m20a01d-f, C). The membrane shows no fog in the user's far shot, the body does. 0.1.10 moved the body's
 * render pass 12 -> 13 (set_pass, removed now; its log never came back). Body / tail and wing materials differ ONLY in
 * material-level state (C, the built arc: raster state RSMesh vs RSMeshBias10, FTransparency vs FTransparencyAlpha
 * shader variant, type, pass + alpha-test bits, fSpecularColor); their textures are the same ones. So on the Polar Field
 * his model's mat 0 (body) and the severed tail's mat 0 are drawn with HIS WING MATERIAL itself, whichever of those
 * words is the fog switch (S that the fog then goes: the wing is unfogged in the same shot).
 * GU's own runtime call (C, MHGU 1.4 main):
 *  - getMaterial 0x890adc(model, i) = model+0xf8[i]; setMaterial 0x890ae8(model, mat, i): when mats[i] != mat, releases
 *    the old one (its vt +0x18 = 0xb04c0c: atomic --[+8], at 0 destroys / hands it to the resource manager), stores mat,
 *    AddRefs it (0xb04a90: atomic ++[+8]), sets model+0x168 when mat+0x74, then releases and clears the model's 16
 *    cached draw entries at +0x260 (stride 32) and marks them 0xbeaf;
 *  - GU calls it at run time from a monster's slot 132: Teostra's 0xe0402c (r8 = this) at 0xe04684 / 0xe04698 swaps
 *    his model's mats 1 / 3. Our hook is Kushala's slot 132 (0xdffdd8), the same point of the frame (C);
 *  - the severed tail (this+0x7720) is a uModel: its ctor 0x73398 -> 0x717b8 -> 0x53985c -> 0x9396a8 -> uModel ctor
 *    0x88e71c (C), so the +0xf8 / +0x168 / +0x260 fields are its own.
 * References: setMaterial AddRefs the wing once per slot it is put in; each model releases its slots once when it goes
 * (balanced, cross-model share as GU's Teostra). The replaced body material: setMaterial drops the model's reference;
 * we AddRef it first and release it SWAP_HOLD frames later through its vt +0x18, so a draw list the render side built
 * in an earlier frame never names a freed material (S: the draw-list build reads the array per draw, 0x89385c). The
 * held pointer belongs to one monster of one quest run (port_quest_run): if that changes before the release, it is
 * dropped unreleased (one material kept until the heap goes; never a release of a stale pointer).
 * Body under the wing's alpha test (ref 0x80): body texels have alpha 255 and it is the same texture (C,
 * study-rusted-polar-2.md) -> no holes. polar_look then sees slot 0 as wing kind: albedo / reflection the same numbers,
 * specular the wing's x 0.05 (not visible). Visual and local: each machine swaps on its own, nothing goes online, no
 * arc / MRL / MOD change; Battlequarters and every other stage untouched (stage test first). */
typedef void *(*matGet_t)(void *model, uint32_t i);
typedef void (*matSet_t)(void *model, void *mat, uint32_t i);
typedef void (*matRef_t)(void *mat);
#define matGet        FN(matGet_t, 0x890adc)   /* uModel getMaterial */
#define matSet        FN(matSet_t, 0x890ae8)   /* uModel setMaterial (release old, AddRef new, clear draw cache) */
#define matRef        FN(matRef_t, 0xb04a90)   /* material AddRef (atomic +8) */
#define MAT_RELEASE   0x18u                    /* material vt slot: release (0xb04c0c) */
#define SWAP_HOLD     8u                       /* frames the replaced material is held before its release */

static void *s_old[2];         /* replaced body material, held SWAP_HOLD frames (0 his model, 1 the severed tail) */
static uint32_t s_wait[2];
static void *s_swap_self;      /* monster + quest run the swaps belong to */
static uint32_t s_swap_run;
static uint32_t s_swapped;     /* bit 0 his model swapped, bit 1 the severed tail; bits 2 / 3 a repeat logged */

/* a model's material count, 0 when not set up (guards every getMaterial / setMaterial) */
static uint32_t mat_count(void *model)
{
    uint32_t n = FIELD(uint32_t, model, 0xfc);
    return FIELD(void **, model, 0xf8) && n <= 16 ? n : 0;
}

/* mat 0 of `model` -> `wing` (k 0 his model, 1 the severed tail) whenever mat 0 is the body kind (so also again if
 * GU ever sets the model up anew); logged once per model */
static void wing_on_body(void *model, void *wing, uint32_t k)
{
    void *body;
    float *gl;
    uint32_t again;
    if (s_old[k] || !wing || !mat_count(model)) return;
    body = matGet(model, 0);
    gl = body ? cb_data(body, GL_RECORD) : 0;
    if (!gl || body == wing) return;
    if (!near3(gl + SPEC_AT, k_spec_tpl[0]) && !near3(gl + SPEC_AT, k_spec_ours[0])) return;   /* not body kind */
    matRef(body);                     /* ours: kept alive while earlier frames' draw lists may still name it */
    matSet(model, wing, 0);
    s_old[k] = body;
    s_wait[k] = SWAP_HOLD;
    again = s_swapped & (1u << k);
    s_swapped |= 1u << k;
    if (again && s_swapped & (4u << k)) return;                  /* a repeat already logged */
    if (again) s_swapped |= 4u << k;
    logf("rkport: Polar Field (stage %u, quest %u): %s material 0 (body) -> his wing material (fog as the wing; "
         "the old one released in %u frames)%s", POLAR_FIELD, port_quest_id(), k ? "severed-tail" : "his", SWAP_HOLD,
         again ? " - AGAIN: GU had set the body material back" : "");
}

/* the delayed releases, once per frame of the same monster */
static void release_held(void)
{
    for (uint32_t k = 0; k < 2; k++)
        if (s_old[k] && !--s_wait[k]) {
            void *m = s_old[k];
            s_old[k] = 0;
            FIELD(matRef_t *, m, 0)[MAT_RELEASE / 4](m);       /* vt +0x18: release (0xb04c0c) */
        }
}

/* the lit materials of one model (his model or the severed tail) */
static void polar_look(void *model)
{
    uint32_t n = FIELD(uint32_t, model, 0xfc);
    void **mats = FIELD(void **, model, 0xf8);
    if (!mats || !n || n > 16) return;                            /* model not set up yet: next frame */
    for (uint32_t i = 0; i < n; i++) {
        void *m = mats[i];
        float *gl = m ? cb_data(m, GL_RECORD) : 0, *mc;
        uint32_t kind;
        if (!gl) continue;
        for (kind = 0; kind < 2; kind++)
            if (near3(gl + SPEC_AT, k_spec_tpl[kind]) || near3(gl + SPEC_AT, k_spec_ours[kind])) break;
        if (kind == 2) continue;                                  /* eye (0 / 0 / 0) or a GU spec tint: skipped */
        set_field(m, gl + ALBEDO_AT, k_albedo_tpl, k_albedo_ours, CB_GLOBALS, ALBEDO_VAR);
        set_field(m, gl + SPEC_AT, k_spec_tpl[kind], k_spec_ours[kind], CB_GLOBALS, SPEC_VAR);
        mc = cb_data(m, MAT_RECORD);
        if (mc) set_field(m, mc + REFL_AT, k_refl_tpl, k_refl_ours, CB_MATERIAL, REFL_VAR);
    }
}

/* hook em024_01_mat: uEm024_00 slot 132 entry 0xdffdd8, r0 = this */
int em024_01_mat_c(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    if (!self || FIELD(uint16_t, self, EN_ID) != RUSTED_KUSHALA_DAORA_EM_ID) return 0;
    if (FIELD(uint8_t, self, EN_STAGE) != POLAR_FIELD) return 0;
    if (self != s_swap_self || port_quest_run() != s_swap_run) {         /* a new monster / quest run */
        s_swap_self = self; s_swap_run = port_quest_run();
        s_old[0] = s_old[1] = 0; s_swapped = 0;                          /* stale holds dropped, never released */
    }
    release_held();
    polar_look(self);
    if (FIELD(uint8_t, self, CUT_TAIL + CUT_TYPE) == 1) polar_look((uint8_t *)self + CUT_TAIL);
    if (mat_count(self) > 1) {
        void *wing = matGet(self, 1);
        float *gl = wing ? cb_data(wing, GL_RECORD) : 0;
        if (gl && (near3(gl + SPEC_AT, k_spec_tpl[1]) || near3(gl + SPEC_AT, k_spec_ours[1]))) {   /* wing kind */
            wing_on_body(self, wing, 0);
            if (FIELD(uint8_t, self, CUT_TAIL + CUT_TYPE) == 1) wing_on_body((uint8_t *)self + CUT_TAIL, wing, 1);
        }
    }
    return 0;
}
