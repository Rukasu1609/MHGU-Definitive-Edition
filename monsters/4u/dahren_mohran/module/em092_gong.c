/* em092_gong.c: the Great Desert's Hunting Gong, rebuilt from 4U (user decision 2026-12-10). C = read in code,
 * S = strong, G = guess. Notes: notes/plan.md "Gong", maps/4u/great_desert/notes/plan.md item 3.
 *
 * 4U (C unless marked):
 *   Prompt: SIS point kind 6 (m06a01 (0, 290, 550) w 150 h 300, m06a02 (9958, 290, 550) w 150 h 150) -> interaction
 *     kind 12 (table 0xfb8ab8) -> player interaction 0xd059d8 case 4 (0xb0f058), gated by 0xb1a9f0 = !0x6bc638 ->
 *     player action 144 -> 0xb127fc[144] = 0xb143a8 -> 0xb5b2a0(player, 1): the switch-press action of every press
 *     type (0 Dragonator ... 7): step 0 sets motion 0x20f and runs the type at once (gong 0x6bc954), step 1 waits
 *     for the motion end. 0x6bc638 (blocked): prologue quest (sQuest+0xad50 == 100): story +0xad20 >= 19 and not
 *     armed (+0xdd2b) -> blocked; otherwise blocked while struck (+0xdd2a).
 *   Strike 0x6bc954: struck, time = countdown (em092_ship.c dah_gong_strike), then 0x663474(.., hunter, 1, ..) =
 *     uShell022 kind 1 owned by the hunter, area = the hunter's area.
 *   uShell022 kind 1 (move jump table 0xc75434 entry 1 -> 0xc76304): state 0 -> 1 at once (timer +0x278 = 0, the
 *     shell timer += unit delta every frame, 0x9a95c0 at 0xc754cc). State 1, timer >= 98: hits left (+0x26d, table
 *     0x102c998[kind 1] = 1, interval 0) -> one attack 0x9ab120 (record 0x102c784 + 52: attack type 33, volume
 *     radius 40000, i.e. the whole area); then every 6 units the effect group 99 element 0 (0xc0ca90 / 0xc08628) at
 *     area 1 (26, 797, 1323) / else (9931, 791, 1323) and, once (+0x284), stage SE 55 there (0x3127f4(mgr, 55,
 *     &pos, area)).
 *   The hit (4U 0x920104 -> attack type 33 -> 0x9214b0): unless 0x93c38c (Dah'ren already in 10/138..141) and if the
 *     monster's emd word 12 has bit 0x80000 (em046: 0xc0402, set; Rathalos / Gravios / Tigrex: clear) -> pending
 *     reaction kind 24 (W+0x426). The dispatcher (4U 0x939cd8 case 24, GU 0x9a828 case 24 at 0x9aeb0, the same):
 *     flag W+0x7a3d (GU rec+0x5d2d) set -> state 0: 10/139, 4: 10/141; else 0: 10/138, 4: 10/140.
 *   Bachi (uStageGimmick type 1, model list [0xef5964][6][2] index 5 = stage\m06d\m06d-etc\m06d-bachi, created by
 *     0x6c53d4 at area 1 (-88, 470, 1409) / area 2 (9872, 463, 1409)), update 0x33b968, t += unit delta:
 *     s0 struck -> s1 (t 0); s1 t >= 90 -> s2; s2 angle -(t * 8.333) deg, t >= 6 -> s3 (sub 0); s3 per update sub
 *     0..3: -36 / -50 / -46 / -50 deg, then 0, t >= 12 -> s4; s4 -50 deg, t >= 12 -> s5; s5 -(50 - t * 0.8333) deg,
 *     t >= 60 -> s6; s6 not struck -> s0 (t reset at each change). Pose: rot (0, 0, z + angle) through 0x6d4708 with
 *     the base rotation 0x10e6378 (a shared vector, read by many functions: zero, S); when the local player's stage
 *     area is 1 on stage 6: z = the ship's roll (0x6c4064(stage, 2) -> +0x30 -> +0xce0, em092_ship.c dah_ship_roll)
 *     and the position turned with it about (x, 250): x' = cos r x - sin r (y - 250), y' = sin r x + cos r (y - 250)
 *     + 250.
 *   Re-arm after 180 s: em092_ship.c dah_gong_rearm (4U 0x6b0e0c).
 * GU:
 *   - GU removed the gong from the player side (C): press type 1 (0x2d9374 -> 0x2d9494) does nothing, GU's interaction
 *     tables know no gong kind, GU's SIS kind 6 is the st008 cannon (the map now writes kind 11 there: nothing).
 *   - Prompt + press: a kind-11 interaction record (GU's Dragonator switch kind, as em089_pile.c / stage_demolisher.c)
 *     at 4U's SIS point and size; GU's switch action 143 plays the press motion 0x7df (GU's twin 0x2d9374 of 4U's
 *     0xb5b2a0, the same function: S) and calls the Dragonator fire 0x503bb0, which stage_cannon.c's hook routes here
 *     first (dah_gong_fire). DEVIATION for the user: GU's prompt is the Dragonator switch's; 4U's press motion 0x20f
 *     and GU's 0x7df are the twin functions' motions (S, not compared by eye).
 *   - The shell: not a GU shell object; its timing, its one hit and its SE are run here. The hit is written as the
 *     pending reaction kind 24 (GU rec+0x3ae, the field the dispatcher reads, dala_react.c) at the damage update's end
 *     (dala_dmg_end hook, dah_gong_dmg_end) on the machine that controls Dah'ren, as 4U's damage function would.
 *   - SE 55: the map's own area request (maps/4u/great_desert ships 4U's area banks), GU 0x4ef334 = 4U 0x3127f4 (S,
 *     em092_act7a.c).
 *   - The ring effect (2026-12-10): 4U group 99 file 0 = table 0xef895c[99] -> effect\efl\st\m06com\m06com_000 (C),
 *     4U m06's own stage file, converted into Dah'ren's arc (build_em092_arc.py GONG_RING, PEL u record
 *     DAH_EFX_GONG_RING, world tail, all elements) and posted every 6 units at 4U's point through the live Dah'ren
 *     (dah_walk_owner) as efx_world. DEVIATION: 4U posts it from the stage side; here it rides in Dah'ren's arc
 *     (a PEL record finds its EFL only in an arc that is loaded with it; the map ships no PEL code could post), so no
 *     Dah'ren alive = no ring (the gong is only used in his quests).
 *   - Bachi: a GU uBaseModel made in code (em089_tarhunter.c pattern) from the shipped model (maps/4u/great_desert
 *     EXTRA_MODELS), posed every frame as 0x33b968. */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "port.h"
#include "efx.h"
#include "em092.h"
#include "em092_shell.h"   /* DAH_EFX_GONG_RING */

int dah_gong_strike(uint32_t countdown);             /* em092_ship.c */
uint32_t dah_gong_state(void);
void dah_gong_rearm(uint32_t countdown, uint32_t fps);
float dah_ship_roll(void);

#define GAME_PTR       0x2126764u
#define GAME_FPS       56u          /* float target fps (stage_cannon.c) */
#define GAME_DELTA     0x68u        /* float unit delta = seconds * 60, 4U's unit time base (stage_demolisher.c) */
#define QUEST          (*(uint8_t **)MAIN(0x188ad90))
#define Q_COUNTDOWN    0x1cu        /* 4U sQuest+0x803c */
#define SND_MGR_ST     (*(void **)MAIN(0x1896f5c))
#define stageSnd       FN(void (*)(void *, uint32_t, const float *, uint32_t), 0x4ef334)
#define playerArea     FN(uint32_t (*)(void), 0x4971c)
#define PL_AREA        0x1054u
#define REC_RX_KIND    0x3aeu       /* u16 pending reaction kind (GU dispatcher 0x9a828) [4U W+0x426] */
#define RX_GONG        24u

/* interaction records (stage_cannon.c / em089_pile.c) */
#define INTER_MGR      0x1889ec0u
#define rec_alloc      FN(uint8_t *(*)(void *), 0x31aa6c)
#define rec_area       FN(void (*)(void *, uint32_t), 0x3191a0)
#define rec_flag       FN(void (*)(void *, uint32_t), 0x3191d8)
#define rec_register   FN(void (*)(void *, void *, uint32_t), 0x31abac)
#define rec_free       FN(void (*)(void *, void *), 0x31aaf4)
#define KIND_SWITCH    11u

/* code-made model (em089_tarhunter.c) */
#define RES_MGR        0x2126a64u
#define UNIT_MGR       (*(void **)MAIN(0x2126f48))
#define BACHI_HASH     0xebdcc1e8u  /* crc32('stage\m06d\m06d-etc\m06d-bachi') ^ ~0 */
#define TYPE_MOD       0x58a15856u
#define MODEL_LINE     19u          /* uShellSt008 0x498c48 (GU's code-made stage model) */
#define MODEL_MASK     0x200000ull
#define resRelease     FN(void (*)(void *), 0x887660)
#define modelAlloc     FN(void *(*)(uint32_t, uint32_t), 0x88e6dc)
#define modelCtor      FN(void (*)(void *), 0x88e71c)
#define unitAdd        FN(void (*)(void *, uint32_t, void *, uint64_t), 0xc067ec)
#define VT(o, off)     ((*(uint32_t **)(o))[(off) / 4])
#define M_FLAGS        0xcu
#define M_POS          0x40u
#define M_QUAT         0x50u

#define DEG            0.017453292f

static const struct { float pos[3], r, h, bachi[3], ring[3]; } k_gong[2] = {
    {{0.0f, 290.0f, 550.0f}, 150.0f, 300.0f, {-88.0f, 470.0f, 1409.0f}, {26.0f, 797.0f, 1323.0f}},       /* area 1 */
    {{9958.0f, 290.0f, 550.0f}, 150.0f, 150.0f, {9872.0f, 463.0f, 1409.0f}, {9931.0f, 791.0f, 1323.0f}}, /* area 2 */
};

static struct {
    uint32_t run;
    uint8_t made, tries;
    uint8_t *rec[2];
    uint8_t *bachi[2];
    struct { uint8_t st, sub; float t; } m[2];
    /* uShell022 kind 1 */
    uint8_t shell, area, hits, se;
    float t, ring_t;
    uint32_t serial;            /* strike count: the hit goes to each Dah'ren once */
    uint32_t logs;
    uint32_t rings;             /* ring effects posted (log limit) */
} s_g;

static float delta(void)
{
    uint8_t *g = *(uint8_t **)MAIN(GAME_PTR);
    float d = g ? FIELD(float, g, GAME_DELTA) : 1.0f;
    return d > 0.0f && d <= 16.0f ? d : 1.0f;
}

static uint32_t fps(void)
{
    uint8_t *g = *(uint8_t **)MAIN(GAME_PTR);
    float f = g ? FIELD(float, g, GAME_FPS) : 30.0f;
    return f >= 1.0f ? (uint32_t)f : 30u;
}

static uint32_t countdown(void)
{
    uint8_t *q = QUEST;
    return q ? FIELD(uint32_t, q, Q_COUNTDOWN) : 0u;
}

/* ---- records ---- */
static void rec_make(int i)
{
    void *im = *(void **)MAIN(INTER_MGR);
    if (s_g.rec[i] || !im) return;
    uint8_t *r = rec_alloc(im);
    if (!r) { logf("dahport: gong %d: no free interaction record", i + 1); return; }
    uint32_t area = (uint32_t)i + 1u;
    FIELD(uint32_t, r, 0x60) = 4;
    rec_area(r, area);
    FIELD(uint16_t, r, 0x4e) = 0xffff;
    FIELD(uint16_t, r, 0x50) = 0xffff;
    FIELD(float, r, 0x48) = k_gong[i].h;          /* |dy| < h / 2 (0x319278) */
    rec_flag(r, 0);
    FIELD(uint8_t, r, 0x56) = 0;
    FIELD(float, r, 0x44) = k_gong[i].r;          /* horizontal radius */
    FIELD(uint32_t, r, 0x64) = KIND_SWITCH;
    FIELD(uint8_t, r, 0x58) = (uint8_t)area;
    for (int k = 0; k < 3; k++) FIELD(float, r, 4 + 4 * k) = k_gong[i].pos[k];
    rec_register(im, r, 0);
    s_g.rec[i] = r;
    logf("dahport: gong %d: interaction record (kind 11 for 4U SIS 6 / kind 12) at %d %d %d r %d h %d -> %x", i + 1,
         (int32_t)k_gong[i].pos[0], (int32_t)k_gong[i].pos[1], (int32_t)k_gong[i].pos[2], (int32_t)k_gong[i].r,
         (int32_t)k_gong[i].h, (uint32_t)r);
}

static void rec_drop(int i)
{
    void *im = *(void **)MAIN(INTER_MGR);
    uint8_t *r = s_g.rec[i];
    if (im && r && FIELD(uint32_t, r, 0x64) == KIND_SWITCH && FIELD(float, r, 4) == k_gong[i].pos[0]) rec_free(im, r);
    s_g.rec[i] = 0;
}

/* ---- bachi model ---- */
static int model_alive(uint8_t *m) { return m && (FIELD(uint32_t, m, M_FLAGS) & 7) - 1 <= 1; }

static uint8_t *bachi_make(void)
{
    void *mgr = *(void **)MAIN(RES_MGR);
    if (!mgr) return 0;
    void *(*find)(void *, uint32_t, uint32_t, uint32_t) = (void *(*)(void *, uint32_t, uint32_t, uint32_t))VT(mgr, 0x38);
    void *res = find(mgr, (uint32_t)find, BACHI_HASH, TYPE_MOD);
    if (!res) return 0;
    uint8_t *m = modelAlloc(1136, 16);
    if (!m) { resRelease(res); return 0; }
    modelCtor(m);
    unitAdd(UNIT_MGR, MODEL_LINE, m, MODEL_MASK);
    ((void (*)(void *, void *))VT(m, 0x58))(m, res);
    resRelease(res);
    FIELD(uint32_t, m, M_FLAGS) &= ~(1u << 10);
    return m;
}

static void bachi_kill(int i)
{
    if (model_alive(s_g.bachi[i])) ((void (*)(void *))VT(s_g.bachi[i], 0x40))(s_g.bachi[i]);
    s_g.bachi[i] = 0;
}

/* 0x33b968's state machine for one bachi: the swing angle in radians */
static float bachi_swing(int i, float d, uint32_t struck)
{
    __typeof__(s_g.m[0]) *m = &s_g.m[i];
    float a = 0.0f;
    switch (m->st) {
    case 0: if (struck) { m->st = 1; m->t = 0.0f; } break;
    case 1: if ((m->t += d) >= 90.0f) { m->t = 0.0f; m->st = 2; } break;
    case 2:
        m->t += d;
        a = m->t * 8.333333f * -DEG;
        if (m->t >= 6.0f) { m->t = 0.0f; m->sub = 0; m->st = 3; }
        break;
    case 3:
        m->t += d;
        if (m->sub == 0) { a = -36.0f * DEG; m->sub = 1; }
        else if (m->sub == 1) { a = -50.0f * DEG; m->sub = 2; }
        else if (m->sub == 2) { a = -46.0f * DEG; m->sub = 3; }
        else if (m->sub == 3) { a = -50.0f * DEG; m->sub = 4; }
        if (m->t >= 12.0f) { m->t = 0.0f; m->st = 4; }
        break;
    case 4:
        a = -50.0f * DEG;
        if ((m->t += d) >= 12.0f) { m->t = 0.0f; m->st = 5; }
        break;
    case 5:
        m->t += d;
        a = (50.0f - m->t * 0.8333333f) * -DEG;
        if (m->t >= 60.0f) m->st = 6;
        break;
    default: if (!struck) m->st = 0; break;
    }
    return a;
}

/* Drawn only in its own area (test 2, 2026-12-10: the area-2 bachi floated over the sand beside the area-1 ship; both
 * areas share one coordinate space, x ~0 / ~9900). 4U makes each bachi as a uStageGimmick of its area (0x6c53d4, area
 * 1 / 2, C) and draws a stage gimmick only in the local player's area (S); GU's code-made stage models follow the
 * same rule: uShellSt008 sets its model's draw bit +0xc bit 11 only while the shell itself is drawn (0x498f44..0x498f70,
 * C), which GU's shells set by the local player's area (0x7507c, C). */
#define M_DRAWN        (1u << 11)
static void bachi_draw(uint8_t *m, int i)
{
    static uint32_t s_n;
    uint32_t f = FIELD(uint32_t, m, M_FLAGS), vis = playerArea() == (uint32_t)i + 1u;
    uint32_t nf = vis ? (f | M_DRAWN) : (f & ~M_DRAWN);
    if (nf != f) {
        FIELD(uint32_t, m, M_FLAGS) = nf;
        if (++s_n <= 8) logf("dahport: gong bachi %d %s (player area %u)", i + 1, vis ? "shown" : "hidden", playerArea());
    }
}

static void bachi_pose(int i, float swing, float roll)
{
    uint8_t *m = s_g.bachi[i];
    if (!model_alive(m)) return;
    bachi_draw(m, i);
    float x = k_gong[i].bachi[0], y = k_gong[i].bachi[1], z = k_gong[i].bachi[2];
    if (roll != 0.0f) {
        float s = sinf_gu(roll), c = cosf_gu(roll), dy = y - 250.0f;
        x = c * k_gong[i].bachi[0] - s * dy;
        y = s * k_gong[i].bachi[0] + c * dy + 250.0f;
    }
    FIELD(float, m, M_POS) = x;
    FIELD(float, m, M_POS + 4) = y;
    FIELD(float, m, M_POS + 8) = z;
    FIELD(float, m, M_POS + 12) = 0.0f;
    float h = (roll + swing) * 0.5f;              /* rot (0, 0, z): quaternion about z (x, y, z, w) */
    FIELD(float, m, M_QUAT) = 0.0f;
    FIELD(float, m, M_QUAT + 4) = 0.0f;
    FIELD(float, m, M_QUAT + 8) = sinf_gu(h);
    FIELD(float, m, M_QUAT + 12) = cosf_gu(h);
    ((void (*)(void *))VT(m, 0x4c))(m);           /* GU code-made models are static: local + world every frame */
    ((void (*)(void *))VT(m, 0x50))(m);
}

/* ---- player side ---- */
static int near_gong(void *pl, float margin)
{
    float p[4];
    if (!pl || !*(void **)((uint8_t *)pl + 0x498) || !*(void **)((uint8_t *)pl + 0x494)) return -1;
    jointPos(pl, 0, p);
    for (int i = 0; i < 2; i++) {
        if (!s_g.rec[i]) continue;
        float dx = p[0] - k_gong[i].pos[0], dz = p[2] - k_gong[i].pos[2], dy = p[1] - k_gong[i].pos[1];
        float r = k_gong[i].r + margin, h = k_gong[i].h * 0.5f + margin;
        if (dx * dx + dz * dz <= r * r && dy < h && dy > -h) return i;
    }
    return -1;
}

/* 4U 0x6bc638: 1 = blocked */
static int blocked(void)
{
    uint32_t s = dah_gong_state();
    if (dah_prologue() && dah_story() >= 19 && !(s & 2)) return 1;
    return (int)(s & 1);
}

/* stage_cannon.c's 0x503b88 (kind-11 ready / prompt icon) hook: -1 = not at a gong, else 1 ready / 0 not */
int dah_gong_ready(void *hunter)
{
    if (!s_g.made || near_gong(hunter, 0.0f) < 0) return -1;
    return !blocked();
}

/* stage_cannon.c's 0x503bb0 (Dragonator fire) hook, before GU's Dragonator: 1 = the press was the gong's */
int dah_gong_fire(void *player, int local)
{
    if (!s_g.made) return 0;
    int i = near_gong(player, local ? 0.0f : 300.0f);   /* a replayed remote press: the synced position may lag */
    if (i < 0) return 0;
    if (local && blocked()) { logf("dahport: gong %d: pressed but not ready", i + 1); return 1; }
    if (!dah_gong_strike(countdown())) return 1;
    s_g.shell = 1;
    s_g.area = player ? FIELD(uint8_t, player, PL_AREA) : (uint8_t)(i + 1);
    s_g.t = 0.0f; s_g.ring_t = 0.0f;
    s_g.hits = 1;                                  /* 0x102c998[kind 1] */
    s_g.se = 0;
    s_g.rings = 0;
    s_g.serial++;
    logf("dahport: gong %d: STRUCK by %s hunter %x (area %u)", i + 1, local ? "the local" : "a remote",
         (uint32_t)player, s_g.area);
    return 1;
}

/* ---- the hit on Dah'ren (dala_react.c's dala_dmg_end hook, controller only) ---- */
static struct { void *self; uint32_t serial; } s_hit[2];

void dah_gong_dmg_end(void *self)
{
    if (!s_g.shell || s_g.hits || (FIELD(uint16_t, self, EN_ID) & 0xff) != (EM092_ID & 0xff)) return;
    if (FIELD(uint8_t, self, EN_AREA_B) != s_g.area || s_g.t >= 98.0f + 20.0f) return;   /* window 20: S */
    int k = s_hit[0].self == self ? 0 : s_hit[1].self == self ? 1 : (s_hit[0].self ? 1 : 0);
    if (s_hit[k].self == self && s_hit[k].serial == s_g.serial) return;   /* one hit per strike */
    uint8_t *rec = REC(self);
    if (FIELD(uint16_t, rec, REC_RX_KIND)) return;    /* another reaction this frame: next frame (S) */
    s_hit[k].self = self; s_hit[k].serial = s_g.serial;
    uint8_t cat = FIELD(uint8_t, self, EN_ACT_CAT), num = FIELD(uint8_t, self, EN_ACT_NUM);
    /* 0x93c38c: already in 10/138..141 -> no reaction (C); death (cat 11 / 12) left alone (G: GU's own guard) */
    if ((cat == 10 && num >= 138 && num <= 141) || cat == 11 || cat == 12) {
        logf("dahport: gong hit %x in %u/%u: no reaction (0x93c38c)", (uint32_t)self, cat, num);
        return;
    }
    FIELD(uint16_t, rec, REC_RX_KIND) = RX_GONG;
    logf("dahport: gong hit %x: reaction kind 24 (flag 0x5d2d %u state %u) from %u/%u", (uint32_t)self,
         FIELD(uint8_t, rec, 0x5d2d), FIELD(uint8_t, rec, REC_STATE), cat, num);
}

/* ---- per frame (stage_doors.c's 0x503c7c hook, every stage; cheap off the desert) ---- */
static void reset_run(uint32_t r)
{
    s_g.run = r;
    s_g.made = 0; s_g.tries = 0;
    s_g.rec[0] = s_g.rec[1] = 0;
    s_g.bachi[0] = s_g.bachi[1] = 0;
    s_g.shell = 0;
    for (int i = 0; i < 2; i++) { s_g.m[i].st = 0; s_g.m[i].t = 0.0f; s_g.m[i].sub = 0; s_hit[i].self = 0; }
}

void dah_gong_tick(void)
{
    dah_label_tick(dah_on_desert());   /* the integrity gauge says Dragonship there, Barricade again elsewhere */
    if (!dah_on_desert()) return;
    dah_ship_stage();   /* the deck walls per tilt and the ballistas on the roll (em092_ship.c, 4U 0x1d0624 / 0x33b044) */
    dah_rope_stage();   /* the faint's sink on the sand: reset once the faint kind is left (em092_rope.c) */
    dah_ropeline_tick();   /* 4U's rope line per hunter in lie / pull / climb (em092_ropeline.c, 4U 0x3281c8) */
    dah_dust_tick();       /* 4U's pl_qe dust at each hunter in the rope / deck motions (em092_dust.c) */
    dah_station_tick();    /* a rock on a deck station switches its prompt off (em092_shell020.c, 4U 0x6c297c) */
    uint32_t r = port_quest_run();
    if (r != s_g.run) reset_run(r);
    if (!s_g.made) {
        rec_make(0); rec_make(1);
        for (int i = 0; i < 2; i++) if (!s_g.bachi[i]) s_g.bachi[i] = bachi_make();
        if ((s_g.bachi[0] && s_g.bachi[1]) || ++s_g.tries >= 120) {
            s_g.made = 1;
            logf("dahport: gong ready to use: records %x %x, bachi models %x %x", (uint32_t)s_g.rec[0],
                 (uint32_t)s_g.rec[1], (uint32_t)s_g.bachi[0], (uint32_t)s_g.bachi[1]);
        }
    }
    float d = delta();
    uint32_t cd = countdown();
    dah_gong_rearm(cd, fps());
    uint32_t struck = dah_gong_state() & 1;
    float roll = playerArea() == 1 ? dah_ship_roll() : 0.0f;   /* 4U: stage area (the local player's) 1 */
    for (int i = 0; i < 2; i++) bachi_pose(i, bachi_swing(i, d, struck), roll);
    if (!s_g.shell) return;
    /* uShell022 kind 1 (0xc76304); the timer advances after the move (0xc754cc) */
    if (s_g.t >= 98.0f) {
        if (s_g.hits) { s_g.hits = 0; logf("dahport: gong shell: hit armed (area %u)", s_g.area); }
        if ((s_g.ring_t += d) >= 6.0f) {
            s_g.ring_t = 0.0f;
            const float *p = k_gong[s_g.area == 1 ? 0 : 1].ring;
            float pos[4] = {p[0], p[1], p[2], 0.0f};
            /* 0xc76408..0xc76450: effect group 99 file 0 (m06com_000, all elements, flags 0x100) at the point, no rotation:
             * PEL record DAH_EFX_GONG_RING of the live Dah'ren (its arc carries the 4U stage file) */
            void *owner = dah_walk_owner();
            void *e = owner ? efx_world(owner, DAH_EFX_GONG_RING, pos, 0) : 0;
            if (++s_g.rings <= 8)
                logf("dahport: gong shell: ring %u (m06com_000) at %d %d %d owner %x -> %x", s_g.rings,
                     (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2], (uint32_t)owner, (uint32_t)e);
            if (!s_g.se) {
                s_g.se = 1;
                if (SND_MGR_ST) stageSnd(SND_MGR_ST, 55, pos, s_g.area);
                logf("dahport: gong shell: SE 55 (dora) area %u", s_g.area);
            }
        }
    }
    s_g.t += d;
    /* the shell's life: 0xc754d0 ends it (+0xf1 = 2) at timer >= table 0x102c754[kind] (kind 1: 118.0, C), so the
     * rings come at timer ~104 / 110 / 116 */
    if (s_g.t >= 98.0f + 20.0f) s_g.shell = 0;
}

/* stage_cannon.c's 0x4ff074 (stage cleanup) hook */
void dah_gong_cleanup(void)
{
    if (!s_g.made && !s_g.rec[0] && !s_g.rec[1] && !s_g.bachi[0] && !s_g.bachi[1]) return;
    for (int i = 0; i < 2; i++) { rec_drop(i); bachi_kill(i); }
    s_g.made = 0; s_g.shell = 0;
    logf("dahport: gong: records and bachi models freed (stage cleanup)");
}
