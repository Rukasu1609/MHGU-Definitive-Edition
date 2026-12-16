/* uEm092_00 (Dah'ren Mohran = 4U uEm046): a new monster class derived from uFestaEnemy, registered at its registry
 * index (allocations.toml dahren_mohran, package.toml code = "em092"). Pattern: Dalamadur's em090.c. */
#include "game.h"
#include "util.h"
#include "em092.h"
#include "port.h"

MtDTI g_em092_dti;                                /* referenced by the registry class table (tables.S) */
static uint32_t s_dti_vt[2 + 3];                  /* 2 header words + 3 slots; address point = &s_dti_vt[2] */
static uint32_t s_vt[2 + VT_uFestaEnemy_SLOTS];   /* copy of uFestaEnemy's object vtable with our overrides */

/* 4U sQuest+0xad64 bit 0x800: the prologue quest only (em092.h, S) */
int dah_prologue(void) { return 0; }

/* 4U sQuest+0xad20: the scripted tutorial / prologue step of the running quest, not the story progress (em092.h; C
 * for the writers, 2026-12-10). It is 0 on every quest outside the scripted ones, so 0 here is 4U's own value on the
 * six ported quests (S), and AI conditions 10..13 (>= 5 / 9 / 11 / 14) are false there in 4U too. Test builds can
 * still set it: GOG_DEFINES="DAH_STORY=14". */
#ifndef DAH_STORY
#define DAH_STORY 0
#endif
int dah_story(void) { return DAH_STORY; }

/* 4U "stage == 6" (W+0x14b, [stage]+0xc8c): the Great Desert alias runs (GU stage 26 as folder 33) */
int dah_on_desert(void)
{
    const struct port_stage *s = port_running_alias();
    return s && s->folder == DAHREN_MOHRAN_STAGE_FOLDER;
}

static void *em092_ctor(void *self)
{
    uFestaEnemy_ctor(self);
    FIELD(uint32_t, self, 0) = (uint32_t)&s_vt[2];
    FIELD(uint32_t, self, EN_WORK) = FIELD(uint32_t, self, EN_RECORD) + 96;
    dah_fields_init(self);
    /* 4U ctor 0x835dfc (C): W+0 = 6 x u16 -1, W+12.. = 6 x 0xff, +0x12 = 0, +0x18 = 0.0, +0x1c = -1, +0x14 = 0,
     * +0x54..0x5c = 0, +0x15 = 0 (dah_fields_init zeroed the rest) */
    for (uint32_t k = 0; k < 6; k++) {
        DAH_W(int16_t, self, DW_REC_IDS + 2 * k) = -1;
        DAH_W(uint8_t, self, DW_REC_B + k) = 0xff;
    }
    DAH_W(int16_t, self, DW_U1C) = -1;
    return self;
}

/* DTI slot 2 */
static void *em092_new_instance(MtDTI *dti)
{
    (void)dti;
    void *a = get_allocator(&g_em092_dti);
    void *(*alloc)(void *, uint32_t, uint32_t, uint32_t) = (*(void ***)a)[0x20 / 4];
    void *mem = alloc(a, DAH_SIZE, 16, g_em092_dti.w[7]);
    logf("dahport: uEm092_00 new_instance -> %x", (uint32_t)mem);
    return mem ? em092_ctor(mem) : 0;
}

/* object slot 1: deleting destructor (4U 0x835ebc: base dtor 0x956180, then the class allocator's release) */
static void em092_delete(void *self)
{
    em092_delete_parts(self);
    dah_arrows_release(self);
    dah_walk_release(self);
    dah_shell_release(self);
    dah_ship_release(self);
    uFestaEnemy_dtor(self);
    void *a = get_allocator(&g_em092_dti);
    void (*release)(void *, void *) = (*(void ***)a)[0x34 / 4];
    release(a, self);
}

/* object slot 125 = 4U slot 44: run the current action, per frame */
static void em092_action(void *self)
{
    FIELD(uint32_t, self, F_FRAMES)++;
    em092_act_run(self);
    dah_ctl_log(self);
}

/* object slot 119 = 4U slot 40 (em092_slots.c), then the ship and the shells' per-frame parts, then the area move's
 * route end (4U 0x927748 from uEnemy's frame 0x94d2b8) and the hunters' move (em092_area.c) */
static void em092_frame(void *self)
{
    em092_state_frame(self);
    dah_ship_frame(self);
    dah_shell_frame(self);
    dah_area_frame(self);
    dah_rope_frame();
}

/* object slot 168: after the motion update, joints current (Dalamadur's dala_walk_frame slot): the walk sets */
#define SLOT_WALK 168

static MtDTI *em092_get_dti(void *self)
{
    (void)self;
    return &g_em092_dti;
}

void em092_register_class(void)
{
    const uint32_t *base_vt = (const uint32_t *)VT_uFestaEnemy;
    for (int i = 0; i < 2 + VT_uFestaEnemy_SLOTS; i++) s_vt[i] = base_vt[i - 2];
    s_vt[2 + SLOT_DTOR_DELETE] = (uint32_t)&em092_delete;
    s_vt[2 + SLOT_GET_DTI] = (uint32_t)&em092_get_dti;
    s_vt[2 + SLOT_ACTION] = (uint32_t)&em092_action;
    s_vt[2 + SLOT_SPAWN_SETUP] = (uint32_t)&em092_spawn_setup;
    s_vt[2 + SLOT_THINK_BLOCKED] = (uint32_t)&dah_think_blocked;
    s_vt[2 + SLOT_STATE_FRAME] = (uint32_t)&em092_frame;
    s_vt[2 + SLOT_WALK] = (uint32_t)&dah_walk_frame;
    s_vt[2 + SLOT_ACTION_START] = (uint32_t)&em092_action_start;
    s_vt[2 + SLOT_AI_COND] = (uint32_t)&em092_cond;
    em092_slots_register(&s_vt[2]);    /* the other 4U overrides (em092_slots.c) */
    dah_bgm_register();

    const uint32_t *base_dvt = (const uint32_t *)DTIVT_uEm001_00;
    for (int i = 0; i < 2 + 3; i++) s_dti_vt[i] = base_dvt[i - 2];
    s_dti_vt[2 + 2] = (uint32_t)&em092_new_instance;

    MtDTI_ctor(&g_em092_dti, "uEm092_00", DTI_uFestaEnemy, DAH_SIZE, 0, 0, 0);
    g_em092_dti.w[0] = (uint32_t)&s_dti_vt[2];
    logf("dahport: uEm092_00 DTI %x id %x size %x", (uint32_t)&g_em092_dti, g_em092_dti.w[7], DAH_SIZE);
}
