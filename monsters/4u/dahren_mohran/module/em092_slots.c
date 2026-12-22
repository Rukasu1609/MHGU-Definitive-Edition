/* em092_slots.c: the class slots of uEm092_00 (Dah'ren Mohran) = 4U uEm046's overrides, literal ports in 4U call
 * order. C = read in code, S = strong, G = guess; 4U = MH4U v1.1 (code 0x829840..0x835f00), GU = MHGU 1.4.
 * Per-frame slot 130 (4U 48: records on joints, hitzones, visibility rows) and the GU gathering points of the 4U
 * records: em092_slots_48.c.
 *
 * 4U -> GU slots (C = shown here or in the cited port):
 *   39 0x82b4f0 -> 118 (em092.c), 40 0x82b85c -> 119 (em092.c), 47 0x834ae8 -> 129, 51 0x8352b0 -> 133 (em092.c);
 *   46 0x833590 -> 127 (action remap (self, u8 *cat, u8 *num): Gogmazios em089.c, C there);
 *   48 0x833954 -> 130, 50 0x8351f8 -> 132 (game.h SLOT_PARTS_FRAME: base bx lr, per frame 0xae42c);
 *   60 0x835ab8 -> 143 (break flinch, Dalamadur dala_react.c); 82 0x8332b8 -> 175 (Dalamadur dala_react.c);
 *   57 0x8346c0 = `return 1` = GU 140's base 0x6bf54 (return 1, dala_react.c): nothing to override;
 *   35 0x835cf4 = `b 0x94e6c0` (the uEnemy base): nothing to override.
 *   Not registered (no GU slot found, OPEN in the report): 36 0x835b74 (event ids 24 / 25: scripted placements;
 *   pairs.tsv's "uEnemy_vt36 = GU vt243" is wrong: GU 243's base 0xa7e80 is `bx lr`, 4U's 0x94dd8c is real code),
 *   55 0x8338d4 (end / leave), 56 0x8351b8 (prologue-only 1), 58 0x833764 (return 1), 64 0x8335f4 (on break: GU has
 *   no on-break slot (dala_parts.c), its bits are polled in slot 130), 67 0x835af0 (13.5 / 13.6 + sleep flags),
 *   86 0x835b48 (0x94d788(this, 6, 14)).
 *
 * 4U base work fields used here, 4U W = [this+0xe28] -> GU record REC(self) (evidence):
 *   W+0x14b stage / +0x14c area -> dah_on_desert() / this+0x1054 (em092.h, S); W+0x198 pos -> rec+0x40 (C);
 *   W+0x1ac yaw -> rec+0x54 (C); W+0x1c8 / +0x1c9 -> rec+0x1ba / +0x1bb (game.h, C); W+0x1ca / +0x1cb action ->
 *   this+0x73e0 / +0x73e1 (C); W+0x144 step -> rec+0x1a1 (C); W+536 target position -> rec+0x1d0 (Monoblos
 *   em007_01_mv_b.c, C); W+0x278 / +0x27a / +0x27c target slot 0 -> rec+0x230 / +0x232 / +0x234 (game.h, S);
 *   W+0x3e8 / +0x3ec HP -> rec+0x370 / +0x374 (game.h, C); W+0x3f8 HP floor -> rec+0x380 (em092.h, C);
 *   W+0x41a -> rec+0x3a2 (game.h, C); W+0x42c part flags -> rec+0x3b4 (Dalamadur / Gogmazios, C); part k rank /
 *   sever 4U W+0x42e / +0x42f + 6k -> rec+0x3bc / +0x3bd + 12k (4U 0x94741c / 0x93ef94 vs GU 0x9d428 / 0x9d440,
 *   same bodies, C); W+0x797e (spawn byte 3) -> rec+0x5cb6 (Gogmazios em089_act.c, C); W+0x7a14 (the visibility
 *   state word, cond 7 of the emd rows) -> our F_SLOTS + SL_STATE (G1 below).
 *   W+0x7a44 (slot 40, = 2) -> rec+0x5d34 (REC_7A44, C). W+0xb15 (the think's state byte 0, read by slot 40's arrow
 *   choice) -> this+0x7305 (em092.h EN_TL_STATE, C since test 5; before, a private copy that stayed 0).
 *   Unmapped (logged once, value kept nowhere): W+0x62a (slot 40, = 1 every frame: 4U's uEnemy vt9 0x94cd6c (GU
 *   0xad7b4, pairs.tsv W) -> 0x94d26c skips its stage-collision step 0x90e440 / 0xbdc430 / 0x90e3f0 while it is
 *   set (C); GU's vt9 has no byte at the same place: the nearest, this+0x7426, skips 0xb16e0, whose job is not
 *   traced (G), so nothing is written), W+0x28d (slot 47, = 1), W+0x44d / +0x447 / +0x349 (prologue spawn only).
 *
 * Effects posted: em046_015 while surfaced (sand_fx, 4U's effect controller kind 5), em046_007 on a brace sever
 * (sever_fx, 4U 0x949a74), and the climb arrows. 4U slot 39 posts uEffect002 28 three times (0x82b6fc: 0xc0a9d4(mgr, 28, area,
 * this, scale 1.75, 0, joint 0, offset 0x10e6378 = 0, mask 4) -> W+0x54..0x5c): id 28 = effect\efl\cm\cm000\cm000_002
 * element 2 (the climb arrows; dala_efx.c's table 0xfd0b94, C); slot 40's helper 0x835594 hides all three every
 * frame and shows some at a joint + offset by the state (below). Here (2026-12-10): one PEL u record per k_arrow row
 * (DAH_EFX_ARROW + row: cm000_002, element 2, scale 1.75, following that joint at that offset; build_em092_arc.py
 * reads k_arrow), posted on the monster (efx_self) when 4U would show handle idx at that row and killed when 4U would
 * hide it (4U toggles the draw bit of a live effect; GU has no mapped call for that, so the effect is posted / killed
 * instead: the same frames shown, G1 whether the restart is visible). DW_EFF54 + 4 idx holds the live effect,
 * SL_ARW_ROW + idx its row + 1. GU has no climb-arrow effect of its own (no GU monster has a climbable back). */
#include "game.h"
#include "util.h"
#include "efx.h"
#include "em092.h"
#include "em092_shell.h"   /* DAH_EFX_ARROW */

/* ---- our per-frame / spawn state, F_SLOTS (0x80 bytes) ---- */
#define SL_STATE   0x00   /* u32 4U W+0x7a14: the cond-7 state word of the emd visibility rows (G1: a GU record field
                             for it is not known; Dalamadur keeps the same word in F_STATE7) */
#define SL_B15     0x04   /* u8 unused since 0.2.11: 4U W+0xb15 = GU this+0x7305 (em092.h EN_TL_STATE) */
#define SL_ARROW   0x05   /* u8 arrow case + 1 last logged (0x835594) */
#define SL_REPEL   0x06   /* u8 1 = dah_set_repel wrote quest+0x52 = 1 (so a clear only undoes our own value) */
#define SL_ONCE    0x07   /* u8 bits: unmapped-field logs done; 0x0a..0x0c: em092_slots_48.c */
#define SL_SANDFX_ON 0x08 /* u8 4U uMhEffCtrl000 +0x31: the em046_015 effect is wanted / posted (sand_fx) */
#define SL_ARW_ROW 0x10   /* u8[3] k_arrow row + 1 of the live arrow effect idx (0 = none) */
#define SL_SANDFX  0x14   /* void * 4U uMhEffCtrl000 +0x3c: the live em046_015 effect (sand_fx) */
#define SL_INHALE  0x20   /* void * the live em046_001 effect of 7.21 (inhale_fx); 0x18..0x1c: em092_slots_48.c */
#define SLOTS(T, self, off) FIELD(T, self, F_SLOTS + (off))

/* ---- GU functions (4U pair in brackets) ---- */
#define partRank     FN(uint32_t (*)(void *, uint32_t), 0x9d428)   /* [0x94741c] W+0x42e + 6k (C) */
#define partSever    FN(uint32_t (*)(void *, uint32_t), 0x9d440)   /* [0x93ef94] W+0x42f + 6k (C) */
typedef void (*statusTimer_t)(void *self, uint32_t n);
#define statusTimer  FN(statusTimer_t, 0x9d104)   /* [0x93cfd4] (Tigerstripe em067_01_moves.c, S: same shape) */
#define setAction1   FN(setActionNext_t, 0x76ab0) /* [0x91f744] setAction(cat, num, 1) unless cat 11 (C: both
                                                     bodies skip category 11, then setAction mode 1) */
#define thinkClear   FN(void (*)(void *, uint32_t), 0x82524)   /* [0x932ee4](this, 0): 4U W+0x1dc = 0, GU
                                                     this+0x72f0 = 0 (think request; C: same shape) */
#define rageHold     FN(void (*)(void *), 0xbd114)  /* [0x91b268] (Dalamadur dala_stage.c, C) */
#define hitDir       FN(uint32_t (*)(void *), 0x9e994)   /* [0x938620] (dala_react.c, S) */
typedef int32_t (*questRank_t)(void *quest);
#define questRank    FN(questRank_t, 0x3a8d68)    /* [0x69ae70(sQuest)]: rank tier, >= 5 = G (module/frenzy.c, C) */
#define QUEST        (*(uint8_t **)MAIN(0x188ad90))   /* GU's running quest object (= 4U sQuest [0xfbeffc] role) */
#define playerArea   FN(uint32_t (*)(void), 0x4971c)  /* 4U [stage 0xfb6b7c]+0xc90 (module/shell.c, C) */
typedef void *(*tgtHunter_t)(void *self, uint32_t sub, uint32_t param);
#define tgtHunter    FN(tgtHunter_t, 0xc2eb4)     /* [0x92c960] (Stygian em057_01_shell046.c, C) */
typedef void *(*matGet_t)(void *self, uint32_t i);
#define matGet       FN(matGet_t, 0x890adc)       /* [0x1a4814] material i < this+0xfc (4U this+0xf8) (C) */
typedef int (*animFind_t)(void *set, const char *name);
#define animFind     FN(animFind_t, 0xb0bb0c)     /* [0xcfba14] (tools/mrl_anim.py, C) */
typedef void (*animPlay_t)(void *mat, uint32_t slot, uint32_t index);
#define animPlay     FN(animPlay_t, 0xb0cab0)     /* [0x636b64]: 4U mat+72+8s index, +76 frame 0; GU +0x50 / +0x54 */
#define MAT_SET      0x74                         /* GU material: animation set (4U +0x6c) (mrl_anim.py, C) */
#define MAT_FRAME0   0x54                         /* GU slot-0 frame (4U +76) (0xb0cab0, C) */
#define REC_PARTFLAGS 0x3b4                       /* u16 [4U W+0x42c] */
#define REC_TGTPOS   0x1d0                        /* float[3] [4U W+536] */
#define REC_41A      0x3a2                        /* u8 [4U W+0x41a] */
#define REC_SPAWN_B3 0x5cb6                       /* u8 [4U W+0x797e] */
#define REC_GROUND_Y 0x5b4                        /* float ground probe y [4U W+0x624] (em092_act7b.c, C) */
#define REC_7A44     0x5d34                       /* u8 [4U W+0x7a44] (C: 4U 0x920104 / GU 0x97ddc (pairs.tsv W) both
                                                     take damage off the s16 4U W+0x7a40 / GU rec+0x5d30 only while
                                                     this byte is 0, same shape; 4U 0x917168 / GU 0xc0488 count it down
                                                     by 1 every frame) */
#define partHeal     FN(void (*)(void *, uint32_t, uint32_t), 0x99db8)   /* [0x93e74c](this, part): part HP from
                                                     dttune x quest factor; GU mode 0 = 4U's call (S: GU's reset-all
                                                     0x9d270 calls it with 0 after rank 0) */
#define partBreakFx  FN(void (*)(void *, uint32_t), 0x9d4f4)   /* [0x949a74] (C: Capcom's paired callers 4U 0x72c47c /
                                                     GU 0xdd27b4, 0x7386c8 / 0xde5508, 0x8ec9cc / 0xe02cd4): count-255
                                                     break records of the part -> break sound + reward flag */
typedef void (*camEvent7_t)(void *self, uint32_t kind, uint32_t r2, uint32_t r3, uint32_t d, float s0);
#define camEvent7    FN(camEvent7_t, 0xaa810)     /* [0x93d8f4]: 4U (a, b, c) = GU (a, 0, b, c) (em092_move.c, S) */
typedef void (*jointMtx_t)(void *unit, uint32_t joint, float *out);
#define jointMtx     FN(jointMtx_t, 0xc1660)      /* [0x930894] (dala_gather.c, C) */
#define QUEST_REPEL  0x52                         /* u8 GU quest state: 1 / 2 = draw the condition-4 (repel) group
                                                     (0x3a5b80(quest, 1) -> 0x381d30, C); set to 1 by GU's elder
                                                     repel check 0x3aed0c (Lao-Shan 0xd81b18, C) */

/* em092_slots_48.c */
void dah_records_spawn(void *self);
void dah_records_release(void *self);
void dah_vis_apply(void *self);
uint32_t *dah_state_word(void *self);
int em092_slot130(void *self);

static void break_install(void *self);

static void once(void *self, uint32_t bit, const char *what)
{
    uint8_t *o = &SLOTS(uint8_t, self, SL_ONCE);
    if (*o & bit) return;
    *o |= (uint8_t)bit;
    logf("dahport: %x unmapped 4U field %s (not written in GU)", (uint32_t)self, what);
}

uint32_t *dah_state_word(void *self) { return &SLOTS(uint32_t, self, SL_STATE); }

/* ---- repel: 4U slot 40 writes sQuest+0xad2a = 1 / 0 (C, 0x82b8d4 / 0x82b8ec): the state in which 4U draws the
 * repel reward list (tools/quest4u.py rem_4u, C: 4U 0xaaeffc). GU draws slot 0's condition-4 group while the quest's
 * +0x52 is 1 or 2 (0x3a5b80 -> 0x381d30, C); GU's own elders set it to 1 through 0x3aed0c(quest, monster, &latch)
 * (Lao-Shan 0xd81b18 every frame, C): +0x52 = 1 once HP <= the quest's repel percent [info+0x1a], only on quests with
 * quest+0xb9 bit 4 (and on stage 26 only while +0x1776 == 0); GU never clears it. Here the store itself, as 4U: no
 * GU gate (our quests take Kushala templates, whose repel flag / percent are not 4U's; 4U's own gate is the class's
 * 30 %). Clear (4U, HP above 30 % again): only our own 1 is undone (a deviation for safety: +0x52 holds other quest
 * states too, e.g. 2 from 0x3aeda4; GU's elders never clear). Every machine runs it on the synced HP (4U the same). */
void dah_set_repel(void *self, uint32_t on)
{
    static uint32_t s_n;
    uint8_t *q = QUEST;
    if (!q) return;
    uint8_t was = q[QUEST_REPEL];
    if (on) {
        q[QUEST_REPEL] = 1;
        SLOTS(uint8_t, self, SL_REPEL) = 1;
    } else if (SLOTS(uint8_t, self, SL_REPEL)) {
        if (q[QUEST_REPEL] == 1) q[QUEST_REPEL] = 0;
        SLOTS(uint8_t, self, SL_REPEL) = 0;
    }
    if (++s_n <= 20)
        logf("dahport: %x repel %u: quest+0x52 %u -> %u (HP %d / %d)", (uint32_t)self, on, was, q[QUEST_REPEL],
             FIELD(int32_t, REC(self), REC_HP), FIELD(int32_t, REC(self), REC_HP + 4));
}

/* ---- slot 39 0x82b4f0 = GU 118: spawn setup ----
 * GU calls slot 118 from the spawn setup 0xb8c54 after every mesh group was set visible (game.h). Port-only around
 * the 4U body: applyPartsState(0) first (the arc's XFS states all hold 4U's state-word-0 visibility,
 * build_em092_arc.py; GU monsters apply their own state, game.h), then 4U's own rows on the state word 0x82ada4
 * built (dah_vis_apply, as slot 130 every frame), the walk sets (em092_walk.c) and the Eiyu flag clear (dah_bgm.c).
 * Not in 4U slot 39 (C): setBattleState (0x91b158 is called by slot 36's event 24 only) and the uShell020 post
 * (0x835cf8 at 0x82b5c0 sits inside the prologue branch, `tst sQuest+0xad64, #0x800; beq 0x82b640`). */
void em092_spawn_setup(void *self, uint32_t flag)
{
    uint8_t *rec = REC(self);
    em092_slots_spawn_reset();   /* port-only: the camp exit flag (4U: sStage+0x1c, cleared with the stage, 0x6c0108) */
    dah_area_spawn(self);        /* port-only: the area move's state (4U keeps it in W, zeroed by the ctor) */
    applyPartsState(self, 0);
    /* 0x82b51c: for (u8 i = 0; ...) W+0x20[i] = 0, exits after i = 0 (`ands r0, r3, #255; beq` loops only on a
     * wrap; C) */
    DAH_W(void *, self, DW_SHELL20) = 0;
    /* 0x82b544: stage 6 area 1: HP floor W+0x3f8 = 0.2 (literal 0x82b834) */
    if (dah_on_desert() && FIELD(uint8_t, self, EN_AREA_B) == 1) FIELD(float, rec, REC_HP_FLOOR) = 0.2f;
    if (dah_prologue()) {
        /* 0x82b574..0x82b63c, the prologue only (never here): W+0x44d = 1, W+0x447 = 1, W+0x42c |= 0x80 | 0x40,
         * W+0x349 = 255, uShell020 0x835cf8(this); W+0x7a14 = 256; W+0 = 0x926044(this, 2, 0, 0), its record
         * +0x54 = 25, W+0xc = 10 */
        FIELD(uint16_t, rec, REC_PARTFLAGS) |= 0xc0;
        dah_stub(self, "prologue spawn 0x82b574 (W+0x44d/0x447/0x349, uShell020 0x835cf8, record 2)", 0, 0);
        SLOTS(uint32_t, self, SL_STATE) = 256;
    } else {
        dah_records_spawn(self);   /* 0x82ada4 (em092_slots_48.c) */
    }
    /* 0x82b648: stage 6 area 1: vertSet(-2200), setTargetMode(4), setAction(6, 16) [0x91f744], think clear */
    if (dah_on_desert() && FIELD(uint8_t, self, EN_AREA_B) == 1) {
        vertSet(self, -2200.0f);
        setTargetMode(self, 4);
        setAction1(self, 6, 16);
        thinkClear(self, 0);
    }
    /* 0x82b694: W+0x1e = 0; 0x93cfd4(this, prologue ? 2400 : s16 0xfe95c4[0] = 200) (table {200, 350, 500}, C) */
    DAH_W(uint8_t, self, DW_RANK1E) = 0;
    statusTimer(self, dah_prologue() ? 2400u : 200u);
    /* 0x82b6fc: three uEffect002 28 posts -> W+0x54 + 4i: here posted when shown (arrows below, see the header) */
    for (uint32_t i = 0; i < 3; i++) {
        DAH_W(void *, self, DW_EFF54 + 4 * i) = 0;
        SLOTS(uint8_t, self, SL_ARW_ROW + i) = 0;
    }
    /* 0x82b744: the sand material: the last type-1 material (4U (w[0x18] << 2) >> 24 = GU (w >> 22) & 0xff, C) with
     * its "sand_on" / "sand_off" animations (4U strings 0xeb7dee / 0xeb7de5 via 0xfe960c, C) */
    DAH_W(void *, self, DW_MATCTL) = 0;
    DAH_W(uint32_t, self, DW_MATCTL + 4) = 0;
    DAH_W(uint32_t, self, DW_MATCTL + 8) = 0;
    DAH_W(uint8_t, self, DW_MATCTL + 0xc) = 0;
    uint32_t n = FIELD(uint32_t, self, 0xfc);
    for (uint32_t i = 0; i < n; i++) {
        void *m = matGet(self, i);
        if (!m || ((FIELD(uint32_t, m, 0x18) >> 22) & 0xff) != 1) continue;
        DAH_W(void *, self, DW_MATCTL) = m;
        void *set = FIELD(void *, m, MAT_SET);
        if (!set) continue;
        DAH_W(uint32_t, self, DW_MATCTL + 4) = (uint32_t)animFind(set, "sand_on");
        DAH_W(uint32_t, self, DW_MATCTL + 8) = (uint32_t)animFind(set, "sand_off");
    }
    DAH_W(uint8_t, self, DW_MATCTL + 0xc) = 0;
    void *mat = DAH_W(void *, self, DW_MATCTL);
    if (mat) {
        animPlay(mat, 0, DAH_W(uint32_t, self, DW_MATCTL + 4));
        FIELD(float, mat, MAT_FRAME0) = 0.0f;
    }
    /* 0x82b814: 0xc08290(effect manager, 5, this) creates the effect controller kind 5 (uMhEffCtrl000, C): its
     * per-frame work is sand_fx below (state cleared here, the controller's ctor values) */
    SLOTS(void *, self, SL_SANDFX) = 0;
    SLOTS(uint8_t, self, SL_SANDFX_ON) = 0;
    SLOTS(void *, self, SL_INHALE) = 0;
    /* port-only */
    dah_vis_apply(self);
    dah_walk_spawn(self);
    dah_bgm_eiyu(0);
    logf("dahport: em092 spawn setup %x flag %u desert %d area %u state word %x records %d %d %d %d %d %d sand mat %x "
         "anims %d / %d (%u materials)", (uint32_t)self, flag, dah_on_desert(), FIELD(uint8_t, self, EN_AREA_B),
         SLOTS(uint32_t, self, SL_STATE), DAH_W(int16_t, self, 0), DAH_W(int16_t, self, 2), DAH_W(int16_t, self, 4),
         DAH_W(int16_t, self, 6), DAH_W(int16_t, self, 8), DAH_W(int16_t, self, 10), (uint32_t)mat,
         (int)DAH_W(uint32_t, self, DW_MATCTL + 4), (int)DAH_W(uint32_t, self, DW_MATCTL + 8), n);
}

/* ---- 0x835594 (slot 40): the climb arrows (W+0x54 effects) ----
 * Every frame all three are reset (0x1b6838(eff, 0, zero offset, joint 255), draw bit 2048 off, 0x251ebc(eff, 0)),
 * then one case shows some at joints by the state: 0x833448(this, i, joint, x, y, z) = 0x1b6838(eff i, joint, offset)
 * + draw bit on + 0x251ebc(eff, 1); a null handle is skipped (C). Cases (C; floats from 0x8358b0.. / 0x835a80..):
 *   0 / 1: (0, joint 141, +-800, -150, -350)          2 / 3: (0, joint 3, +-1200, -250, 200)
 *   4 / 5: (0, 140, +-540, 440, 40), (1, 141, +-460, 430, 110), (2, 142, +-390, 400, 200)
 *   6: (0, 4, 0, 550, 2500)   7: (0, 100, 347, 606, -164), (1, 3, -1200, -250, 200)
 *   8: part 5 severed: (0, 16, 0, 250, 0); part 4 severed: (1, 19, -200, 200, 150)
 * Here: the choice is 4U's; showing handle idx at row r = the live effect of record DAH_EFX_ARROW + r (posted when
 * the row changes, killed when 4U hides it; see the header). build_em092_arc.py reads this table for the records:
 * keep its one-row-per-brace layout. */
typedef struct { uint8_t idx, joint; int16_t x, y, z; } arrow_t;
static const arrow_t k_arrow[] = {
    {0, 141, 800, -150, -350}, {0, 141, -800, -150, -350}, {0, 3, 1200, -250, 200}, {0, 3, -1200, -250, 200},
    {0, 140, 540, 440, 40}, {1, 141, 460, 430, 110}, {2, 142, 390, 400, 200},
    {0, 140, -540, 440, 40}, {1, 141, -460, 430, 110}, {2, 142, -390, 400, 200},
    {0, 4, 0, 550, 2500}, {0, 100, 347, 606, -164}, {1, 3, -1200, -250, 200}, {0, 16, 0, 250, 0}, {1, 19, -200, 200, 150},
};
static const uint8_t k_arrow_case[10][2] = {{0, 1}, {1, 1}, {2, 1}, {3, 1}, {4, 3}, {7, 3}, {10, 1}, {11, 2}, {13, 2},
                                            {0, 0}};

/* make handle idx show row `row` (0xff = hidden): the live effect is kept while its row stays */
static void arrow_set(void *self, uint32_t idx, uint32_t row)
{
    void **h = &DAH_W(void *, self, DW_EFF54 + 4 * idx);
    uint8_t *cur = &SLOTS(uint8_t, self, SL_ARW_ROW + idx);
    if (*h && !efx_alive(*h)) { *h = 0; *cur = 0; }   /* ended without us (area change / teardown) */
    uint32_t want = row == 0xff ? 0 : row + 1;
    if (*cur == want) return;                          /* a failed post is not retried until the row changes */
    if (*h) efx_kill(*h);                              /* 4U: draw bit off (0x8355c0) */
    *h = 0;
    *cur = (uint8_t)want;
    if (want) {
        *h = efx_self(self, DAH_EFX_ARROW + row);      /* 4U 0x833448: placed at joint + offset, draw bit on */
        static uint32_t s_n;
        if (++s_n <= 40)
            logf("dahport: %x arrow %u -> row %u (joint %u) effect %x", (uint32_t)self, idx, row, k_arrow[row].joint,
                 (uint32_t)*h);
    }
}

/* the deleting destructor (em092.c): the arrow effects, em046_015 and em046_001 go with their monster */
void dah_arrows_release(void *self)
{
    for (uint32_t i = 0; i < 3; i++) {
        void *e = DAH_W(void *, self, DW_EFF54 + 4 * i);
        if (e && efx_alive(e)) efx_kill(e);
        DAH_W(void *, self, DW_EFF54 + 4 * i) = 0;
        SLOTS(uint8_t, self, SL_ARW_ROW + i) = 0;
    }
    void *s = SLOTS(void *, self, SL_SANDFX);
    if (s && efx_alive(s)) efx_kill(s);
    SLOTS(void *, self, SL_SANDFX) = 0;
    SLOTS(uint8_t, self, SL_SANDFX_ON) = 0;
    efx_kill(SLOTS(void *, self, SL_INHALE));
    SLOTS(void *, self, SL_INHALE) = 0;
}

/* ---- the effect controller of slot 39 (4U 0xc08290(mgr 0x10572a4, 5, this) -> 0xc09688 kind 0 -> uMhEffCtrl000, 72
 * bytes, ctor 0x324128, vtable 0xe5fad0; per frame its slot 19 0x323df0 switches on +0x35 = 5 -> 0x32402c, C):
 *   want = 0x83376c(em) && !0x19fbf0([0xfb5edc]); the live effect +0x3c gone (0x37ecd4) -> state +0x31 = 0; want !=
 *   state: the old effect is finished (0xc470dc = GU efx_finish) and, if wanted, posted again: request group 55
 *   element 12 = em046_015 (tables 0xef895c[55] -> 0xef6e80[12], C), flags +0xc 0x2121, mask +0x10 -1, on the monster
 *   +0x5c, joint 0 +0x60 (0xc08698), state = want.
 *   0x83376c (C): the current motion is one of k_surf AND joint 0's world y >= W+0x624 (ground probe = GU rec+0x5b4)
 *   - 1000. 0x19fbf0 is a test on the global [0xfb5edc] (G: an event camera / cut scene; treated as false here).
 * GU: PEL u record DAH_EFX_SANDFX (build_em092_arc.py CODE_FX: em046_015, mask -1) through efx_world / efx_finish
 * (efx.h). 4U's em046.arc holds em046_015 but no MEF record posts it: this controller is its only poster.
 * Its height (test 4, 2026-12-10: "the sand effect floats in the air"; C): the request flags +0xc 0x2121 go through
 * 0xc0b714 (0xc08804, mode 3): bit 0x20 sets effect +0x274 bit 0, and 4U's effect position update (0xc49a84..0xc49b48)
 * then replaces the joint's y by the owner's ground height: owner kind +0x21a 3 (enemy) -> [owner+0xe28]+0x624 = W+0x624
 * (0xc49ae8 .. 0xc49af4), x / z stay joint 0's. GU's twin of that flag was not found (searched GU for 4U's flag
 * pattern 0x2000 -> 0x10000, 2026-12-10), so the record is a world record and the module moves it every frame (the
 * 7.21 jet's way, em092_shell016.c): joint 0's x / z, y = GU rec+0x5b4 (= 4U W+0x624). G: its turn = his yaw (4U's
 * effect turns with joint 0, whose matrix GU's jointPos does not give). */
static const uint16_t k_surf[] = {1, 2, 3, 6, 7, 9, 10, 11, 13, 18, 19, 20, 513, 514, 518, 520, 521, 523, 527, 537, 543,
                                  544, 545, 549, 550, 769, 771, 772, 773, 775, 776};

static int surf_83376c(void *self)
{
    uint32_t m = curMotion(self), hit = 0;
    for (uint32_t i = 0; i < sizeof k_surf / sizeof *k_surf && !hit; i++) hit = m == k_surf[i];
    if (!hit) return 0;
    float p[4] = {0, 0, 0, 0};
    jointPos(self, 0, p);
    return p[1] >= FIELD(float, REC(self), REC_GROUND_Y) - 1000.0f;
}

/* live effect transform (GU beam update 0x10ab3d8 = 4U 0x1b5ba0; em092_shell016.c's s016_jet, C there) */
#define sfxSetPos  FN(void (*)(void *, const float *, int32_t), 0x32a45c)
#define sfxSetRot  FN(void (*)(void *, const float *), 0x8a7dc4)
#define SFX_XF     0x150

/* 4U effect +0x274 bit 0: joint 0's x / z, the owner's ground y (W+0x624 = GU rec+0x5b4) */
static void sand_fx_place(void *self, float *pos, float *rot)
{
    float p[4] = {0, 0, 0, 0};
    jointPos(self, 0, p);
    pos[0] = p[0];
    pos[1] = FIELD(float, REC(self), REC_GROUND_Y);
    pos[2] = p[2];
    pos[3] = 0.0f;
    rot[0] = 0.0f;
    rot[1] = (float)(YAW(self) & 0xffff) * (6.28318531f / 65536.0f);
    rot[2] = rot[3] = 0.0f;
}

static void sand_fx(void *self)
{
    void **h = &SLOTS(void *, self, SL_SANDFX);
    uint8_t *st = &SLOTS(uint8_t, self, SL_SANDFX_ON);
    uint32_t want = (uint32_t)surf_83376c(self);
    float pos[4], rot[4];
    if (*h && !efx_alive(*h)) { *h = 0; *st = 0; }      /* 0x37ecd4: the effect ended -> state 0 */
    if (want == *st) {
        if (*h) {                                        /* 0xc49a84: every frame at the ground under joint 0 */
            sand_fx_place(self, pos, rot);
            sfxSetPos(*h, pos, 0);
            void *xf = FIELD(void *, *h, SFX_XF);
            if (xf) sfxSetRot(xf, rot);
        }
        return;
    }
    if (*h) efx_finish(*h);                              /* 0xc470dc */
    *h = 0;
    *st = (uint8_t)want;
    sand_fx_place(self, pos, rot);
    if (want) *h = efx_world(self, DAH_EFX_SANDFX, pos, rot);
    static uint32_t s_n;
    if (++s_n <= 30) {
        float p[4] = {0, 0, 0, 0};
        jointPos(self, 0, p);
        logf("dahport: %x em046_015 %s (motion %u, action %u/%u) effect %x at ground y %d (joint 0 y %d, his y %d)",
             (uint32_t)self, want ? "on" : "off", curMotion(self), FIELD(uint8_t, self, EN_ACT_CAT),
             FIELD(uint8_t, self, EN_ACT_NUM), (uint32_t)*h, (int32_t)pos[1], (int32_t)p[1], (int32_t)POS(self)[1]);
    }
}

/* 7.21's sand flowing into the mouth, em046_001 (uEffect002 27). Two of its three emitters repeat until they are
 * stopped, and 4U stops it from the effect's own update (0x1b4f50, C): it finishes (0x1b65e4 -> 0xc470dc) once
 * 0x831e00(owner) fails = not in 7.21, or the motion at frame 1500 or later (0x91ab1c kind 2 = frame < s0, 0xb06dc8).
 * Without this it stayed at his head after the beam (#98). */
void dah_inhale_post(void *self)
{
    SLOTS(void *, self, SL_INHALE) = efx_self(self, DAH_EFX_SPRAY_A);
}

static void inhale_fx(void *self)
{
    void **h = &SLOTS(void *, self, SL_INHALE);
    if (*h && !efx_alive(*h)) *h = 0;
    if (!*h) return;
    uint32_t cat = FIELD(uint8_t, self, EN_ACT_CAT), num = FIELD(uint8_t, self, EN_ACT_NUM);
    if (cat == 7 && num == 21 && motionCheck(self, 2, 0, 1500.0f, 0.0f)) return;
    efx_finish(*h);
    *h = 0;
    static uint32_t s_n;
    if (++s_n <= 10) logf("dahport: %x 7.21 inhale em046_001 finished (action %u/%u)", (uint32_t)self, cat, num);
}

static void arrows(void *self)
{
    uint32_t c = 10, cat = FIELD(uint8_t, self, EN_ACT_CAT), num = FIELD(uint8_t, self, EN_ACT_NUM);
    uint32_t b15 = FIELD(uint8_t, self, EN_TL_STATE);   /* 4U W+0xb15 (em092.h, C since test 5) */
    uint32_t want[3] = {0xff, 0xff, 0xff};   /* reset loop 0x8355c0: all hidden unless a case shows them */
    if (dah_prologue()) {
        /* 0x835658: story +0xad20 == 10, W+0xb15 in 22..29, action 6.15 / 6.23 / 6.40 / 6.41 -> 7 */
        if (dah_story() == 10 && b15 - 22u < 8u && cat == 6 && (num == 15 || num == 23 || num == 40 || num == 41))
            c = 7;
    } else if (cat == 6) {
        if (num == 14) {
            if ((b15 == 48 || b15 == 94) && motionCheck(self, 2, 0, 450.0f, 0.0f)) c = 6;
        } else if (num == 29) {
            /* STEP takes the monster (test 3 crash 2026-12-10: STEP(rec) read REC(rec) = a word inside the record as a
             * pointer -> invalid access on the first frame of 6.29) */
            if (STEP(self) == 2) c = curMotion(self) != 12 ? 5 : 4;
        } else if (num == 40 || num == 41) {
            if (b15 == 16 || b15 == 106) { if (partSever(self, 5)) c = 2; }
            else if (b15 == 59) { if (partSever(self, 4)) c = 3; }
            else if (b15 == 63) c = 1;
        }
    } else if (cat == 10) {
        if (curMotion(self) == 828) c = 8;
    }
    if (c < 8) {
        for (uint32_t i = 0; i < k_arrow_case[c][1]; i++) {
            uint32_t r = k_arrow_case[c][0] + i;
            want[k_arrow[r].idx] = r;
        }
    } else if (c == 8) {   /* 0x835a0c */
        if (partSever(self, 5)) want[k_arrow[13].idx] = 13;
        if (partSever(self, 4)) want[k_arrow[14].idx] = 14;
    }
    for (uint32_t i = 0; i < 3; i++) arrow_set(self, i, want[i]);
    uint8_t *last = &SLOTS(uint8_t, self, SL_ARROW);
    if (*last != c + 1) {
        static uint32_t s_n;
        if (++s_n <= 30) logf("dahport: %x arrows case %u (action %u/%u)", (uint32_t)self, c, cat, num);
        *last = (uint8_t)(c + 1);
    }
}

/* ---- slot 40 0x82b85c = GU 119: per-frame state (C) ---- */
void em092_state_frame(void *self)
{
    uint8_t *rec = REC(self);
    once(self, 1, "W+0x62a = 1 (slot 40, every frame)");
    DAH_W(uint16_t, self, DW_FLAGS) &= (uint16_t)~0x10;
    /* 0x82b898: HP ratio <= 0.3 (literal 0x82badc; 4U compares the float bits as s32: the same for ratio >= 0 and
     * every negative ratio, C) -> W+0x15 = 1 and sQuest+0xad2a = 1 on the change, above it both 0 */
    float hp = (float)FIELD(int32_t, rec, REC_HP), max = (float)FIELD(int32_t, rec, REC_HP + 4);
    float ratio = hp / max;
    if (ratio <= 0.3f) {
        if (DAH_W(uint8_t, self, DW_REPEL) != 1) { DAH_W(uint8_t, self, DW_REPEL) = 1; dah_set_repel(self, 1); }
    } else if (DAH_W(uint8_t, self, DW_REPEL) != 0) {
        DAH_W(uint8_t, self, DW_REPEL) = 0;
        dah_set_repel(self, 0);
    }
    if (!dah_prologue()) {
        /* 0x82b908: W+0x7a44 = 2 unless (area 1 and 6.35 with W+0x41a == 0) or (area 2, 7.21 and the motion check
         * 0x91ab1c(this, 2, 1500, 0)) */
        uint32_t area = FIELD(uint8_t, self, EN_AREA_B), cat = FIELD(uint8_t, self, EN_ACT_CAT),
                 num = FIELD(uint8_t, self, EN_ACT_NUM), set = 1;
        if (area == 1) set = !(cat == 6 && num == 35 && rec[REC_41A] == 0);
        else if (area == 2 && cat == 7 && num == 21) set = !motionCheck(self, 2, 0, 1500.0f, 0.0f);
        if (set) rec[REC_7A44] = 2;   /* GU counts it down every frame (0xc0488), as 4U 0x917168 */
    }
    /* 0x82b988: uShell020 [W+0x20] (one iteration, as slot 39): dropped once its unit state (4U unit +4 & 7) is
     * neither 1 nor 2. Here dah_shell_frame (em092_shell.c, every frame from slot 119) and the shell's own delete clear
     * W+0x20 through the shell registry, without reading a possibly freed object. */
    /* 0x82b9c4: prologue: story <= 10 -> state word |= 256 else &= ~256 */
    if (dah_prologue()) {
        if (dah_story() <= 10) SLOTS(uint32_t, self, SL_STATE) |= 256;
        else SLOTS(uint32_t, self, SL_STATE) &= ~256u;
    }
    arrows(self);   /* 0x835594 */
    if (FIELD(uint8_t, self, EN_AREA_B) == 1) rageHold(self);   /* 0x91b268 */
    /* 0x82ba1c: DW_FLAGS bit 2 (the sand material, slot 50): set on stage 6 area 1 unless the motion (vt+0x84 = 4U
     * slot 33 0xb051a4 = this+576+4 = GU curMotion, C) is 4 or 8 (surface / dive) inside the window 0x91ab1c(this, 3,
     * 600, 1080); cleared everywhere else */
    uint16_t *fl = &DAH_W(uint16_t, self, DW_FLAGS);
    int sand = 0;
    if (dah_on_desert() && FIELD(uint8_t, self, EN_AREA_B) == 1) {
        uint32_t m = curMotion(self);
        sand = (m == 4 || m == 8) ? !motionCheck(self, 3, 0, 600.0f, 1080.0f) : 1;
    }
    if (sand) *fl |= 2; else *fl &= (uint16_t)~2;
    /* 0x82ba98: bit 8 dropped outside 6.10 */
    if ((*fl & 8) && !(FIELD(uint8_t, self, EN_ACT_CAT) == 6 && FIELD(uint8_t, self, EN_ACT_NUM) == 10))
        *fl &= (uint16_t)~8;
    sand_fx(self);   /* port-only call site: 4U's effect controller runs every frame on its own (slot 39 above) */
    inhale_fx(self); /* port-only call site: 4U's effect tests it in its own update */
    break_install(self);   /* port-only: em046's break records into the dtbparts object (once per resource) */
}

/* ---- 0x834938 (slot 47 on 3.x / 6.7 / 7.6): broken parts 1 / 2 heal: rank byte 0 (4U W+0x434 / W+0x43a = part 1 / 2
 * of W+0x42e + 6k -> GU rec+0x3bc + 12k, C), 0x93e74c(this, part) = the part's flinch HP W+0x430 + 6k refilled from
 * the dttune part row x the quest factor 0x92c81c(this, 2)+12 (C) = GU 0x99db8(this, part, 0) (S), W+0x42c bit 0x1000
 * / 0x800 cleared (the broken-piece rows of those parts) ---- */
static void heal_parts(void *self)
{
    uint8_t *rec = REC(self);
    if (partRank(self, 1)) {
        rec[0x3bc + 12 * 1] = 0;
        partHeal(self, 1, 0);
        FIELD(uint16_t, rec, REC_PARTFLAGS) &= (uint16_t)~0x1000;
    }
    if (partRank(self, 2)) {
        rec[0x3bc + 12 * 2] = 0;
        partHeal(self, 2, 0);
        FIELD(uint16_t, rec, REC_PARTFLAGS) &= (uint16_t)~0x800;
    }
}

/* ---- the dtbparts break records (Dalamadur dala_break.c's route, C there): GU 0x99f98 / 0x9d4f4 read {u8 part, u8 LR
 * count, u8 HR count, s8 group} from enemy+0x75f0 (+0x64 records, +0x8c count). The arc's dtbparts is Lao-Shan's
 * placeholder; these are em046's (emd word 32, 32-byte records, C): part 0 count 1 group 0 (joint 6), part 1 count 1
 * group 8 (joint 0), part 2 count 1 group 2 (joint 101), part 5 count 255 group 3 (joint 15, kind 1: the sever
 * effect), part 4 count 255 group 3 (joint 19, kind 1), part 6 count 2 group 1 (joint 4). GU group = 4U group + 1
 * (items_em092.py conds 20 / 30 / 40 / 50 = 4U groups 0..3 through GU's {10, 20, 30, 40, 50, 60}[group]); 4U group 8
 * (no reward) is left out as in Dalamadur (it would read past GU's table). Count 255 is reached only by 0x949a74 /
 * GU 0x9d4f4 (the brace sever on 10/114 / 10/116 below), which takes the first count-255 record of the part. */
#define EN_DTBPARTS 0x75f0
#define DTP_RECORDS 0x64
#define DTP_COUNT   0x8c
#define gu_new    FN(void *(*)(uint32_t), 0x7af3a0)   /* the dtbparts loader's heap (dala_break.c, C) */
#define gu_delete FN(void (*)(void *), 0x7af3e4)
#define N_BREAKS 5
static const uint8_t k_breaks[N_BREAKS][4] = {
    {0, 1, 1, 1}, {2, 1, 1, 3}, {5, 255, 255, 4}, {4, 255, 255, 4}, {6, 2, 2, 2},
};

static void break_install(void *self)
{
    static void *s_dtp;
    uint8_t *obj = FIELD(uint8_t *, self, EN_DTBPARTS);
    if (!obj || obj == s_dtp) return;
    s_dtp = obj;
    uint8_t *old = FIELD(uint8_t *, obj, DTP_RECORDS);
    uint32_t n = obj[DTP_COUNT], same = (n == N_BREAKS && old);
    for (uint32_t i = 0; same && i < 4 * N_BREAKS; i++) same = old[i] == k_breaks[i / 4][i % 4];
    if (same) return;
    uint8_t *mem = gu_new(4 * N_BREAKS);
    if (!mem) { logf("dahport: break records: alloc failed"); return; }
    for (uint32_t i = 0; i < 4 * N_BREAKS; i++) mem[i] = k_breaks[i / 4][i % 4];
    FIELD(uint8_t *, obj, DTP_RECORDS) = mem;
    obj[DTP_COUNT] = N_BREAKS;
    logf("dahport: break records: dtbparts %x had %u (first part %u group %d), now %u", (uint32_t)obj, n,
         n && old ? old[0] : 0, n && old ? (int8_t)old[3] : 0, N_BREAKS);
    if (old) gu_delete(old);
}

/* 4U 0x949a74(this, part), kind-1 record: em046_007 (group 55 element 7, C) posted at the record joint's matrix x
 * (0, 200, -200) (record +0xc.., scale 1.0, C), here at that world point (DAH_EFX_SEVER); 4U's own sounds of that post
 * (201 / 210..212) are left to GU's break sound of 0x9d4f4 (S: GU plays one per break record) */
static void sever_fx(void *self, uint32_t part)
{
    float m[16], p[4];
    jointMtx(self, part == 5 ? 15u : 19u, m);
    for (int k = 0; k < 3; k++) p[k] = m[4 + k] * 200.0f - m[8 + k] * 200.0f + m[12 + k];
    p[3] = 0.0f;
    void *e = efx_world(self, DAH_EFX_SEVER, p, 0);
    static uint32_t s_n;
    if (++s_n <= 10) logf("dahport: %x part %u severed: em046_007 at %d %d %d effect %x", (uint32_t)self, part,
                          (int)p[0], (int)p[1], (int)p[2], (uint32_t)e);
}

/* the s16 table 0xfe95c4 {200, 350, 500} by W+0x1e, 2400 in the prologue (C) */
static void rank_timer(void *self)
{
    static const int16_t k_t[3] = {200, 350, 500};
    uint32_t k = DAH_W(uint8_t, self, DW_RANK1E);
    statusTimer(self, dah_prologue() ? 2400u : (uint32_t)(int32_t)k_t[k < 3 ? k : 2]);
}

/* ---- slot 47 0x834ae8 = GU 129: action start (this, cat, num), C ---- */
void em092_action_start(void *self, uint32_t cat, uint32_t num)
{
    uint8_t *rec = REC(self);
    uint32_t mode_on = 0;   /* r4: 1 -> W+0x1c9 |= 1, else bit 0 cleared */
    once(self, 4, "W+0x28d = 1 (slot 47, every action)");
    switch (cat) {
    case 1: mode_on = num == 0 || num == 4 || num == 7; break;
    case 2: mode_on = num == 1 || num == 3; break;
    case 3: heal_parts(self); break;
    case 6:
        if (num >= 31 && num <= 34) {
            /* 0x834bc0: W+0x50 = yaw; W+0x30 = (target - (pos + k)) * (1/900, 0, 1/900), +0x3c = 0 */
            static const float k_off[4][3] = {{4763, 0, 124}, {-4763, 0, 128}, {-4065, 0, 454}, {4070, 0, 453}};
            const float *o = k_off[num - 31], *p = POS(self), *t = &FIELD(float, rec, REC_TGTPOS);
            float *v = &DAH_W(float, self, 0x30);
            DAH_W(uint16_t, self, DW_YAW50) = (uint16_t)YAW(self);
            v[0] = (t[0] - (o[0] + p[0])) * 0.00111111f;
            v[1] = 0.0f;
            v[2] = (t[2] - (o[2] + p[2])) * 0.00111111f;
            v[3] = 0.0f;
        } else if (num == 7) heal_parts(self);
        else if (num == 35) rank_timer(self);
        break;
    case 7:
        if (num == 2) mode_on = 1;
        else if (num == 6) heal_parts(self);
        else if (num == 7) DAH_W(uint8_t, self, DW_COUNT14)++;
        else if (num == 21) { DAH_W(uint16_t, self, DW_FLAGS) |= 0x20; rank_timer(self); }
        break;
    case 10:
        if (num == 141) {
            /* 0x834e64: in the local player's area: 0x93d8f4(this, x > 0 ? 11 : 9, 255, 1) = camera event 7 with the
             * camera list's entry 11 / 9 (GU 0xaa810 (a, 0, b, c), em092_move.c; s0 is not set by 4U here: 0.0) */
            if (playerArea() == FIELD(uint8_t, self, EN_AREA_B)) {
                uint32_t n = POS(self)[0] > 0.0f ? 11u : 9u;
                camEvent7(self, n, 0, 255, 1, 0.0f);
                static uint32_t s_n;
                if (++s_n <= 10) logf("dahport: %x 10/141 camera event 7 id %u", (uint32_t)self, n);
            }
        } else if (num == 114 || num == 116) {
            /* 0x834ecc: hit direction 4 -> W+0x42c |= 0x40, 0x949a74(this, 4); 5 -> |= 0x80, (this, 5) */
            uint32_t d = hitDir(self);
            if (d == 4 || d == 5) {
                FIELD(uint16_t, rec, REC_PARTFLAGS) |= (uint16_t)(d == 4 ? 0x40 : 0x80);
                break_install(self);   /* port-only: the records must be in place (also done every frame) */
                partBreakFx(self, d);  /* 0x949a74: reward flag + break sound (GU) */
                sever_fx(self, d);     /* 0x949a74's kind-1 effect (4U) */
                static uint32_t s_n;
                if (++s_n <= 10)
                    logf("dahport: %x 10/%u brace %u severed: reward flags %x", (uint32_t)self, num, d, rec[0x5cbe]);
            }
        } else if (num == 136) {
            dah_bgm_eiyu(1);   /* 0x834e00: [0xfccd6c]+0x1779 = 1 (dah_bgm.c, C) */
        } else if (num == 175 || num == 176) {
            uint8_t *k = &DAH_W(uint8_t, self, DW_RANK1E);
            if (*k < 2) (*k)++;
            rank_timer(self);
        }
        break;
    case 11:
        /* 0x834f7c: the six records released, state word 0 */
        dah_records_release(self);
        SLOTS(uint32_t, self, SL_STATE) = 0;
        break;
    }
    if (mode_on) MODE(self) |= 1;
    else if (MODE(self) & 1) MODE(self) -= 1;
    if (dah_prologue()) {
        /* 0x835028.., the prologue only (story +0xad20 and W+0xb15 tutorial steps, sQuest+0xad20 += 1, 0xbe28e8
         * messages 22 / 27 / 35 / 29, sQuest-side +0x1789 = 1): never here */
        dah_stub(self, "prologue tutorial steps 0x835028", cat, num);
    }
}

/* the hunter's 4U +0x9a8 (monsters/4u/dalamadur/module/dala_walk.c; weak: a build without that package calls nothing) */
int dala_walk_hunter_on(const void *pl) __attribute__((weak, visibility("hidden")));

/* ---- slot 51 0x8352b0 = GU 133: AI conditions (16 cases, jump table 0x8352c4, C) ---- */
int em092_cond(void *self, uint32_t id)
{
    uint8_t *rec = REC(self);
    switch (id) {
    case 0: return MODE(self) & 1;
    case 1: return DAH_W(uint8_t, self, DW_COUNT14) != 0;
    case 2: {   /* W+384 vertical speed: >= 630 -> 0, (0, 630) -> 1, (-1300, 0] -> 2, else 3 (bit compares, C) */
        float v = VSPEED(self);
        int32_t b = FIELD(int32_t, rec, REC_VSPEED);
        if (b >= 0x441d8000) return 0;
        if (v > 0.0f) return 1;
        return (uint32_t)b < 0xc4a28000u ? 2 : 3;
    }
    case 3: {   /* x (s32 bits): > 6200 -> 2, > 5380 -> 1, else 0 */
        int32_t x = FIELD(int32_t, rec, REC_POS_X);
        return x > 0x45c1c000 ? 2 : x > 0x45a82000 ? 1 : 0;
    }
    case 4:     /* prologue -> 2; spawn byte 3 (W+0x797e) == 1 -> 3, else 0 (GU rec+0x5cb6: 0 on our quests, S) */
        if (dah_prologue()) return 2;
        return rec[REC_SPAWN_B3] == 1 ? 3 : 0;
    case 5: return DAH_W(uint16_t, self, DW_FLAGS) & 1;
    case 6: return (uint32_t)FIELD(int32_t, rec, REC_POS_X) > 0xc4fa0000u;   /* x < -2000 */
    case 7: return (DAH_W(uint16_t, self, DW_FLAGS) & 0x20) != 0;
    case 8: return partRank(self, 1) != 0;
    case 9: {
        if (partRank(self, 2)) return 1;
        /* uShell020 [W+0x20] (one iteration): none -> 2, its byte +0xf2 set -> 3, else 0. 4U +0xf2 = the GU shell's
         * mode byte (em092_shell020.c dah_shell20_state: 0 on the back, 1 flying, 2 landed) */
        void *sh = DAH_W(void *, self, DW_SHELL20);
        if (!sh) return 2;
        return dah_shell20_state(sh) ? 3 : 0;
    }
    case 10: return dah_story() >= 5;
    case 11: return dah_story() >= 9;
    case 12: return dah_story() >= 11;
    case 13: return dah_story() >= 14;
    case 14: return YAW(self) - 0x71c8u < 0x1c71u;
    case 15: {
        /* target kind != 1 -> 1; hunter 0x92c960(this, W+0x27a, W+0x27c) (GU 0xc2eb4, the uPlayer): none -> 1;
         * hunter work [+0xa29c]: none -> 0 (GU has no separate work: the uPlayer itself, never 0 here), its +0x9a8
         * (stood on a walkable monster at his last ground call) == 0 -> 1 else 0 (C). GU has no such byte: the
         * Dalamadur package's walk state for 4U's window (dala_walk.c dala_walk_hunter_on, the hooks that also run
         * Dah'ren's back). Weak: without that package the back is not walkable and the answer stays 1 (logged). */
        if (rec[REC_TGT_KIND] != 1) return 1;
        void *h = tgtHunter(self, rec[REC_TGT_KIND + 2], rec[REC_TGT_KIND + 4]);
        if (!h) return 1;
        if (!dala_walk_hunter_on) {
            dah_stub(self, "cond 15: no Dalamadur package (walk state) -> 1", 15, 0);
            return 1;
        }
        return dala_walk_hunter_on(h) ? 0 : 1;
    }
    case DAH_COND_OP03: case DAH_COND_OP06: case DAH_COND_OP5D:   /* port-only: 4U ops 03 / 06 / 5d (em092_area.c) */
        return dah_area_cond(self, id);
    }
    return 0;
}

/* ---- slot 46 0x833590 = GU 127: action remap (C): 7.26 / 7.28 become 7.29 / 7.31 at rank tier >= 5 (C: 0x8335c0 /
 * 0x8335dc call 0x69ae70 and compare with 5; review 2026-12-13) ---- */
static void em092_slot127(void *self, uint8_t *cat, uint8_t *num)
{
    (void)self;
    if (*cat != 7 || (*num != 26 && *num != 28)) return;
    uint8_t *q = QUEST;
    if (q && questRank(q) >= 5) *num = *num == 26 ? 29 : 31;
}

/* ---- slot 50 0x8351f8 = GU 132: the sand material by DW_FLAGS bit 2 (C): state W+0x6c 0 -> 1 with "sand_off" when
 * the bit clears, 1 -> 0 with "sand_on" when it sets; frame 0 after each play ---- */
static void em092_slot132(void *self)
{
    uint8_t *st = &DAH_W(uint8_t, self, DW_MATCTL + 0xc);
    uint32_t on = DAH_W(uint16_t, self, DW_FLAGS) & 2, anim;
    if (*st == 0) { if (on) return; *st = 1; anim = DAH_W(uint32_t, self, DW_MATCTL + 8); }
    else if (*st == 1) { if (!on) return; *st = 0; anim = DAH_W(uint32_t, self, DW_MATCTL + 4); }
    else return;
    void *mat = DAH_W(void *, self, DW_MATCTL);
    if (!mat) return;
    animPlay(mat, 0, anim);
    FIELD(float, mat, MAT_FRAME0) = 0.0f;
    static uint32_t s_n;
    if (++s_n <= 30) logf("dahport: %x sand material -> %s", (uint32_t)self, *st ? "sand_off" : "sand_on");
}

/* ---- slot 60 0x835ab8 = GU 143: break flinch (C): part 3 with rank bit 0 clear and W+0x1c8 == 0 -> 1 ---- */
static int em092_slot143(void *self, uint32_t part)
{
    return part == 3 && !(partRank(self, 3) & 1) && STATE(self) == 0;
}

/* ---- slot 82 0x8332b8 = GU 175 (C): 0 on stage 6 area 1, else 1 ---- */
static int em092_slot175(void *self)
{
    return !(dah_on_desert() && FIELD(uint8_t, self, EN_AREA_B) == 1);
}

/* ---- slot 55 0x8338d4 = GU 261 (S): after an area transfer; the Great Desert's camp exit by fight section ----
 * Where (S): 4U's area transfer 0x918a30 ends with 0x9222d0(this, 0) and a tail call of vtable slot 55 (0x918e50);
 * GU's transfer 0xb5d6c (pairs.tsv S) ends with 0xbdf1c (= 0x9222d0, W) and a call of slot 261 (vt+0x414, 0xb5f58),
 * GU's only caller of that slot (C). GU's base 0xca1d4 (uFestaEnemy) stays: it is called where 4U calls its base
 * 0x92b4ec (S); 4U's base clears the think's state bytes W+0xb15 / +0xb16 (C), GU's does not, so that part is done
 * here (test 5).
 * 4U body (C): 0x6c6d24(sGame) first: on stage 6 (sGame+0xc8c) it sets sStage+0x1c bit 0; before that, when no hunter
 * area change is pending (sGame+0xcc0 bit 0) and area_change_wait_flag (sGame+0x2f7c, the DTI name at 0x2b0e4c) is 0,
 * it moves the local hunter to area 2 (0xb3d390(hunter, 4), then 0x2b16ac(sGame, 2, 0) = next area +0xc94 = 2,
 * variant +0xc9c = 0, +0xcc0 |= 1). Then the base 0x92b4ec, then in area 2 (W+0x14c): setTargetMode(0), setMotion(50,
 * 0, 0), vertSet(0), HP floor W+0x3f8 = -1.0 (literal 0x833950).
 * The camp exit (C): 4U's hunter exit check 0x6c6160 skips an exit whose id (SIS record +0, as a bit number) is clear
 * in the stage mask sStage+0x14; aMap06's area-0 setup 0x656974 sets bit 1 (the exit to area 1, id 1) while
 * sStage+0x1c bit 0 is clear and bit 2 (the exit to area 2, id 2) once it is set. m06a00d's two exits share one spot
 * (0, 200, 930), r 300 (C, data). GU's hunter exit loop 0x50005c takes the first exit it stands in, no mask (C), so
 * dah_camp_exit_c (hook at 0x50012c, MID_EXIT 0x500198 = the loop's own "not this exit") skips the camp exit of the
 * other section: exit target 1 / 2 stands for id 1 / 2 (the same pairs on m06a00d, C).
 * The hunter move to area 2 (2026-12-10 night): em092_area.c dah_area_hunters / dah_area_frame, through GU's own
 * request (*0x18977a0 +0x1a4 bit 2, *0x188ca48 +0x4a next area, +0x51 variant: GU's exit code 0x500244 and its
 * consumer 0x69fa38, C) behind GU's own exit gates, which stand in for area_change_wait_flag (no GU twin, S); 4U's
 * 0xb3d390(hunter, 4) is not ported (no GU twin found). */
static uint8_t s_camp_area2;   /* = 4U sStage+0x1c bit 0 (per machine, as 4U's), cleared at Dah'ren's spawn */
#define festaSlot261 FN(void (*)(void *), 0xca1d4)
static void em092_slot261(void *self)
{
    static uint32_t s_n;
    if (dah_on_desert()) {   /* 0x6c6d24 (stage 6) */
        if (!s_camp_area2 && ++s_n <= 10)
            logf("dahport: %x area transfer to %u: camp exit now leads to area 2 (4U sStage+0x1c bit 0), the local "
                 "hunter is moved to area 2 (4U 0x6c6d24)", (uint32_t)self, FIELD(uint8_t, self, EN_AREA_B));
        dah_area_hunters(self);
        s_camp_area2 = 1;
    }
    festaSlot261(self);      /* GU's base (4U 0x92b4ec, S) */
    /* 4U's base 0x92b4ec (C, test 5 2026-12-12): W+0xb15 = W+0xb16 = 0, the think's state bytes (em092.h EN_TL_STATE).
     * GU's base 0xca1d4 (-> 0xa4b10) only passes the area to the attached objects and keeps +0x7305 / +0x7306, so in
     * area 2 the timeline g0 s2 met the area-1 state 0x7b, which it has no case for: its else `00 00 ff` (test 5 log
     * 00:10:58..00:11:49: 0/7 for the whole stay in area 2). With 0, g0 s2 starts at its state 0 as in 4U. */
    {
        uint32_t s0 = FIELD(uint8_t, self, EN_TL_STATE), s1 = FIELD(uint8_t, self, EN_TL_STATE + 1);
        FIELD(uint8_t, self, EN_TL_STATE) = 0;
        FIELD(uint8_t, self, EN_TL_STATE + 1) = 0;
        if (++s_n <= 10)
            logf("dahport: %x area transfer: think state bytes %u / %u -> 0 / 0 (4U base 0x92b4ec: W+0xb15 / +0xb16 = "
                 "GU +0x7305 / +0x7306), area %u", (uint32_t)self, s0, s1, FIELD(uint8_t, self, EN_AREA_B));
    }
    if (FIELD(uint8_t, self, EN_AREA_B) == 2) {   /* 0x8338f4 */
        setTargetMode(self, 0);
        setMotion(self, 50, 0.0f, 0.0f);
        vertSet(self, 0.0f);
        FIELD(float, REC(self), REC_HP_FLOOR) = -1.0f;
        if (++s_n <= 10) logf("dahport: %x area 2 entry: motion 50, vertSet 0, HP floor -1 (4U slot 55)", (uint32_t)self);
    }
}

/* hook at 0x50012c (`mov r6, r0`) in GU's hunter exit loop 0x50005c: r0 = the exit object (target area +0x21, the
 * exit serializer around 0x4f2fa8, C); the hunter's area = *0x188ca48 +0x49 (playerArea 0x4971c; the loop's own area test reads
 * the same byte at 0x500218, C). 1 = skip this exit (MID_EXIT 0x500198) */
#define campPlayerArea FN(uint32_t (*)(void), 0x4971c)
int dah_camp_exit_c(uint32_t *regs)
{
    static uint32_t s_n;
    if (!dah_on_desert() || !regs[0] || campPlayerArea() != 0) return 0;
    uint32_t target = FIELD(uint8_t, (void *)regs[0], 0x21), open = s_camp_area2 ? 2u : 1u;
    if (target == open || (target != 1 && target != 2)) return 0;
    if (++s_n <= 6) logf("dahport: camp exit to area %u closed (section exit: area %u)", target, open);
    return 1;
}

void em092_slots_spawn_reset(void)
{
    s_camp_area2 = 0;
}

void em092_slots_register(uint32_t *vt)
{
    vt[261] = (uint32_t)&em092_slot261;
    vt[127] = (uint32_t)&em092_slot127;
    vt[130] = (uint32_t)&em092_slot130;
    vt[132] = (uint32_t)&em092_slot132;
    vt[143] = (uint32_t)&em092_slot143;
    vt[175] = (uint32_t)&em092_slot175;
}

/* object delete: the GU gathering points of the records and the 11.0 carve points (em092_slots_48.c); effects:
 * dah_arrows_release */
void em092_delete_parts(void *self)
{
    dah_records_release(self);
    dah_carve_release(self);
}
