/* uEm093_00 (Great Jaggi = 4U uEm015): the class, registered through package.toml `code = "em093"` (module/build.py).
 * Pattern: Dah'ren Mohran's em092.c.
 * Overrides (4U vtable 0xe66184, C): GU 118 = 4U 39 0x718c0c, 119 = 40 0x718c5c, 125 = 44 0x71b534 (em093_act.c),
 * 133 = 51 0x71bdc4, 253 = the AI think block of the framework (gj.c), 129 = 47 0x71ba6c (incl. the pack call),
 * 143 = 60 0x71c028, 171 / 172 = 78 / 79, 4U 77 (the snore) and 66's mode byte from 119; 130 / 137 / 144 = 48 / 54 /
 * 61 (em093_slots.c). 4U 36 has no GU slot (em093_slots.c head). */
#include "game.h"
#include "util.h"
#include "frenzy.h"
#include "em093.h"

MtDTI g_em093_dti;                                /* referenced by the registry class table once `code = "em093"` */
static uint32_t s_dti_vt[2 + 3];                  /* 2 header words + 3 slots; address point = &s_dti_vt[2] */
static uint32_t s_vt[2 + VT_uFestaEnemy_SLOTS];   /* copy of uFestaEnemy's object vtable with our overrides */

#define EN_AREA_B 0x1054   /* 4U W+0x14c area = GU this+0x1054 (Dah'ren em092.h, C) */

/* GU 118 = 4U slot 39 0x718c0c (C): W+0 = 0.0, W+4 = the area, W+8 = 0.0, W+0xc = 0, W+0x10 = 0, W+0x14 = 0.0 */
void em093_spawn_setup(void *self, uint32_t flag)
{
    (void)flag;
    GJ_W(float, self, GW_TIMER) = 0.0f;
    GJ_W(uint32_t, self, GW_AREA) = FIELD(uint8_t, self, EN_AREA_B);
    GJ_W(float, self, GW_HEIGHT) = 0.0f;
    GJ_W(uint32_t, self, GW_ANGLE) = 0;
    GJ_W(uint32_t, self, GW_10) = 0;
    GJ_W(float, self, GW_14) = 0.0f;
}

/* GU 119 = 4U slot 40 0x718c5c (C): timerDown(W+0); on an area change W+0 = 0.0; W+4 = the area. Then 4U slot 77
 * (em093_snore; S: GU's uFestaEnemy has no per-frame slot we found at 4U 77's place, so it runs here each frame) */
void em093_state_frame(void *self)
{
    timerDown(self, &GJ_W(float, self, GW_TIMER), 1.0f);
    uint32_t area = FIELD(uint8_t, self, EN_AREA_B);
    if (GJ_W(uint32_t, self, GW_AREA) != area) GJ_W(float, self, GW_TIMER) = 0.0f;
    GJ_W(uint32_t, self, GW_AREA) = area;
    em093_snore(self);
    em093_mode_frame(self);    /* 4U slot 66's mode byte (em093_slots.c) */
}

/* 4U slot 77 0x71bf68 (C): while in action 10/100 or 11/18 (the sleep tables): timerDown(W+0x14); at 0: W+0x14 = 108,
 * W+0x10 toggled, sound 137 (W+0x10 now 1) or 138 at joint 4: 0x2fcc50(mgr *0xfccd6c, id, this, 4, area, -2) = GU
 * 0x4efd74(mgr *(main+0x1896f5c), ...) (C: Berserk berserk.c, Dalamadur em090_act7.c). The ids are 4U's numbers in
 * his own sound bank (the bank question is the package's, notes/plan.md). */
typedef void (*snd_joint_t)(void *mgr, uint32_t id, void *owner, uint32_t joint, uint32_t area, int32_t arg);
#define sndJoint   FN(snd_joint_t, 0x4efd74)
#define SND_MGR    (*(void **)MAIN(0x1896f5c))
void em093_snore(void *self)
{
    if (!isAction(self, 10, 100) && !isAction(self, 11, 18)) return;
    if (!timerDown(self, &GJ_W(float, self, GW_14), 1.0f)) return;
    GJ_W(float, self, GW_14) = 108.0f;
    uint8_t t = GJ_W(uint8_t, self, GW_10) == 0 ? 1 : 0;
    GJ_W(uint8_t, self, GW_10) = t;
    void *m = SND_MGR;
    if (m) sndJoint(m, t ? 137u : 138u, self, 4, FIELD(uint8_t, self, EN_AREA_B), -2);
}

/* GU 129 = 4U slot 47 0x71ba6c (self, cat, num), C for each case's read:
 *   1/4, 1/15: W+0 = 5400.0 (the eat stay)          1/14: 0x939090 (W+0x559 &= ~1) = GU 0xc2660 (C)
 *   1/5: stamina back after eating: target kind W+0x278 == 7 -> 0x955260(1000), else tired (0x92e998) ? 0x91b7e8(1000)
 *        : 0x91b7e8(300) -> GU 0xbfca8(self, 3, 0) (S: its body has the same target-kind-7 test on rec+0x230 and the
 *        tired split (0x816d0); GU's amounts come from its data, 3 = the kind GU's own eat sites pass)
 *   1/12: the call of his pack, only when this machine controls him (W+0x1d9 = GU EN_CONTROLLED, as 4U): 2 x em 56,
 *        then 2 x em 57 via 0x917d48 -> 0x68251c(mgr *0xf32004, W+0x1c4, em, 0, area, 255, 1, 2, 9, 255, 0, 0) = GU
 *        0x6a4d8(*(main+0x1851fe0), rec+0x1b6, id, 0, area, 255, 1, 2, 9, 255, 0, 0) (C: GU's own 0xd91f70 passes
 *        exactly this list; 0xd507cc the same with two pointers). GU ids: Jaggi 0x1022, Jaggia 0x1023. GU's spawner
 *        makes them as GU's own pack calls do, so the other machines get them the same way.
 *   1/42: W+0x790d = 1; 1/43: W+0x53a = 1, W+0x790d = 3, 0x9482d4; 1/44: W+0x790d = 4; 1/45: W+0x53a = 1,
 *        W+0x790d = 4, 0x9482d4 -> the core's frenzy state (frenzy.c frenzy_class_pose / _on; Nachtrag 4)
 *   2/41: W+0x7993 = 0 -> GU rec+0x5ccb (Dalamadur dala_react.c, C)
 *   10/100: W+0x14 = 0.0, W+0x10 = 0 (the snore clock)       10/167: 0x911f58(this, W+408, 60, 0) = itemDrop
 *   10/217, 10/225: 0x937664 + sound event 0x407 / 0x408 -> frenzy.c frenzy_class_overcome (Nachtrag 4)
 *   11/18: W+0x14 = 252.0, W+0x10 = 0 */
typedef void (*em_spawn_t)(void *mgr, uint32_t unit, uint32_t id, uint32_t zero, uint32_t area, uint32_t a,
                           uint32_t b, uint32_t c, uint32_t d, uint32_t e, void *p0, void *p1);
#define emSpawn    FN(em_spawn_t, 0x6a4d8)          /* [0x68251c] */
#define EM_MGR     (*(void **)MAIN(0x1851fe0))      /* [*0xf32004] (module/main.c ENEMY_MGR) */
#define REC_UNIT   0x1b6                            /* u16 [4U W+0x1c4] (C: GU 0xd5078c reads it for 0x6a4d8) */
#define REC_7993   0x5ccb                           /* u8 [4U W+0x7993] (C, dala_react.c) */
#define staminaBack FN(void (*)(void *, uint32_t, uint32_t), 0xbfca8)   /* [0x955260 / 0x91b7e8] (S) */
/* 4U 0x939090: W+0x559 bit 0 cleared = GU 0xc2660: rec+0x527 bit 0 cleared (C: the same five instructions, W+0x55a /
 * 0x55c = rec+0x528 / 0x52a in the Tigerstripe table, so W+0x559 = rec+0x527) */
#define flag559Off FN(void (*)(void *), 0xc2660)
#define JAGGI_ID   0x1022
#define JAGGIA_ID  0x1023
void em093_action_start(void *self, uint32_t cat, uint32_t num)
{
    if (cat == 1) {
        switch (num) {
        case 4: case 15: GJ_W(float, self, GW_TIMER) = 5400.0f; return;
        case 5: staminaBack(self, 3, 0); return;
        case 12: {
            if (FIELD(uint8_t, self, EN_CONTROLLED) != 1) return;
            void *m = EM_MGR;
            if (!m) return;
            uint32_t unit = FIELD(uint16_t, REC(self), REC_UNIT), area = FIELD(uint8_t, self, EN_AREA_B);
            for (int i = 0; i < 2; i++) emSpawn(m, unit, JAGGI_ID, 0, area, 255, 1, 2, 9, 255, 0, 0);
            for (int i = 0; i < 2; i++) emSpawn(m, unit, JAGGIA_ID, 0, area, 255, 1, 2, 9, 255, 0, 0);
            FIELD(uint8_t, self, GJ_F_CALLED) = 1;
            logf("gjport: %x pack call 2 x %x + 2 x %x (area %u)", (uint32_t)self, JAGGI_ID, JAGGIA_ID, area);
            return;
        }
        case 14: flag559Off(self); return;
        /* the frenzy writes of vt47 (frenzy.c frenzy_class_*, PR 89 Nachtrag 4; no-ops without a frenzy state) */
        case 42: frenzy_class_pose(self, 1); return;
        case 43: frenzy_class_on(self); frenzy_class_pose(self, 3); return;
        case 44: frenzy_class_pose(self, 4); return;
        case 45: frenzy_class_on(self); frenzy_class_pose(self, 4); return;
        }
        return;
    }
    if (cat == 2 && num == 41) { REC(self)[REC_7993] = 0; return; }
    if (cat == 10) {
        if (num == 100) { GJ_W(float, self, GW_14) = 0.0f; GJ_W(uint8_t, self, GW_10) = 0; }
        else if (num == 167) itemDrop(self, POS(self), 60, 0);
        else if (num == 217 || num == 225) frenzy_class_overcome(self, num == 217 ? 0x407 : 0x408);   /* 0x937664 */
        return;
    }
    if (cat == 11 && num == 18) { GJ_W(float, self, GW_14) = 252.0f; GJ_W(uint8_t, self, GW_10) = 0; }
}

/* 4U's two sound-call conditions of his call table (Nachtrag 9, the user's "Ja einbauen"; C): GU's getter 0xb1d1c
 * (self, var) answers 0 for both, 4U's 0x9431f4 (jump table 0x94320c) answers:
 *   104 (0x943728): em 15 (W+0x1c0) and the action number W+0x1cb (any category) in 10..13 -> 1, else 0;
 *   96 (0x9438c0): W+0x790d (the frenzy pose) 1 or 6 -> 1, else 0. Every store to W+0x790d for em 15 (his vt47 1/42 =
 *       1, 1/43 = 3, 1/44 / 1/45 = 4, 0x71adf4 = 2; the frame's frenzy start 2 / 3 / 4, overcome 0, spawn 4 / 0, Apex 9)
 *       says 1 = his frenzy fake sleep 1/42; 6 is the Apex fake sleep, kept as 4U's test. frenzy_pose = the core's copy.
 * Called first by Stygian's hook on the same site (em057_01_sndvar_c: a site has one hook); 1 = answered (regs[R0]).
 * Only his sounds' choice: no new sound. Multiplayer: every machine plays its own sounds; the inputs (his ID, the
 * action number GU's action message carries, the pose his action starts write on every machine) are the same on all. */
int em093_sndvar(uint32_t *regs)
{
    void *self = (void *)regs[0];
    uint8_t num, pose;
    if (!self || FIELD(uint16_t, self, EN_ID) != EM093_ID) return 0;
    if (regs[1] == 104) {
        num = FIELD(uint8_t, self, EN_ACT_NUM);
        regs[0] = num >= 10 && num <= 13;
        return 1;
    }
    if (regs[1] == 96) {
        pose = frenzy_pose(self);
        regs[0] = pose == 1 || pose == 6;
        return 1;
    }
    return 0;
}

/* GU 143 = 4U slot 60 0x71c028 (C): part 1 and its rank's bit 0 clear (0x94741c = GU partRank 0x9d428) */
int em093_break_flinch(void *self, uint32_t part)
{
    return part == 1 && !(partRank(self, 1) & 1);
}

/* GU 171 / 172 = 4U slots 78 0x71c074 / 79 0x71c050 (C): 4U sends W+8 (the jump's height) and W+0xc (its angle) as
 * the class's 8 bytes. GU: the base bytes first (0xb17d8 / 0xb17f4, Dalamadur dala_shah.c, C), ours after them at 2
 * (bytes 2..9; Dalamadur uses 2..6 for its own class only, frenzy.c byte 19) */
typedef void (*net_bytes_t)(void *self, uint8_t *buf, uint32_t size);
#define netGetBase FN(net_bytes_t, 0xb17d8)
#define netSetBase FN(net_bytes_t, 0xb17f4)
#define GJ_NET_OFF 2
void em093_net_get(void *self, uint8_t *out, uint32_t size)
{
    netGetBase(self, out, size);
    if (size < GJ_NET_OFF + 8) return;
    const uint8_t *w = &GJ_W(uint8_t, self, GW_HEIGHT);
    for (uint32_t i = 0; i < 8; i++) out[GJ_NET_OFF + i] = w[i];
}

void em093_net_set(void *self, const uint8_t *in, uint32_t size)
{
    netSetBase(self, (uint8_t *)in, size);
    if (size < GJ_NET_OFF + 8) return;
    uint8_t *w = &GJ_W(uint8_t, self, GW_HEIGHT);
    for (uint32_t i = 0; i < 8; i++) w[i] = in[GJ_NET_OFF + i];
}

/* object slot 133 = 4U slot 51 0x71bdc4 (AI op 0x6f; C for each case's read):
 *   0: W+0x1c9 == 1 (GU REC_MODE, game.h)        2: a wall ahead of him (0x2b9cd4 = GU 0x1835b8, em093_slots.c)
 *   4: the class float W+0 > 0.0                  5: W+0x544 != 0 = the frenzy state (core module/frenzy.c field
 *      0x544, frenzy_flag: Stygian Zinogre's / Dah'ren's pattern; 0 outside a frenzy quest, as 4U's field)
 *   any other id: 0. Port-only: COND_REASON 0x40 = GU's move reason this+0x73f5 (= 4U W+0x1f3, the switch 4U's op 0x40
 *   reads; tools/build_em093_arc.py area_scripts gives his move kind script `6f 00 40` in its place) */
#define COND_REASON 0x40
int em093_cond(void *self, uint32_t id)
{
    switch (id) {
    case 0: return MODE(self) == 1;
    case 2: return gj_cond2(self);
    case 4: return GJ_W(float, self, GW_TIMER) > 0.0f;
    case 5: return frenzy_flag(self, 0x544) != 0;
    case COND_REASON: return FIELD(uint8_t, self, 0x73f5);
    default: return 0;
    }
}

static void *em093_ctor(void *self)
{
    uFestaEnemy_ctor(self);
    FIELD(uint32_t, self, 0) = (uint32_t)&s_vt[2];
    FIELD(uint32_t, self, EN_WORK) = FIELD(uint32_t, self, EN_RECORD) + 96;
    gj_fields_init(self);
    return self;
}

static void *em093_new_instance(MtDTI *dti)
{
    (void)dti;
    void *a = get_allocator(&g_em093_dti);
    void *(*alloc)(void *, uint32_t, uint32_t, uint32_t) = (*(void ***)a)[0x20 / 4];
    void *mem = alloc(a, GJ_SIZE, 16, g_em093_dti.w[7]);
    logf("gjport: uEm093_00 new_instance -> %x", (uint32_t)mem);
    return mem ? em093_ctor(mem) : 0;
}

static void em093_delete(void *self)
{
    uFestaEnemy_dtor(self);
    void *a = get_allocator(&g_em093_dti);
    void (*release)(void *, void *) = (*(void ***)a)[0x34 / 4];
    release(a, self);
}

static MtDTI *em093_get_dti(void *self)
{
    (void)self;
    return &g_em093_dti;
}

void em093_register_class(void)
{
    const uint32_t *base_vt = (const uint32_t *)VT_uFestaEnemy;
    for (int i = 0; i < 2 + VT_uFestaEnemy_SLOTS; i++) s_vt[i] = base_vt[i - 2];
    s_vt[2 + SLOT_DTOR_DELETE] = (uint32_t)&em093_delete;
    s_vt[2 + SLOT_GET_DTI] = (uint32_t)&em093_get_dti;
    s_vt[2 + SLOT_ACTION] = (uint32_t)&em093_act_run;
    s_vt[2 + SLOT_SPAWN_SETUP] = (uint32_t)&em093_spawn_setup;
    s_vt[2 + SLOT_STATE_FRAME] = (uint32_t)&em093_state_frame;
    s_vt[2 + SLOT_THINK_BLOCKED] = (uint32_t)&gj_think_blocked;
    s_vt[2 + SLOT_AI_COND] = (uint32_t)&em093_cond;
    s_vt[2 + SLOT_ACTION_START] = (uint32_t)&em093_action_start;
    s_vt[2 + 143] = (uint32_t)&em093_break_flinch;   /* GU 143 (Dalamadur em090.h SLOT_BREAK_FLINCH) */
    s_vt[2 + 171] = (uint32_t)&em093_net_get;        /* GU 171 / 172 (Dalamadur dala_shah.h) */
    s_vt[2 + 172] = (uint32_t)&em093_net_set;
    em093_slots_register(&s_vt[2]);                   /* GU 130 / 137 / 144 + his battle theme (em093_slots.c) */
    frenzy_class_react(EM093_ID, gj_cat10);           /* the core's overcome plays his own 10/217 (frenzy.c) */

    const uint32_t *base_dvt = (const uint32_t *)DTIVT_uEm001_00;
    for (int i = 0; i < 2 + 3; i++) s_dti_vt[i] = base_dvt[i - 2];
    s_dti_vt[2 + 2] = (uint32_t)&em093_new_instance;

    MtDTI_ctor(&g_em093_dti, "uEm093_00", DTI_uFestaEnemy, GJ_SIZE, 0, 0, 0);
    g_em093_dti.w[0] = (uint32_t)&s_dti_vt[2];
    logf("gjport: uEm093_00 DTI %x id %x size %x", (uint32_t)&g_em093_dti, g_em093_dti.w[7], GJ_SIZE);
}
