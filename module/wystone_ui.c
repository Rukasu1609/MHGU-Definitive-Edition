/* wystone_ui.c: the Wystone selection as an entry of GU's Item Box menu (notes/apex-wystones.md "Wystone selection UI"
 * and "The Item Box menu"). C = read in code / data, S = strong, G = guess. GU = MHGU 1.4 main offsets.
 *
 * GU's Item Box menu (C): uUIItemBox (ctor 0x712584, update vt9 0x713db8) owns a cUIOLeftMenu (object 0, a
 * cUIOListWindow) of type 0 (+0x98, set by 0x5c3fac from 0x713b74: the village box; type 1 is the 5-entry box of
 * mode +0x3c = 1). Its 9 rows are the GUI elements 3, 4, 5, 6, 9, 10, 11, 13, 31 (0x16328f0) with the Lb_ItemBoxMsg
 * strings 1, 2, 3, 4, 8, 5, 7, 6, 225 (byte table 0x1632974), set each frame by the loop at 0x5c20b0 (row r4,
 * element r5, highlight where r9 = the cursor row). The entry count is 9, 8 while Provision Division is locked
 * (0x191688), at the cursor setup 0x714598 and the menu setup 0x713b74 / 0x5c3fac (+0x5c). The cursor is
 * uUIItemBox+0x12c (row +0x139 = cursor+0xd); confirm (pad +0x6bfc & 0x2000) stores the row at +0x74 (0x714170) and
 * runs case 0..8 (0x7141b4): case 5 (Manage Equipment) = 0x714b20: the sub-cursor +0x150 (6 rows), the sub-list
 * 0x5c4108(menu, subtype 3, 6) (+0x9c, rows of the child +0xb4), state +0x40 = 3, whose update 0x718084 reads the
 * sub-cursor (+0x84) until B (0x4000) closes it (0x714598, state 1). The sub-list rows are the menu's elements 18,
 * 19, 20, 21, 29, 30, texts by subtype at 0x5c22d8 (0x56fc58(menu, element, 1, 1, 22, string): 22 = Lb_ItemBoxMsg's
 * slot, 0x55bac0 resolves it to the char * that 0x547564 sets, 0x545630 shows the element). The sub-list window
 * (element 15) and the cursor frame (cUIOListWindow 0x5c56e8) sit at the cursor row x the row spacing.
 *
 * Ours: one more entry after GU's last (index = GU's count: 9, or 8 with Provision Division locked). Ten entries do
 * not fit the 9 rows: the rows scroll by one (s_off) while the cursor is on the tenth; the shifted rows get GU's own
 * strings back, the highlight (r9), the sub-list window and the cursor frame the row minus s_off. Confirming the entry
 * opens a sub-list (subtype 6, which GU's text switch skips) of two rows, one per slot, showing the slot's stone; A
 * cycles the slot through no stone, Brace Lv1 / Lv2, Force Lv1 / Lv2, Element Lv1 / Lv2, Drive Lv1 / Lv2 (a type
 * the other slot holds is skipped: 4U never equips one type twice, wystone.c), B goes back like GU's sub-lists.
 * Each change is written to the character at once (saved with it, like gear). Village box (mode 0) only.
 *
 * The selection (sUserInfo reserved block, notes/save-store.md): +0x3694 / +0x3695 the slot types (4U types 1..4),
 * +0x3696 / +0x3697 their levels (1 / 2); a type of 0 = no stone. Proto Drive (type 5) is not offered (4U, C). */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "frenzy.h"      /* HI_ENTRY */
#include "wystone.h"
#include "wystone_ui.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define USERINFO    0x1897f78u   /* sUserInfo: the loaded character (save.c, items.c) */
#define SEL_TYPE    0x3694u      /* + slot */
#define SEL_LEVEL   0x3696u      /* + slot */
#define PAD         0x188c670u   /* the pad object pointer (0x713db8 reads +0x6bfc through GOT 0x183931c) */
#define PAD_TRIG    0x6bfc
#define PAD_REPEAT  0x6c34
#define BTN_OK      0x2000       /* 0x718084: confirm */
#define BTN_BACK    0x4000       /* 0x718084: back */
#define PROVISION   0x18581c8u   /* the object 0x191688 asks (GOT 0x1838d98): 1 = Provision Division unlocked */
#define GU_LABELS   0x1632974u   /* the rows' Lb_ItemBoxMsg strings */
#define VT_LEFTMENU 0x1771188u   /* cUIOLeftMenu's vtable */
#define MSG_SLOT    22           /* Lb_ItemBoxMsg's message slot (0x5c20c4) */
#define ROWS        9            /* 0x5c212c */
#define OUR_CASE    9            /* +0x74 while our sub-list is open: past GU's cases 0..8 (their bhi skips it) */
#define OUR_SUBTYPE 6            /* +0x9c: GU's subtypes are 1..5 (0x5c22d8) */
#define SUB_ELEM0   18           /* the sub-list rows' elements: 18, 19 */

typedef uint32_t (*provision_t)(void *);
typedef void (*cursor_setup_t)(void *cursor, uint32_t rows, uint32_t cols, uint32_t z);
typedef void (*cursor_mode_t)(void *cursor, uint32_t mode);
typedef void (*cursor_move_t)(void *cursor, uint32_t buttons);
typedef void *(*ui_obj_t)(void *unit, uint32_t index);
typedef void (*menu_sub_t)(void *menu, uint32_t subtype, uint32_t rows);
typedef void (*menu_sub_flags_t)(void *menu, uint32_t on);
typedef void (*se_t)(uint32_t z, uint32_t se);
typedef void (*box_top_t)(void *box);
typedef void (*msg_set_t)(void *menu, uint32_t elem, uint32_t a, uint32_t b, uint32_t slot, uint32_t str);
typedef void (*gui_text_t)(void *gui, uint32_t elem, uint32_t a, const char *text);
typedef void (*gui_show_t)(void *gui, uint32_t elem, uint32_t a, uint32_t on);
#define provision_open FN(provision_t, 0x191688)
#define cursor_setup   FN(cursor_setup_t, 0x54edec)
#define cursor_mode    FN(cursor_mode_t, 0x54ecc0)   /* cCursorBase vt6 */
#define cursor_move    FN(cursor_move_t, 0x54ee98)
#define ui_obj         FN(ui_obj_t, 0x65cb3c)
#define menu_sub       FN(menu_sub_t, 0x5c4108)
#define menu_sub_flags FN(menu_sub_flags_t, 0x5c4160)
#define play_se        FN(se_t, 0x54f260)
#define box_top        FN(box_top_t, 0x714598)
#define msg_set        FN(msg_set_t, 0x56fc58)
#define gui_text       FN(gui_text_t, 0x547564)
#define gui_show       FN(gui_show_t, 0x545630)

/* our text: items.c LANGS order. The stone names are 4U's item names (items 1237..1240, 1813..1816), the plurals
 * 4U's own words (its text has Wystones / Wyvpierres / Wysteine / Wypietre / wypiedras); the menu entry and "no
 * stone" are ours, built from them. Chinese (4U has none): ours, 抗龍石 / 抗龙石 after 4G's 抗竜石, the four stones
 * named by their effect (defense, element, attack, Mind's Eye), GU's full-width colon; every character occurs in
 * GU's own chT / chS text. */
static const struct { const char *entry, *none, *stone[4][2]; } s_text[7] = {
    { "Manage Wystones", "No Wystone",
      { { "Wystone Lv1: Brace", "Wystone Lv2: Brace" }, { "Wystone Lv1: Element", "Wystone Lv2: Element" },
        { "Wystone Lv1: Force", "Wystone Lv2: Force" }, { "Wystone Lv1: Drive", "Wystone Lv2: Drive" } } },
    { "Wyvpierres", "Aucune Wyvpierre",
      { { "Wyvpierre NV1 : Acier", "Wyvpierre NV2 : Acier" }, { "Wyvpierre NV1 : Élém.", "Wyvpierre NV2 : Élém." },
        { "Wyvpierre NV1 : Force", "Wyvpierre NV2 : Force" }, { "Wyvpierre NV1 : Zèle", "Wyvpierre NV2 : Zèle" } } },
    { "Wysteine verwalten", "Kein Wystein",
      { { "WysteinSt1: Stärkung", "WysteinSt2: Stärkung" }, { "Wystein St1: Element", "Wystein St2: Element" },
        { "Wystein St1: Wucht", "Wystein St2: Wucht" }, { "Wystein St1: Antrieb", "Wystein St2: Antrieb" } } },
    { "Wypietre", "Nessuna Wypietra",
      { { "Wypietra lv1: tonico", "Wypietra lv2: tonico" }, { "Wypietra lv1: elemen.", "Wypietra lv2: elemen." },
        { "Wypietra lv1: forza", "Wypietra lv2: forza" }, { "Wypietra lv1: slancio", "Wypietra lv2: slancio" } } },
    { "Gestionar wypiedras", "Sin wypiedra",
      { { "Wypiedra nv1: sujec.", "Wypiedra nv2: sujec." }, { "Wypiedra nv1: elemen.", "Wypiedra nv2: elemn." },
        { "Wypiedra nv1: fuerza", "Wypiedra nv2: fuerza" }, { "Wypiedra nv1: impulso", "Wypiedra nv2: impul." } } },
    { "管理抗龍石", "無抗龍石",
      { { "抗龍石Lv1：防禦", "抗龍石Lv2：防禦" }, { "抗龍石Lv1：屬性", "抗龍石Lv2：屬性" },
        { "抗龍石Lv1：攻擊", "抗龍石Lv2：攻擊" }, { "抗龍石Lv1：心眼", "抗龍石Lv2：心眼" } } },
    { "管理抗龙石", "无抗龙石",
      { { "抗龙石Lv1：防御", "抗龙石Lv2：防御" }, { "抗龙石Lv1：属性", "抗龙石Lv2：属性" },
        { "抗龙石Lv1：攻击", "抗龙石Lv2：攻击" }, { "抗龙石Lv1：心眼", "抗龙石Lv2：心眼" } } },
};

/* the cycle: no stone, then each type at Lv1 and Lv2 in the maintainer's order */
static const uint8_t s_order[4] = { WYSTONE_BRACE, WYSTONE_FORCE, WYSTONE_ELEMENT, WYSTONE_DRIVE };

static uint32_t s_lang;          /* items.c LANGS index */
static uint32_t s_count;         /* menu entries with ours (GU's count + 1) */
static uint32_t s_off;           /* the rows' scroll: row r shows entry r + s_off */

void wystone_ui_lang(uint32_t lang) { s_lang = lang < 7 ? lang : 0; }

static uint8_t *userinfo(void) { return *(uint8_t **)MAIN(USERINFO); }

int wystone_sel(int slot, int *type, int *level)
{
    const uint8_t *u = userinfo();
    if (!u || slot < 0 || slot > 1) return 0;
    uint8_t t = u[SEL_TYPE + slot], l = u[SEL_LEVEL + slot];
    if (t < WYSTONE_BRACE || t > WYSTONE_DRIVE || (l != 1 && l != 2)) return 0;
    *type = t;
    *level = l;
    return 1;
}

const char *wystone_name(int type, int level)
{
    if (type < WYSTONE_BRACE || type > WYSTONE_DRIVE || (level != 1 && level != 2)) return 0;
    return s_text[s_lang].stone[type - 1][level - 1];
}

static const char *slot_text(int slot)
{
    int t, l;
    if (!wystone_sel(slot, &t, &l)) return s_text[s_lang].none;
    return wystone_name(t, l);
}

/* A on a slot: the next stone of the cycle that the other slot does not hold */
static void cycle(int slot)
{
    uint8_t *u = userinfo();
    int t, l, other = 0, ol, pos = 0;
    if (!u) return;
    if (wystone_sel(slot, &t, &l))
        for (int k = 0; k < 4; k++) if (s_order[k] == t) pos = 1 + 2 * k + (l - 1);
    if (!wystone_sel(1 - slot, &other, &ol)) other = 0;
    do pos = (pos + 1) % 9; while (pos && s_order[(pos - 1) / 2] == other);
    u[SEL_TYPE + slot] = pos ? s_order[(pos - 1) / 2] : 0;
    u[SEL_LEVEL + slot] = pos ? (uint8_t)(1 + (pos - 1) % 2) : 0;
    logf("wystone ui: slot %u = type %u level %u", slot, u[SEL_TYPE + slot], u[SEL_LEVEL + slot]);
}

static void set_text(uint8_t *menu, uint32_t elem, const char *text)
{
    void *gui = FIELD(void *, menu, 0x24);
    gui_text(gui, elem, 1, text);
    gui_show(gui, elem, 1, 1);
}

/* the rows' scroll for the cursor row c (the cursor frame is placed before the rows: each user follows the cursor) */
static uint32_t scroll(uint32_t c)
{
    if (c < s_off) s_off = c;
    if (c >= s_off + ROWS) s_off = c - (ROWS - 1);
    if (s_count <= ROWS) s_off = 0;
    return s_off;
}

/* 0x5c3fac (cUIOLeftMenu setup: r1 type, r2 entries): the village menu shows one more row while GU's entries leave
 * one free (Provision Division locked) */
int wui_menu_setup_c(uint32_t *regs)
{
    if (regs[R1] != 0) return 0;
    s_count = regs[R2] + 1;
    if (regs[R2] < ROWS) regs[R2]++;
    return 0;
}

/* 0x7145d4 (0x714598, the box's top cursor, r4 the box, r5 GU's entry count): one more entry */
int wui_count_c(uint32_t *regs)
{
    if (FIELD(uint32_t, regs[R4], 0x3c) != 0) return 0;
    s_count = regs[R5] + 1;
    regs[R5]++;
    return 0;
}

/* 0x5c20f8 (the menu's row loop past the row's text, r4 row, r5 element, r8 menu, r9 the highlighted row; the
 * village type only) */
HI_ENTRY(wui_row)
{
    uint8_t *menu = (uint8_t *)hi[2], *cursor = FIELD(uint8_t *, menu, 0x54);
    uint32_t row = regs[R4], c = cursor[0xd], item;
    if (!s_count) return 0;
    ((uint32_t *)hi)[3] = c - scroll(c);                 /* r9, compared with the row by the next instruction */
    if (row >= FIELD(uint32_t, menu, 0x5c)) return 0;   /* GU hid the row */
    item = row + s_off;
    if (item == s_count - 1) set_text(menu, regs[R5], s_text[s_lang].entry);
    else if (s_off) msg_set(menu, regs[R5], 1, 1, MSG_SLOT, ((const uint8_t *)MAIN(GU_LABELS))[item]);
    return 0;
}

/* 0x5c2610 (the sub-list window's place: r0 the menu type, r1 the cursor row) */
int wui_panel_c(uint32_t *regs)
{
    if (regs[R0] == 0) regs[R1] -= scroll(regs[R1]);
    return 0;
}

/* 0x5c5700 (cUIOListWindow's cursor frame, r4 the list, r2 the cursor row): the scrolled village menu */
int wui_frame_c(uint32_t *regs)
{
    uint8_t *list = (uint8_t *)regs[R4];
    if (FIELD(uint32_t, list, 0) == MAIN(VT_LEFTMENU) && FIELD(uint32_t, list, 0x98) == 0) regs[R2] -= scroll(regs[R2]);
    return 0;
}

/* 0x5c25cc (the menu's sub-list texts done, r8 the menu): our sub-list's two rows */
HI_ENTRY(wui_subtext)
{
    uint8_t *menu = (uint8_t *)hi[2];
    (void)regs;
    if (FIELD(uint32_t, menu, 0x98) != 0 || FIELD(uint32_t, menu, 0x9c) != OUR_SUBTYPE) return 0;
    for (int k = 0; k < 2; k++) set_text(menu, SUB_ELEM0 + k, slot_text(k));
    return 0;
}

/* 0x71416c (the box's confirm in state 1: r4 the box, r5 the entry): ours opens its sub-list like 0x714b20 (Manage
 * Equipment) and the frame ends at 0x714298, past GU's cases */
int wui_open_c(uint32_t *regs)
{
    uint8_t *box = (uint8_t *)regs[R4];
    if (FIELD(uint32_t, box, 0x3c) != 0 || !s_count || regs[R5] != s_count - 1) return 0;
    FIELD(uint32_t, box, 0x74) = OUR_CASE;
    FIELD(uint32_t, box, 0x58) = 1;
    FIELD(uint32_t, box, 0x84) = 0;
    FIELD(uint32_t, box, 0x88) = 0;
    cursor_mode(box + 0x12c, 1);
    cursor_setup(box + 0x150, 2, 1, 0);
    cursor_mode(box + 0x150, 0);
    void *menu = ui_obj(box, 0);
    menu_sub(menu, OUR_SUBTYPE, 2);
    menu_sub_flags(menu, 1);
    FIELD(uint32_t, box, 0x40) = 3;
    play_se(0, 1);
    logf("wystone ui: open (slots %u / %u)", userinfo() ? userinfo()[SEL_TYPE] : 0, userinfo() ? userinfo()[SEL_TYPE + 1] : 0);
    return 1;
}

/* 0x7140fc (the box's state 3 before its case switch, r4 the box): our sub-list's update, as 0x718084's: A cycles
 * the slot, B closes (back to the top list, 0x713db8's path when the case returns 0), else the cursor moves */
int wui_sub_c(uint32_t *regs)
{
    uint8_t *box = (uint8_t *)regs[R4], *pad = *(uint8_t **)MAIN(PAD);
    if (FIELD(uint32_t, box, 0x74) != OUR_CASE || FIELD(uint32_t, box, 0x58) != 1 || !pad) return 0;
    uint32_t in = FIELD(uint32_t, pad, PAD_TRIG);
    if (in & BTN_OK) {
        cycle((int)FIELD(uint32_t, box, 0x84) & 1);
        play_se(0, 6);
    } else if (in & BTN_BACK) {
        FIELD(uint32_t, box, 0x58) = 0;
        cursor_mode(box + 0x12c, 0);
        cursor_mode(box + 0x150, 2);
        play_se(0, 2);
        box_top(box);
        FIELD(uint32_t, box, 0x40) = 1;
    } else {
        cursor_move(box + 0x150, FIELD(uint32_t, pad, PAD_REPEAT) | in);
        FIELD(uint32_t, box, 0x84) = (box[0x15e] * FIELD(uint16_t, box, 0x160) + box[0x15d]) & 0xffff;
    }
    return 0;
}
