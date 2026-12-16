/* uEms049_00 (Delex = 4U uEm062, a small monster): class shell (notes/plan.md). Built into the core since phase 2
 * (allocations.toml [[monster]] delex, registry 171), but never spawned: module/small_port.c drops its set records until
 * its behaviour exists (switch SMALL_PORT_SPAWN).
 *
 * Why this shape (C, GU 1.4 main, 2026-12-11): GU's small monsters are classes uEmsNNN_00 (names 0x15529c8..), each
 * made by the same static DTI setup as the large ones, MtDTI ctor 0x7aedcc(dti, name, parent = DTI_uFestaEnemy
 * (0x18533f8, set at 0x4f16c), size 0xcad0, ...) (0x4fc74 for uEms001_00): no small-monster base class between them
 * and uFestaEnemy, and several registry indexes share one class (the DTI table 0x1731e2c holds the same DTI at indexes
 * 79 / 80 / 81 / 85). So a new small monster is a uFestaEnemy class like a large port (Dah'ren's em092.c pattern); the
 * small part is its ID (0x1000 | em), which the factory 0x4ebcc / setup 0x6fb14 store (+0xb5f7 small flag).
 *
 * Phase 4 (2026-12-11): the action dispatch (GU slot 125 = 4U slot 44, ems049_act.c) and the AI think block (slot
 * 253); most 4U handlers are not ported yet (they end at once), so this class must not be spawned in a quest yet.
 * Size: GU's own small classes are 0xcad0 (DTI ctor 0x4fc4c); ours adds the 4U W block (ems049.h, Dah'ren's way). */
#include "game.h"
#include "util.h"
#include "ems049.h"

void ems049_slots_register(uint32_t *vt);
void ems049_home_set(void *self);         /* ems049_slots.c */

MtDTI g_ems049_dti;                               /* referenced by the registry class table once it is a [[monster]] */
static uint32_t s_dti_vt[2 + 3];                  /* 2 header words + 3 slots; address point = &s_dti_vt[2] */
static uint32_t s_vt[2 + VT_uFestaEnemy_SLOTS];   /* copy of uFestaEnemy's object vtable with our overrides */

static void *ems049_ctor(void *self)
{
    uFestaEnemy_ctor(self);
    FIELD(uint32_t, self, 0) = (uint32_t)&s_vt[2];
    FIELD(uint32_t, self, EN_WORK) = FIELD(uint32_t, self, EN_RECORD) + 96;
    dlx_fields_init(self);
    dlx_pack_member_add(self);   /* the port's own pack (ems049_pack.c) walks its members, not GU's enemy slots */
    ems049_home_set(self);   /* 4U ctor 0x876e70: the position W+0x198 -> own block +0x20 (6/41 swims back to it) */
    return self;
}

/* 1 when the object is of this class (its vtable is ours) */
int ems049_is(void *self)
{
    return self && FIELD(uint32_t, self, 0) == (uint32_t)&s_vt[2];
}

/* DTI slot 2 */
static void *ems049_new_instance(MtDTI *dti)
{
    (void)dti;
    void *a = get_allocator(&g_ems049_dti);
    void *(*alloc)(void *, uint32_t, uint32_t, uint32_t) = (*(void ***)a)[0x20 / 4];
    void *mem = alloc(a, EMS049_SIZE, 16, g_ems049_dti.w[7]);
    logf("delex: uEms049_00 new_instance -> %x", (uint32_t)mem);
    return mem ? ems049_ctor(mem) : 0;
}

/* object slot 1: deleting destructor (base dtor, then the class allocator's release; Dah'ren's em092_delete) */
static void ems049_delete(void *self)
{
    dlx_pack_member_del(self);
    dlx_fx_forget(self);         /* its sand effects stop being moved (ems049_fx.c) */
    uFestaEnemy_dtor(self);
    void *a = get_allocator(&g_ems049_dti);
    void (*release)(void *, void *) = (*(void ***)a)[0x34 / 4];
    release(a, self);
}

/* object slot 125 = 4U slot 44: run the current action, per frame */
static void ems049_action(void *self)
{
    FIELD(uint32_t, self, F_FRAMES)++;
    ems049_act_run(self);
}

static MtDTI *ems049_get_dti(void *self)
{
    (void)self;
    return &g_ems049_dti;
}

void ems049_register_class(void)
{
    const uint32_t *base_vt = (const uint32_t *)VT_uFestaEnemy;
    for (int i = 0; i < 2 + VT_uFestaEnemy_SLOTS; i++) s_vt[i] = base_vt[i - 2];
    s_vt[2 + SLOT_DTOR_DELETE] = (uint32_t)&ems049_delete;
    s_vt[2 + SLOT_GET_DTI] = (uint32_t)&ems049_get_dti;
    s_vt[2 + SLOT_ACTION] = (uint32_t)&ems049_action;
    s_vt[2 + SLOT_THINK_BLOCKED] = (uint32_t)&dlx_think_blocked;
    ems049_slots_register(&s_vt[2]);    /* 4U slots 39 / 40 (ems049_slots.c) */

    const uint32_t *base_dvt = (const uint32_t *)DTIVT_uEm001_00;
    for (int i = 0; i < 2 + 3; i++) s_dti_vt[i] = base_dvt[i - 2];
    s_dti_vt[2 + 2] = (uint32_t)&ems049_new_instance;

    MtDTI_ctor(&g_ems049_dti, "uEms049_00", DTI_uFestaEnemy, EMS049_SIZE, 0, 0, 0);
    g_ems049_dti.w[0] = (uint32_t)&s_dti_vt[2];
    logf("delex: uEms049_00 DTI %x id %x size %x", (uint32_t)&g_ems049_dti, g_ems049_dti.w[7], EMS049_SIZE);
}
