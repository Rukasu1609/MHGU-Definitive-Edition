/* wystone_ot.c: a Prowler's two Wystones as two Support Moves past its own eight (notes/WYSTONES.md "Prowlers",
 * notes/apex-wystones.md "Prowlers"). GU sites (C as read unless marked):
 *  - the bar: entries 0..8, 0 = GU's "none" (0xff), 1..8 the equipped moves [[pl+0x13c4]+0x247 + index] through
 *    vt+0x5fc = 0x1217d34; 0x1217efc(pl, index, back) steps to the next non-empty entry, 9 hard-coded (its callers:
 *    the input 0x1217d68, the window 0x63c0e8, the touch panel 0x655528). Ours are entries 9 / 10, ids OT_ID(type),
 *    the local Prowler's only.
 *  - the move records: rOtSupportActionBase, 32 bytes, through 0x25608c(res, id) (NULL past the count at res+0x64;
 *    every caller is in the Palico data code 0x25d3c8..0x2646fc): ours copy the Furlask of Healing's, cost 0.
 *  - the state bits 0x12188dc(pl, id) (8 = not now, 4 = gauge too low): ours 8 until the stone is ready.
 *  - the use: the classifier vt+0x5f0 = 0x1218204(pl, u16 *kind, u16 *action, u16 *flags, _, id, _) maps the id to an
 *    action and stores it with vt+0x308 (pl+0x3334), which GU's action message carries to the other machines
 *    (netPlActionVariable, written there to +0x2520 and vt+0x308, S). Ours take the Furlask's action.
 *  - the Furlask's action (kind 4, action 0x23 then 0x25 from frame 80: 0x1205e40 on every machine, S for the
 *    remote's 0x25) plays motion 0xae; its payment, Camouflage clear and heal timer are its own id's case only
 *    (0x120630c, the local copy's), so ours keep the motion alone. At 0x1206380 (frame 80, in the air, both machines)
 *    ours activate the stone and post the Furlask's in-air effect 0x72 (slot 9 of the player's effect shell, which
 *    Camouflage also uses), then leave through the epilogue 0x1206238 past GU's id cases.
 *  - the window's name 0x550ad0 (its text getter's result at 0x550b54) and the icon 0x63b9f4 (ids >= 0x39 but 0xfe
 *    hidden at 0x63ba18). */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "wystone.h"
#include "icons.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define OT_ID_BASE 0xc0u        /* ids past GU's 0..0x39 / 0xfe / 0xff */
#define OT_ID(t)   (OT_ID_BASE + (uint32_t)(t))
#define OT_SLOTS   11           /* GU's 9 + ours */
#define WEAPON     0x13c4
#define REC_SIZE   32
#define REC_COST   0xa          /* u16: the gauge cost / 10 (0x25d448) */
#define REC_COLOUR 0x18         /* the icon's colour index (0x550d9c -> 0x560d3c, the item colours) */
#define FURLASK    0x30         /* Furlask of Healing (spt_act_base text 2 x id, S) */
#define KIND_FURLASK 4          /* 0x121865c: its (kind, action) */
#define ACT_FURLASK  0x23
#define PL_MOVE    0x3334       /* u16: the move in use (vt+0x304 / vt+0x308) */
#define PL_MOVE_ON 0x3330       /* bit 0: GU's action message carries PL_MOVE (vt+0x700 0x11e1894) */
#define EFX_SLOT   9
#define EFX_FURLASK 0x72
#define PL_EFX_POS 0x2550
typedef void (*efx_post_t)(void *pl, uint32_t slot, uint32_t efx, void *pos, uint32_t one);
#define efx_post   FN(efx_post_t, 0x28272c)
typedef void (*vt_move_t)(void *pl, uint32_t id);

static int ot_type(uint32_t id)
{
    uint32_t t = id - OT_ID_BASE;
    return t >= 1 && t <= WYSTONE_TYPES ? (int)t : 0;
}

typedef uint32_t (*vt_entry_t)(void *pl, uint32_t index);

static uint32_t entry(void *pl, uint32_t index)
{
    return (*(vt_entry_t *)(FIELD(uint8_t *, pl, 0) + 0x5fc))(pl, index);
}

/* vt+0x5fc 0x1217d34(pl, index) at its entry: 9 / 10 are ours (GU would read the Palico skills past +0x24f) */
int ot_entry_c(uint32_t *regs)
{
    if (regs[R1] < 9) return 0;
    void *pl = (void *)regs[R0];
    int t = wystone_is_prowler(pl) && wystone_sel_ot ? wystone_ot_type(pl, (int)regs[R1] - 9) : 0;
    static uint8_t s_seen[2];
    if (regs[R1] < 11 && s_seen[regs[R1] - 9] != t + 1) {
        s_seen[regs[R1] - 9] = (uint8_t)(t + 1);
        logf("wystone: Prowler bar entry %u = stone %u", regs[R1], t);
    }
    regs[R0] = t ? OT_ID(t) : 0;
    return 1;
}

/* 0x1217efc(pl, index, back) replaced: GU's step over 11 entries */
int ot_cycle_c(uint32_t *regs)
{
    void *pl = (void *)regs[R0];
    uint32_t i = regs[R1] & 0xffff;
    for (int n = 0; n < OT_SLOTS; n++) {
        i = regs[R2] ? (i ? i - 1 : OT_SLOTS - 1) : (i + 1 < OT_SLOTS ? i + 1 : 0);
        if (entry(pl, i)) {
            regs[R0] = i;
            return 1;
        }
    }
    regs[R0] = 0;
    return 1;
}

/* 0x25608c(res, id) at its entry: our ids get a copy of the Furlask's record, cost 0, the stone's item colour */
int ot_record_c(uint32_t *regs)
{
    static uint8_t s_recs[WYSTONE_TYPES + 1][REC_SIZE];
    uint8_t *res = (uint8_t *)regs[R0];
    int t = ot_type(regs[R1]);
    if (!t || regs[R1] < FIELD(uint32_t, res, 0x64)) return 0;
    uint8_t *s_rec = s_recs[t];
    for (int i = 0; i < REC_SIZE; i++) s_rec[i] = FIELD(uint8_t *, res, 0x6c)[REC_SIZE * FURLASK + i];
    FIELD(uint16_t, s_rec, REC_COST) = 0;
    s_rec[REC_COLOUR] = (uint8_t)wystone_colour(t);
    static uint8_t s_once;
    if (!s_once && (s_once = 1))
        logf("wystone: Prowler move record for id %x: name %u, icon %u, colour %u (from %u, %u records)", regs[R1],
             FIELD(uint32_t, s_rec, 4), s_rec[0x17], s_rec[0x18], FURLASK, FIELD(uint32_t, res, 0x64));
    regs[R0] = (uint32_t)(uintptr_t)s_rec;
    return 1;
}

/* 0x12188dc(pl, id) at its entry: our moves are usable once their stone is ready */
int ot_state_c(uint32_t *regs)
{
    int t = ot_type(regs[R1]);
    if (!t) return 0;
    int st = wystone_state(t);
    regs[R0] = st == 0 ? 0 : st == 1 ? 4 : 8;      /* the cross only while recharging, as the item window's */
    return 1;
}

/* the window's name 0x550ad0 at 0x550b54: r4 = the id, r0 = GU's text */
int ot_name_c(uint32_t *regs)
{
    int t = ot_type(regs[R4]);
    const char *s = t && wystone_name ? wystone_name(t) : 0;
    if (s) regs[R0] = (uint32_t)(uintptr_t)s;
    return 0;
}

/* the icon 0x63b9f4 at 0x63ba18 (r4 = the icon, its id +0x4c): ours drawn as GU's own (MID_EXIT 0x63ba7c, r1 = id) */
int ot_icon_c(uint32_t *regs)
{
    uint32_t id = FIELD(uint32_t, regs[R4], 0x4c);
    if (!ot_type(id)) return 0;
    regs[R1] = id;
    return 1;
}

/* the classifier 0x1218204(pl, u16 *kind, u16 *action, u16 *flags; stack: _, id) at its entry: ours take the
 * Furlask's action while their stone is ready, as GU's own tail 0x1218894 stores a move */
int ot_classify_c(uint32_t *regs)
{
    void *pl = (void *)regs[R0];
    uint32_t id = regs[8 + 1] & 0xff;
    int t = ot_type(id), ok = t && wystone_state(t) == 0;
    if (!t) return 0;
    *(uint16_t *)regs[R1] = ok ? KIND_FURLASK : 0xff;
    *(uint16_t *)regs[R2] = ok ? ACT_FURLASK : 0xff;
    if (ok) {
        (*(vt_move_t *)(FIELD(uint8_t *, pl, 0) + 0x308))(pl, id);
        FIELD(uint32_t, pl, PL_MOVE_ON) |= 1;
        logf("wystone: Prowler %x uses stone %u", (uint32_t)(uintptr_t)pl, t);
    }
    regs[R0] = (uint32_t)ok;
    return 1;
}

/* the Furlask's action 0x1205e40 at 0x1206380 (r4 = the Prowler): ours activate (MID_EXIT 0x1206238) */
int ot_air_c(uint32_t *regs)
{
    uint8_t *pl = (uint8_t *)regs[R4];
    int t = ot_type(FIELD(uint16_t, pl, PL_MOVE));
    if (!t) return 0;
    logf("wystone: Prowler %x stone %u in the air", (uint32_t)(uintptr_t)pl, t);
    wystone_activate(pl, t);
    efx_post(pl, EFX_SLOT, EFX_FURLASK, pl + PL_EFX_POS, 1);
    return 1;
}

typedef void (*ui_rect_t)(void *panel, uint32_t a, uint32_t b, const float *rect);
#define ui_rect FN(ui_rect_t, 0x56eec8)

/* the icon 0x63b9f4 past its draw 0x550d9c (0x63bac0, r4 the icon: +0x4c id, +0x50 / +0x54 its sprite, +0x60 the
 * rect kind): GU draws a move's icon from the item atlas (0x56e6a8 -> 0x560918), so ours take the stone's 4U icon
 * from our item atlas as the item window does (wystone.c wyb_window); and its timer as the item window's;
 * GU's moves get their texture back */
int ot_icon_own_c(uint32_t *regs)
{
    uint8_t *icon = (uint8_t *)regs[R4];
    uint32_t a = FIELD(uint32_t, icon, 0x50), obj = FIELD(uint32_t, icon, 0x54);
    uint8_t *spr = icons_sprite((uint32_t)(uintptr_t)icon, a, obj);
    int t = ot_type(FIELD(uint32_t, icon, 0x4c));
    float r[4];
    if (!spr) return 0;
    if (t && icons_item_own(spr, 1) && wystone_icon_rect(t, FIELD(uint32_t, icon, 0x60), r))
        wystone_icon_draw(icon, a, obj, spr, t, r);
    else if (!t) wystone_icon_draw(icon, a, obj, spr, 0, 0), icons_item_own(spr, 0);
    return 0;
}
