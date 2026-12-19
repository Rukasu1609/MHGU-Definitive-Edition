/* melody_hud.c: a Hunting Horn's melodies always on the quest HUD, under the health bar in two columns of four (the
 * maintainer's design A, validated 2026-12-19 on a mockup: 4U shows them on its touch screen).
 *
 * GU's own list is the quest Start menu's Melody Effects panel, cUIOCPanelScore (DTI 0x18a1688, custom_panel.gui,
 * created by uUIQuestStartMenu_vt18 0x677d0c as its object 0x21): its setup 0x652fc4 reads the hunter's horn and
 * fills rows Anm_melody_1..8 (notes and their colours, the effect's name in the game's language, the active
 * highlight 0x653534). The HUD (uUIHud, 24 object slots, setup slot 18 0x6657d0) gets one more of these panels in its
 * slot 0x15, which GU leaves empty and shows and hides with the rest of the HUD (uUIHud_vt9 0x66601c, slots
 * 0..0x17). hud13_flute.gui, the horn's own HUD, has no text object for the names.
 *
 * The HUD's constructor gets a copy of its vtable at its vptr store 0x6656d4 (r1 = GU's vptr), as resultskip.c's
 * result screen. That is the in-place constructor 0x6656b8, which the quest's UI builder 0x55e1a8 runs after its new
 * 0x66567c; the DTI's newInstance 0x66557c (store 0x6655c0) never ran in a quest (test 2, 2026-12-19: no log line
 * from the setup). GU's setup is not patched, so MHGU Recomp keeps it compiled; only the constructor (once per quest)
 * runs in its interpreter. The panel gets a GUI of its own (creation flag 2: the registration 0x65c2e4 otherwise
 * shares the unit's GUI of the same file, C): custom_panel.gui also holds the HUD's chat, skill and action lists
 * under one root. In its own GUI the file's other parts are hidden, and the panel alone is moved and scaled, its
 * window, title and line hidden. GU's quest-end hide of the HUD (0x6667dc) goes slot by slot and skips 0x15, so
 * hud_hide adds it.
 *
 * MHGU Recomp (0.23.1) at 16:10 with UIAnchor Edges shows the list 80 units lower while the Start menu is open, and
 * Ryujinx does not. Recomp anchors each UI draw by its depth and position: the draws of this HUD layer (z 100) left
 * of x 1000 go to the bottom edge, and a group of draws is moved back by its extent only when its anchors differ.
 * With the menu closed the quest clock (z 100, top right, top-anchored) shares the list's group; with it open
 * nothing does (its hudtrace, 2026-12-19).
 *
 * GU's rows have no background: the mockup's dark strip under each row is added to the row's animation as the file
 * loads (melody_gui), a seventh object hidden in the file, so the Start menu's list stays GU's, and shown by the
 * HUD's panel on its horn's rows. */
#include "game.h"
#include "util.h"
#include "wystone_ui.h"
#include "melody_hud.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define HUD_VT       0x177ab20u
#define HUD_SLOTS    19
#define HUD_SETUP    0x6657d0u
#define HUD_SLOT     0x15
#define OWN_GUI      2             /* creation flag: the object's own cGUI (0x65c2e4, C) */
#define SCORE_DTI    0x18a1688u
#define SCORE_VT     0x1779ca8u
#define SCORE_SLOTS  40
#define SCORE_UPDATE 0x6532a4u     /* slot 19: GU's update, its rows' states 0x65331c (vt39) */
#define SCORE_SONGS  0x8c          /* the horn's song count (0x65344c) */
#define SCORE_ROWS   0x163e1c0u    /* u32 x 8: the rows' instances, 0x653534's table (57 58 59 55 64 65 66 67) */
#define PLAYERS      0x1885b58u    /* sPlayer, as GU's HUD setup reaches it (its GOT slot 0x1838d80; itembox.c) */
#define PL_WEAPON    0x13c4        /* the weapon object; +0x4d4 = its type (C: 0x652fc4 tests 12 for its rows) */
#define WEAPON_HORN  12

/* custom_panel.gui: the panel's root Nul_melody (under the file's root Nul_custom at 0, 0), its window, title, line
 * and title animation */
#define I_FILE_ROOT  0x4b
#define I_ROOT       0x56
static const uint8_t s_hide[] = { 0x61, 0x62, 0x63, 0x5a };
#define ROW0_Y       86.0f         /* Anm_melody_1, then 36 apart */
#define ROW_H        36.0f
#define COL2_X       362.0f        /* the window's width (HD_Anm_Window SclX 17.6 x 20) and a gap */
/* the mockup, in GUI units (1.89 screenshot px each at 2419 px wide): the first row's top-left and the scale */
#define AT_X         280.0f
#define AT_Y         45.0f
#define SCALE        0.56f

typedef void (*setup_t)(void *ui);
typedef const uint8_t *(*hunter_t)(void *players);
typedef void *(*obj_new_t)(void *unit, uint32_t slot, void *dti, void *param, uint32_t flags);
typedef void *(*ui_obj_t)(void *unit, uint32_t slot);
typedef void (*ui_event_t)(void *obj, uint32_t value);
typedef void (*elem_show_t)(void *obj, uint32_t inst, uint32_t elem, uint32_t on);
typedef void (*gui_setf_t)(void *gui, uint32_t inst, float v);
typedef void (*gui_show_t)(void *gui, uint32_t inst, uint32_t on);
/* the local hunter as GU's HUD (0x665ad8, its weapon's HUD) and this panel (0x652fc4) find it while the HUD is set
 * up: sPlayer +0x1c + 4 x the local member */
#define hunter    FN(hunter_t, 0x276278)
#define obj_new   FN(obj_new_t, 0x65ca84)
#define ui_obj    FN(ui_obj_t, 0x65cb3c)
#define slot_hide FN(ui_obj_t, 0x65cc0c)   /* the HUD's slot's object hidden (event 4) */
#define ui_event  FN(ui_event_t, 0x56e0f8)   /* uUIHud_vt18 sends 1 and 2 to each of its objects */
#define elem_show FN(elem_show_t, 0x56e530)  /* a row's element (0x545630: the row's +0xd8 table), as 0x653534 */
#define set_x     FN(gui_setf_t, 0x545a40)   /* instance PosX, +0x90 */
#define set_y     FN(gui_setf_t, 0x545ac0)   /* PosY, +0x94 */
#define set_sclx  FN(gui_setf_t, 0x54606c)   /* SclX, +0xa0 */
#define set_scly  FN(gui_setf_t, 0x5460ec)   /* SclY, +0xa4 */
#define show      FN(gui_show_t, 0x54533c)

/* ---- the row strip: custom_panel.gui patched as it loads ---- */

/* the raw rGUI file, before rGUI_vt16's fixup 0xb7f988 turns these indexes and pool offsets into pointers (C) */
#define G32(f, o)    FIELD(uint32_t, f, o)
#define GUI_MAGIC    0x495547u     /* "GUI" */
#define G_N_ANIM     0x28          /* the counts: animations, their objects, object-sequences, params, instances */
#define G_N_OBJ      0x30
#define G_N_OSEQ     0x34
#define G_N_PARAM    0x38
#define G_N_INST     0x44
#define G_ANIMS      0xa4          /* 24 B: +4 objects u16, sequences u16; +8 objects but the root and nulls u16 (so
                                      in all 33 of this file); +0xc first object; +0x10 name */
#define G_OBJS       0xac          /* 36 B: id, param count (byte), sibling, child, name, class, first param, first
                                      object-sequence, extra; an animation's objects are consecutive */
#define G_OSEQS      0xb0          /* 16 B, an object's per sequence: byte 2 param overrides, byte 3 tracks */
#define G_PARAMS     0xb4          /* 20 B: +4 type, +0xc name, +0x10 its value or pool offset */
#define G_BYTES      0x10c         /* pools: Visible (type 3), */
#define G_WORDS      0x110         /* PosX / PosY (2) and Texture's ID (7), */
#define G_VECS       0x114         /* 4 floats (4) */
#define G_ANIM_SIZE  24
#define G_OBJ_SIZE   36
#define G_OSEQ_SIZE  16
#define G_PARAM_SIZE 20
#define RES_ALLOC    0x50          /* rGUI vt: allocate, free (wystone_ui.c gui_patch) */
#define RES_FREE     0x54
#define NONE         0xffffffffu

#define A_ROW        24            /* the animation "melody" each row Anm_melody_N plays: a null root, Txt_note11..14,
                                      Mes_m_effect1 (GU's elements 1..5, 0x653534 / 0x653830) */
#define ROW_OBJS     6
#define STRIP_ELEM   ROW_OBJS      /* the strip: the row's seventh object, its element 6 */
#define O_BAR        152           /* Txt_hs_wind, the hunting skill window: its Texture is HD_custom_pnl2 (ID 11) */
/* the strip, in the row's units from its top-left (ControlPoint 0, as the notes'): HD_custom_pnl2's dark bar with
 * jagged ends (Txt_hs_wind's rect 208,44 .. 448,76 without its clear margin), from 8 left of the first note (x 2)
 * to the name's end (x 112 + 240), 30 high centred on the notes (24) as the mockup's 34 px rows 40 apart; under the
 * notes and the name (Priority 28) as GU's chat bubble Txt_chat (4) under its text (12); the mockup's 78 % */
static const float STRIP_RECT[4] = { 224.0f, 49.0f, 432.0f, 72.0f };
static const float STRIP_SIZE[4] = { 352.0f, 30.0f, 0.0f, 0.0f };
static const float STRIP_COLOR[4] = { 255.0f, 255.0f, 255.0f, 200.0f };
static const float STRIP_POS[2] = { -6.0f, -3.0f };
#define STRIP_PRIO   4
/* the copied note's params the strip changes: name, type */
enum { P_RECT, P_SIZE, P_COLOR, P_X, P_Y, P_PRIO, P_TEX, P_VISIBLE, P_N };
static const struct { char name[16]; uint8_t type; } s_param[P_N] = {
    { "mTextureRect", 4 }, { "Size", 4 }, { "VertexColor", 4 }, { "PosX", 2 }, { "PosY", 2 }, { "Priority", 1 },
    { "Texture", 7 }, { "Visible", 3 },
};

static int s_gui_ok;                 /* custom_panel.gui got the strips */
static uint32_t s_others[32];        /* Nul_custom's children but the panel's root: the HUD's other parts */
static uint32_t s_n_others;

static int str_eq(const char *a, const char *b)
{
    while (*a && *a == *b) a++, b++;
    return *a == *b;
}

static uint8_t *gui_obj(uint8_t *f, uint32_t i)
{
    return f + G32(f, G_OBJS) + G_OBJ_SIZE * i;
}

static uint8_t *gui_par(uint8_t *f, uint32_t p)
{
    return f + G32(f, G_PARAMS) + G_PARAM_SIZE * p;
}

/* the index of object o's param name of type t, NONE = none */
static uint32_t gui_param(uint8_t *f, const uint8_t *o, const char *name, uint8_t t)
{
    for (uint32_t p = G32(o, 0x18); p < G32(o, 0x18) + o[4]; p++)
        if (gui_par(f, p)[4] == t && str_eq(gui_name(f, G32(gui_par(f, p), 12)), name)) return p;
    return NONE;
}

/* the value v (len bytes) at the file's end, param q's offset into pool */
static void gui_pool(uint8_t *out, uint32_t *size, uint8_t *q, uint32_t pool, const void *v, uint32_t len)
{
    for (uint32_t i = 0; i < len; i++) out[*size + i] = ((const uint8_t *)v)[i];
    G32(q, 16) = *size - G32(out, pool);
    *size += len;
}

/* rGUI_vt16 (wystone_ui.c gui_fixup), before GU's fixup: custom_panel.gui's row animation gets a seventh object, a
 * copy of Txt_note11 (a texture) with the strip's params, after the row's last object (the next animations'
 * objects move up one) and its object-sequences after that one's, in a larger copy of the file from the resource's
 * own allocator, as wystone_ui.c's gui_patch; its params after the file's last, its values at the file's end. Each
 * insertion is a multiple of 16 bytes (the objects' array zero padded at its end). Same layout in GU's five
 * languages and HD UI 2.4.5 (its quest_eng.arc copy is GU's byte for byte); any other is left alone, and the HUD
 * gets no list. */
void melody_gui(uint8_t *res)
{
    uint8_t *f = FIELD(uint8_t *, res, 0x64), *out, *a, *src, *last, *q;
    uint32_t first, ns, ins, osi, np, P, size, i, id = 0, prm[P_N], n = 0, root = 0;
    int ok;
    if (!f || G32(f, 0) != GUI_MAGIC || G32(f, G_N_ANIM) <= A_ROW) return;
    a = f + G32(f, G_ANIMS) + G_ANIM_SIZE * A_ROW;
    if (!str_eq(gui_name(f, G32(a, 16)), "melody")) return;     /* not custom_panel.gui */
    first = G32(a, 12), ns = G32(a, 4) >> 16, ins = first + ROW_OBJS;
    ok = (G32(a, 4) & 0xffff) == ROW_OBJS && (G32(a, 8) & 0xffff) == ROW_OBJS - 1 && ins < G32(f, G_N_OBJ) &&
         O_BAR < G32(f, G_N_OBJ) && I_FILE_ROOT < G32(f, G_N_INST);
    src = gui_obj(f, first + 1), last = gui_obj(f, ins - 1);
    ok = ok && str_eq(gui_name(f, G32(src, 16)), "Txt_note11") && str_eq(gui_name(f, G32(last, 16)), "Mes_m_effect1") &&
         G32(last, 8) == NONE && str_eq(gui_name(f, G32(gui_obj(f, O_BAR), 16)), "Txt_hs_wind") &&
         gui_param(f, gui_obj(f, O_BAR), "Texture", 7) != NONE &&
         str_eq(gui_name(f, G32(gui_inst(f, I_FILE_ROOT), 20)), "Nul_custom");
    for (uint32_t k = 0; ok && k < ns; k++)     /* the note's object-sequences: no overrides, no tracks */
        ok = (G32(f + G32(f, G_OSEQS) + G_OSEQ_SIZE * (G32(src, 0x1c) + k), 0) & 0xffff0000u) == 0;
    for (int k = 0; ok && k < P_N; k++) ok = (prm[k] = gui_param(f, src, s_param[k].name, s_param[k].type)) != NONE;
    i = ok ? G32(gui_inst(f, I_FILE_ROOT), 12) : NONE;
    for (uint32_t k = 0; i != NONE; k++) {
        if (k == sizeof s_others / sizeof *s_others || i >= G32(f, G_N_INST)) {
            ok = 0;
            break;
        }
        if (i == I_ROOT) root = 1;
        else s_others[n++] = i;
        i = G32(gui_inst(f, i), 8);
    }
    if (!ok || !root) {
        logf("mhgu-de: melody HUD: custom_panel.gui has another layout: no melody list");
        return;
    }
    np = src[4];
    size = G32(f, 8);
    out = ((void *(*)(void *, uint32_t))(*(uint32_t **)res)[RES_ALLOC / 4])(res, size + pad16(G_PARAM_SIZE * np) +
          G_OSEQ_SIZE * ns + pad16(G_OBJ_SIZE) + 64 + 16);
    if (!out) return;
    for (i = 0; i < size; i++) out[i] = f[i];
    P = G32(out, G_N_PARAM);
    /* the params after the file's last (no index moves) */
    gui_insert(out, &size, G32(out, G_PARAMS) + G_PARAM_SIZE * P, 0, pad16(G_PARAM_SIZE * np));
    for (i = 0; i < G_PARAM_SIZE * np; i++) gui_par(out, P)[i] = gui_par(f, G32(src, 0x18))[i];
    /* the object-sequences after the row's last object's, then the object */
    osi = G32(last, 0x1c) + ns;
    gui_insert(out, &size, G32(out, G_OSEQS) + G_OSEQ_SIZE * osi,
               f + G32(f, G_OSEQS) + G_OSEQ_SIZE * G32(src, 0x1c), G_OSEQ_SIZE * ns);
    gui_insert(out, &size, G32(out, G_OBJS) + G_OBJ_SIZE * ins, src, G_OBJ_SIZE);
    gui_insert(out, &size, G32(out, G_OBJS) + G_OBJ_SIZE * (G32(f, G_N_OBJ) + 1), 0, pad16(G_OBJ_SIZE) - G_OBJ_SIZE);
    /* the links and first indexes past the insertions, the object's own (an ID no other has), the counts */
    for (i = 0; i <= G32(f, G_N_OBJ); i++) {
        uint8_t *o = gui_obj(out, i);
        if (i == ins) continue;
        if (G32(o, 8) != NONE && G32(o, 8) >= ins) G32(o, 8)++;
        if (G32(o, 12) != NONE && G32(o, 12) >= ins) G32(o, 12)++;
        if (G32(o, 0x1c) >= osi) G32(o, 0x1c) += ns;
        if (G32(o, 0) >= id) id = G32(o, 0) + 1;
    }
    q = gui_obj(out, ins);
    G32(q, 0) = id, G32(q, 8) = NONE, G32(q, 12) = NONE, G32(q, 0x18) = P, G32(q, 0x1c) = osi;
    G32(gui_obj(out, ins - 1), 8) = ins;
    for (uint32_t k = 0; k < G32(out, G_N_ANIM); k++) {
        uint8_t *b = out + G32(out, G_ANIMS) + G_ANIM_SIZE * k;
        if (G32(b, 12) >= ins) G32(b, 12)++;
    }
    a = out + G32(out, G_ANIMS) + G_ANIM_SIZE * A_ROW;
    G32(a, 4)++, G32(a, 8)++;       /* their low halves: 7 objects, 6 but the root */
    G32(out, G_N_OBJ) += 1, G32(out, G_N_OSEQ) += ns, G32(out, G_N_PARAM) += np;
    /* the strip's values: the vectors first (16-aligned), the floats, the Visible byte; P - first: the note's
     * param indexes to the copy's */
    size = pad16(size);
    P -= G32(src, 0x18);
    gui_pool(out, &size, gui_par(out, P + prm[P_RECT]), G_VECS, STRIP_RECT, 16);
    gui_pool(out, &size, gui_par(out, P + prm[P_SIZE]), G_VECS, STRIP_SIZE, 16);
    gui_pool(out, &size, gui_par(out, P + prm[P_COLOR]), G_VECS, STRIP_COLOR, 16);
    gui_pool(out, &size, gui_par(out, P + prm[P_X]), G_WORDS, &STRIP_POS[0], 4);
    gui_pool(out, &size, gui_par(out, P + prm[P_Y]), G_WORDS, &STRIP_POS[1], 4);
    gui_pool(out, &size, gui_par(out, P + prm[P_VISIBLE]), G_BYTES, "", 1);     /* hidden: the Start menu's rows */
    G32(gui_par(out, P + prm[P_PRIO]), 16) = STRIP_PRIO;
    G32(gui_par(out, P + prm[P_TEX]), 16) = G32(gui_par(f, gui_param(f, gui_obj(f, O_BAR), "Texture", 7)), 16);
    size = pad16(size);
    G32(out, 8) = size;
    ((void (*)(void *, void *))(*(uint32_t **)res)[RES_FREE / 4])(res, f);
    FIELD(uint8_t *, res, 0x64) = out;
    s_n_others = n;
    s_gui_ok = 1;
    logf("mhgu-de: melody HUD: custom_panel.gui patched: row strip object %u (ID %u), %u -> %u bytes", ins, id,
         G32(f, 8), size);
}

/* ---- the HUD's panel ---- */

static uint32_t s_vt[2 + HUD_SLOTS];   /* offset-to-top, RTTI, the slots */
static int s_vt_ok;
static uint32_t s_pvt[2 + SCORE_SLOTS];   /* the panel's: our object alone gets it */
static int s_pvt_ok;

/* slot 19, each frame the panel is shown: GU's update, then the strips of the horn's rows again (GU's row update
 * 0x65331c gives a row whose song turns active a new sequence (0x56e538), which puts the row's objects back to the
 * file's, the strip hidden; GU shows its notes again, 0x653830; 0xa47950 returns at once on an unchanged one) */
static void panel_update(uint8_t *o)
{
    FN(setup_t, SCORE_UPDATE)(o);
    const uint32_t *rows = (const uint32_t *)MAIN(SCORE_ROWS);
    for (uint32_t k = 0; k < 8 && k < FIELD(uint32_t, o, SCORE_SONGS); k++) elem_show(o, rows[k], STRIP_ELEM, 1);
}

static void hud_setup(void *hud)
{
    FN(setup_t, HUD_SETUP)(hud);
    const uint8_t *pl = hunter(*(void **)MAIN(PLAYERS));
    if (!pl) {
        logf("mhgu-de: melody HUD: GU's HUD has no hunter, no list");
        return;
    }
    if (FIELD(const uint8_t *, pl, PL_WEAPON)[0x4d4] != WEAPON_HORN) return;
    if (!s_gui_ok) {
        logf("mhgu-de: melody HUD: custom_panel.gui was not patched, no list");
        return;
    }
    if (ui_obj(hud, HUD_SLOT)) {
        logf("mhgu-de: melody HUD: the HUD's slot %x is taken, no list", HUD_SLOT);
        return;
    }
    uint8_t *o = obj_new(hud, HUD_SLOT, (void *)MAIN(SCORE_DTI), 0, OWN_GUI);
    if (!o) {
        logf("mhgu-de: melody HUD: GU made no panel");
        return;
    }
    ui_event(o, 1);
    ui_event(o, 2);
    void *gui = FIELD(void *, o, 0x24);
    const uint32_t *rows = (const uint32_t *)MAIN(SCORE_ROWS);
    uint32_t songs = FIELD(uint32_t, o, SCORE_SONGS);
    for (uint32_t k = 0; k < s_n_others; k++) show(gui, s_others[k], 0);
    set_x(gui, I_ROOT, AT_X);
    set_y(gui, I_ROOT, AT_Y - ROW0_Y * SCALE);
    set_sclx(gui, I_ROOT, SCALE);
    set_scly(gui, I_ROOT, SCALE);
    for (uint32_t k = 0; k < sizeof s_hide; k++) show(gui, s_hide[k], 0);
    for (uint32_t k = 4; k < 8; k++) {      /* rows 5..8: the second column */
        set_x(gui, rows[k], COL2_X);
        set_y(gui, rows[k], ROW0_Y + ROW_H * (float)(k - 4));
    }
    for (uint32_t k = 0; k < 8 && k < songs; k++) elem_show(o, rows[k], STRIP_ELEM, 1);
    if (s_pvt_ok) FIELD(uint32_t, o, 0) = (uint32_t)(uintptr_t)&s_pvt[2];
    logf("mhgu-de: melody HUD: %u songs%s", songs, s_pvt_ok ? "" : ", GU's panel vtable (no strip on an active row)");
}

/* the HUD constructor's vptr store */
/* GU's hide-all-UI (0x55e2bc: quest end) hides the HUD's slots 0..0x10 and 0x12..0x14 one by one, 0x6667dc, so the
 * list's slot is hidden with them here (test 7, 2026-12-19: it stayed after abandoning a quest); uUIHud_vt9's loop over
 * slots 0..0x17 shows it again with the others */
int hud_hide_c(uint32_t *regs)
{
    slot_hide((void *)(uintptr_t)regs[R0], HUD_SLOT);
    return 0;
}

int hud_new_c(uint32_t *regs)
{
    if (s_vt_ok && regs[R1] == MAIN(HUD_VT)) regs[R1] = (uint32_t)(uintptr_t)&s_vt[2];
    return 0;
}

/* module_init, before any quest */
void melody_hud_init(void)
{
    const uint32_t *gu = (const uint32_t *)MAIN(HUD_VT - 8);
    for (int k = 0; k < 2 + HUD_SLOTS; k++) s_vt[k] = gu[k];
    s_vt_ok = s_vt[2 + 18] == MAIN(HUD_SETUP);
    s_vt[2 + 18] = (uint32_t)(uintptr_t)hud_setup;
    gu = (const uint32_t *)MAIN(SCORE_VT - 8);
    for (int k = 0; k < 2 + SCORE_SLOTS; k++) s_pvt[k] = gu[k];
    s_pvt_ok = s_pvt[2 + 19] == MAIN(SCORE_UPDATE);
    s_pvt[2 + 19] = (uint32_t)(uintptr_t)panel_update;
    logf("mhgu-de: HUD vtable copy at %x: %s", (uint32_t)(uintptr_t)&s_vt[2],
         s_vt_ok ? "ok" : "NOT used (GU's slot 18 is not its setup: no melody list)");
}
