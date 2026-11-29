/* frenzy.c: 4U's frenzy on GU monsters (notes/frenzy-apex.md: the 4U state, cycle and effects with addresses). Generic
 * core code; the per-species numbers come from the 4U inputs (tools/frenzy4u.py -> out/frenzy_data.h). A monster gets
 * a state only from s_quests (a quest's frenzy state for a GU ID), so every hook below is a no-op for every other
 * monster and GU quests stay as they are. Marks: C = read in code / data, S = strong, G = guess.
 *
 * State: our own side table s_frz keyed by the enemy object (made at its first update in such a quest, freed by GU's
 * base destructor 0xc9d98), fields as 4U's W+0x53a.. (debug names in notes/frenzy-apex.md).
 *
 * Cycle (4U, C): arming per frame 0x93f51c (timer table A / B or the HP rule) -> pending; the AI's next pick starts the
 * frenzy action (4U 0x945e60 asks 0x94b848: pending, able to act, in combat, a hunter in range); hits feed the overcome
 * counter (0x930518 type 0x10 -> 0x93732c); at the threshold after the 60-s window the overcome reaction (0x937664);
 * cooldown 60 s, then table B. Decay: -1 per 900 f after 600 f without a hit (0x947558).
 *
 * GU sites (all C as read unless marked):
 *  - frenzy_frame 0xadb3c (uEnemy update, every frame, every machine): timers, arming and the overcome request on the
 *    machine that controls the monster (EN_CONTROLLED), the material animations on every machine.
 *  - frenzy_pick 0x85a10 (the AI selector's setAction of an EMC pick, controller only: module/nextact.c): a pending
 *    frenzy swaps the pick for the start action. GU keeps no "in combat" field we know (4U W+0x34c) nor 4U's hunter
 *    range test 0x91f8bc in this path, so an attack pick (category 7) stands for both (G).
 *  - frenzy_act 0xa5cb0 (0xa5c40 before its slot-125 call, every machine): our two actions, which no GU class has:
 *    the start (1, ACT_START) plays the species' 4U start motions, the overcome (10, ACT_OVERCOME) runs the 4U topple
 *    script through GU's reaction runner 0xa134c (S: pair of 4U 0x9197c0, same script words; records with float blend
 *    as GU's own, C). MID_EXIT 0xa5cc0 skips the class's slot 125 for them. Actions reach the other machines in the
 *    action message, so both run everywhere.
 *  - frenzy_hit 0x9d818 (0x9d6f8, the per-hit part damage add: r0 = the hit's damage after the monster's rate 0x388,
 *    r5 = monster; its 5 callers are the 5 hit handlers of 0x170968): 4U's value 0.035 x damage + MV x k x Wystone
 *    bonus; with no Wystone (GU has none) the bonus is 0 (P1a, C), so the value is 0.035 x damage, at least 1 for a
 *    hunter's melee hit (handler 0x176ad0) and 2 for a hunter's shot (0x173a24), the two hunter handlers of 4U's one
 *    hunter calc 0xbe9c64 (S); the monster, Palico and other handlers count nothing (S: 4U adds it only in the hunter
 *    calc). frenzy_hit_0..4 mark the five call sites (s_sites).
 *  - frenzy_attack 0x7dc98 (attackEx after its 32-byte copy of the attack record to sp+24): FRZ_INFECT: "can infect"
 *    byte 0x13 bit 6 -> the Magalas' infecting bit 3 (P1a, C; GU's hunter side does the rest, S); FRZ_POWER: the
 *    power class (4U record byte 18 bits 2..4, moved by GU to byte 31 bits 0..2: tools/emdata4u.py, S) + 1, up to 7.
 *  - frenzy_speed_act 0x768f4 (setAction 0x76154 after its two speed recomputes: slot 218 at 0x7689c, every action
 *    start, and the one on a branch of its bookkeeping 0x755b4 at 0x75c94, which Tigrex's actions never took: Test 3
 *    had no speed log at the old site 0x75c98): FRZ_SPEED / FRZ_SPEEDPICK.
 *  - frenzy_op80 0xc9b58 (EMC op 0x80, the frenzy test GU always answers false): true while frenzied.
 *  - frenzy_rage 0xc992c (= 4U 0x93ef30, W pair; the rage timer this+0x7400 = 720 f when 0xc09ec, else 2700 f, C):
 *    3600 f while frenzied (4U's order: 720 first).
 *  - frenzy_stamina 0xbcc04 (= 4U 0x933b30, S pair): the stamina use x block +0xc (4U scales after its HP table; here
 *    before it: rounding only).
 *  - frenzy_look 0xae41c (0xae3e8, the parts frame, after its two steps: 0xae42c, whose two slot-132 calls apply the
 *    class's parts states, then 0x6f5a4, which applies the engine state this+0xb610 / 0xb614 / 0xb618 that a class sets
 *    through 0x71454; Tigrex sets 4 / 2 / 3 at 0xe2373c, so a show after slot 132 was hidden again the same frame, C:
 *    Test 2's missing red eyes): the frenzy groups, which our arcs hide in every parts state, drawn while frenzied, as
 *    4U's rows (group, 10, 1) / (group, 11, 0) (0x948378: hidden while not frenzied, and while dead or captured =
 *    0x94d7a8, whose GU pair is slot 253: the same first gate of 0xa4274 / 0x919f38, S). Tigrex's group 50 is his eye
 *    glow (58 vertices on head bone 23 around the eye, additive, constant x1.8, a magenta vein texture, C); 4U hides no
 *    other Tigrex group while frenzied. Not ported: other species' (group, 10, 0) rows (a normal group hidden while
 *    frenzied, e.g. Rathian's 9, Kut-Ku's 4).
 *  - frenzy_pack_begin / frenzy_pack 0xcb330 / 0xcb954 and frenzy_unpack_begin / frenzy_unpack 0xcc154 / 0xcc830: byte
 *    19 of the 20-byte class block of the action message (pack slot 171 -> sp+152, unpack slot 172 <- r1; bytes 16..19
 *    are free in 27 of the 29 GU classes, R2; not in Brachydios): 0x80 | frenzied | frenzied once << 1, written after
 *    the class's slot 171, read before its slot 172 (GU's unpack sets the action after it, 0xcc854).
 *  - frenzy_aura 0xa42c0 (GU 0xa4274 = 4U 0x919f38, W, past its gates: slot 253 (think blocked = 4U 0x94d7a8),
 *    0x81c6c(self, 1), slot 182; at its rage test): while frenzied, 4U's frenzy branch instead of GU's rage / tired
 *    posts (C, 4U 0x91a444..0x91a700): enraged -> MEF 1014 on the rage timer (W+0x792c = GU rec+0x5c6c), tired (0x92e998 =
 *    GU 0x816d0) -> 1015 on the tired timer (W+0x7930 = rec+0x5c70: GU's same timers, its 30 / 48-f reloads, C), else
 *    1013 on W+0x7938 (s_frz.aura), not in state class 4 (REC_STATE); each reloads with the record's interval (0x390f9c
 *    returns the MEF record's +0x14, C) and clears the other two timers. The records are our arc's PEL u list 2 ids
 *    + AURA_PEL (tools/frenzy_arc.py). Before all of it 4U tests the pose byte W+0x790d (s_frz.pose, 0x91a18c, C):
 *    2, 3, 7 or 8 -> MEF 1018 alone on the 1013 timer, no other post, frenzied or not. MID_EXIT 0xa440c (its pop).
 *    Not ported: 4U's per-species exceptions to the state-4 test (ems 22, 23, 42..44, 92, 93, 107, 108, 113, 120 in
 *    given actions: none of the filled rows), 0x390f9c's gate on its motion-effect byte +0x11 (G: GU's this+0xb7d2 /
 *    0xb7d3 per-class rage / tired post bytes).
 *  - frenzy_dtor 0xc9d98 (uFestaEnemy dtor): the entry freed.
 *  - the enemy arc path (stage_alias.c's hook on 0x15339c, kind 48): in a quest whose s_quests row names a GU-native
 *    boss, its arc request opens our copy enemy\emNNN_15.arc (variant nibble 15, unused by GU and the mod: 0x4ecf8
 *    splits the ID into em, variant bits 8..11, small bit 12, C); the request's key keeps GU's ID (as the stage
 *    aliases), so GU's own file and GU's quests stay untouched.
 * Not ported: flags 0x2 / 0x4 / 0x200 (meanings G), 0x20 tired (no GU counterpart of 4U 0x93efb0 found: the W pair
 * 0x711e8 is a getter), 0x100 hitzone add (4U getter 0x947a34: no GU site found), the overcome SE 0xef (GU request 239,
 * S: GU's request function for the common quest bank not traced), the frenzy start sting 0x2fd110 (every class's start
 * calls it: SE 0xe7 of the quest bank and request 0x13 of the bank at its manager +0x90, for a hunter in the monster's
 * area, then W+0x790e = 1; Apex 0x14 / W+0x7af2; C: sound requests only, no screen filter), Apex. The pose byte
 * W+0x790d is ours (s_frz.pose): no GU code reads one. */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "port.h"
#include "frenzy.h"
#include "frenzy_data.h"
#include "efx.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR, SP0 };
#define STACK(regs) ((uint8_t *)&(regs)[8])   /* the hooked function's sp: the trampoline pushed 8 words */

#define REC(self)    FIELD(uint8_t *, self, EN_RECORD)
#define REC_SPEED    0x38c    /* float action speed factor [4U W+0x404] (S: the neighbours pair at the same
                                 distance, C: W+0x410 = rec+0x398). Written by slot 218 (0xc0528 = 4U 0x922d1c: the rage speed) and
                                 read only when a motion starts (setMotion 0xafda4, setMotionSpeed 0xb0870: model speed
                                 = status x rec+0x38c x rec+0x394 x rec+0x398, C) */
#define EN_RAGE_T    0x7400   /* float rage timer (0xc992c's store, C) */
#define ACT_START    0xf0     /* (1, ACT_START): our frenzy start; no GU class has category-1 numbers this high */
#define ACT_OVERCOME 0xf1     /* (10, ACT_OVERCOME): our overcome reaction */
#define GROUP_A 50            /* the frenzy overlay groups of tools/frenzy_arc.py */
#define GROUP_B 51
#define WINDOW_F   3600.0f    /* 4U 0x9482d4: 60 s, every em (C) */
#define COOLDOWN_F 3600.0f    /* 4U 0x937664: W+0x548 = 3600 f (C) */
#define RAGE_F     3600.0f    /* 4U 0x93ef30 (C) */
#define DECAY_HIT_F  600.0f   /* 4U 0x93732c / 0x947558 (C) */
#define DECAY_STEP_F 900.0f
#define THR_STEP   180        /* 4U 0x948174: + 180 per earlier overcome (C) */
#define TEST_THR   20

typedef int32_t (*questRank_t)(void *quest);
#define questRank  FN(questRank_t, 0x3a8d68)         /* (*0x188ad90): rank class, > 4 = G [4U 0x69ae70] (C) */
#define QUEST_MGR  0x188ad90u
typedef int (*statusBit_t)(void *self, uint32_t bit);
#define statusBit  FN(statusBit_t, 0xa1fc8)          /* rec+0x5e08 & bit [4U 0x936418] (C) */
typedef int (*rageShort_t)(void *self);
#define rageShort  FN(rageShort_t, 0xc09ec)          /* 0xc992c's 720-f test (vseleq, C) [4U W+0x7a34 > 0] (S) */
typedef void (*scriptRun_t)(void *self, const void *script, uint32_t mode);
#define scriptRun  FN(scriptRun_t, 0xa134c)          /* reaction script runner [4U 0x9197c0] (S) */
typedef void *(*matGet_t)(void *self, uint32_t i);
#define matGet     FN(matGet_t, 0x890adc)            /* material i < this+0xfc (C, monsters/monoblos em007_01_mat.c) */
typedef int (*animFind_t)(void *set, const char *name);
#define animFind   FN(animFind_t, 0xb0bb0c)          /* the material's animation set obj+0x74, by name (C) */
typedef int (*selfInt_t)(void *self);
#define rageOn     FN(selfInt_t, 0x8172c)            /* rec W+0x530 == 1 [4U 0x954e48] (C) */
#define tiredOn    FN(selfInt_t, 0x816d0)            /* not Apex, W+0x51c 2 / 3 [4U 0x92e998] (C) */
typedef void (*animPlay_t)(void *mat, uint32_t slot, uint32_t index);
#define animPlay   FN(animPlay_t, 0xb0cab0)          /* [4U 0x636b64] (C) */
typedef int (*atFrame_t)(void *self, float frame);
#define atFrame    FN(atFrame_t, 0xb0a30)            /* [4U 0x941dbc] (S, the ports' pair) */
typedef void (*cond0Set_t)(void *self, uint32_t v);
#define cond0Set   FN(cond0Set_t, 0xbd650)           /* rec+0x5d02 = 1, rec+0x5d00 = v [4U 0x92213c] (C, dala_parts.c) */
/* 4U's per-hit floor by the hit's source. 0x170968 dispatches a hit on a monster by the attack's kind byte +0x6d to one
 * handler per source, each calling 0x9d6f8 once (C): 2 = a monster's attack (0x7dc2c builds them, kind 2), 4 = the
 * Palico's (0x113729c, owner kind 3; 4U 0x97dd90), 1 = the hunter's (0x2b72d4) split by 0x27c6f8 on the owner (the
 * gunner bit of player+0x13cc, S: its handler shares the gunner helpers 0x1748a8 / 0x174b48 with 0x170adc's
 * 0x27b918 branch, the other one the blade helpers 0x178030..0x178660), any other kind to 0x171350. A mark just before
 * each call names the site: reading 0x9d6f8's saved lr does not work when a cheat moves the call into its own code
 * (Test 1: always 0x11f1ee8, the maintainer's "Health Regen on Hit" cave, which takes all five calls) */
static int8_t s_hit_site = -1;
static const struct { uint8_t floor; const char *what; } s_sites[] = {
    { 0, "other (0x171350)" }, { 0, "monster (0x172bf0)" }, { 2, "hunter shot (0x173a24)" },
    { 0, "palico (0x174c0c)" }, { 1, "hunter melee (0x176ad0)" },
};
#define HIT_SITE(n) int frenzy_hit_##n##_c(uint32_t *regs) { (void)regs; s_hit_site = n; return 0; }
HIT_SITE(0) HIT_SITE(1) HIT_SITE(2) HIT_SITE(3) HIT_SITE(4)

/* the frenzy state a quest gives a GU monster at spawn; filled by the frenzy quests (Phase 4) */
static const struct frenzy_quest s_quests[] = {
#ifdef TEST_FRENZY
    { 10629, 0x20, 2 },    /* test: GU hub HR 6-star "Quartz Rivalry", Tigrex (its only large monster, an intruder),
                              state 2: the first frenzy (fake sleep chain) at 5..8 min or HP < 75 % */
#endif
    /* the ports' frenzied bosses, the state byte +0xF of each 4U quest's boss spawn (C); their GU-native partners
     * wait for their em0NN_15 arcs (Phase 3): 10778 em057 2, 1024 em077 1, 10780 em005 2, 11140 em076 1, 11373 em017 1 */
    { 10778, 0x139, 2 }, { 10779, 0x139, 2 }, { 1024, 0x139, 1 },                       /* Stygian m10612 m10616 m01029 */
    { 10780, 0x105, 3 }, { 1025, 0x105, 1 }, { 10783, 0x105, 2 }, { 11451, 0x105, 1 },  /* B. Gravios m10611 m00911 m10615 m10927 */
    { 11371, 0x146, 1 },                                                                /* Shrouded m10914 */
    { 11140, 0x14c, 1 }, { 11373, 0x14c, 1 }, { 11373, 0x145, 1 },                      /* Desert Seltas m10818, both m10928 */
    { 0, 0, 0 },
};

/* the start action per species: 4U's class actions of the frenzy start, played as steps of our one action (GU arcs have
 * their motions, P1a). A step = one 4U action: its motion (setMotionEx with the row's flags), the pose byte W+0x790d
 * its action start writes (class vt47) and its motion end writes, the frenzy state writes (vt47: W+0x53a, 0x9482d4,
 * W+0x544), MEF code posts at its start and at a motion frame (4U 0x941dbc = GU atFrame 0xb0a30, S), then a wait with
 * the cond-0 visibility value (4U 0x92213c(this, v) = GU 0xbd650, S) every frame of it. `first` plays while the
 * monster was never frenzied (4U W+0x544 and +0x545 clear), `later` after that. The roar flag: the two flags 4U's roar
 * helper sets every frame (4U 0x922cd8 + 0x93c6c8 = GU 0x7fcbc + 0xc0410, C; GU uEm069_00's 1/45 1/46 do the same,
 * C). Not filled: the frenzy starts at the pick with no motion. */
struct start_step {
    uint16_t mot;
    uint8_t blend, pose, pose_end, on;
    uint16_t efx[2];            /* MEF ids posted at the step start (0: none) */
    uint16_t frame, frame_efx;  /* a MEF id posted at motion frame `frame` (0: none) */
    uint16_t wait;              /* frames after the motion end */
    uint8_t cond0;              /* 0xbd650's value during the wait (0: none) */
};
#define START_STEPS 3
struct start_row { uint16_t gu_id; uint8_t roar; uint32_t mflags; struct start_step first[START_STEPS], later[START_STEPS]; };
static const struct start_row s_start[] = {
    /* Seltas Queen: 4U 1/44 (0x308, the lead-in) then her roar 1/46 (0x5); GU 0xf93330 plays the same motions with
     * blend 8 / 10 (C); the state writes at the first as before, flags 0 and no pose (G: 4U's not read) */
    { .gu_id = 0x45, .roar = 1,
      .first = { { .mot = 0x308, .blend = 8, .on = 1 }, { .mot = 0x5, .blend = 10 } },
      .later = { { .mot = 0x308, .blend = 8, .on = 1 }, { .mot = 0x5, .blend = 10 } } },
    /* Tigrex: 4U picks the start from his EMC group 16 (0x94603c: 0x93d584(this, 16)), whose test (class condition 5,
     * 0x715bbc: W+0x544 and +0x545 clear) sends a first frenzy to 1/18 -> 1/19 -> 1/29 and every later one, and a
     * monster frenzied at spawn (W+0x544 = 1), to 1/50 (C). Every step: setMotionEx flags 0x11 and the two roar flags
     * every frame (C). 1/18 (0x7086e4(0)): pose 1 (vt47), motion 0x16 blend 4, at its end pose 2 and 300 f with
     * 0x92213c(this, 2) every frame (the fake sleep), then 1/19. 1/19 (0x708860(0)): the state writes, pose 3, motion
     * 0x15 blend 8, MEF 1016 and 1019 at its start, then 1/29. 1/29 (0x708140(1)): pose 4, the roar 0x1a blend 12 (its
     * plain roar effect at frame 132, 4U 0xc0819c, not ported). 1/50 (0x708140(3)): the state writes, pose 4, the
     * roar 0x1a blend 12, MEF 1026 at frame 132 (C). 1019 and 1026 post the same EFL (em011_009), the frenzy start
     * burst. GU uEm032_00 keeps 1/18, 1/19, 1/29 with 4U's motions but has no 1/50 (C) */
    { .gu_id = 0x20, .roar = 1, .mflags = 0x11,
      .first = { { .mot = 0x16, .blend = 4, .pose = 1, .pose_end = 2, .wait = 300, .cond0 = 2 },
                 { .mot = 0x15, .blend = 8, .pose = 3, .on = 1, .efx = { 1016, 1019 } },
                 { .mot = 0x1a, .blend = 12, .pose = 4 } },
      .later = { { .mot = 0x1a, .blend = 12, .pose = 4, .on = 1, .frame = 132, .frame_efx = 1026 } } },
};

/* the aura per species: 4U's MEF records 1013 / 1014 / 1015 (frenzied / + enraged / + tired) and the pose's 1018 have the
 * same ids in every species' MEF (4U 0x919f38 posts them by id, C), so a row holds only their intervals (record +0x14)
 * and their joint (logged; the PEL record carries it) */
#define AURA_PEL 3000         /* PEL u list 2 id = MEF id + 3000 (tools/frenzy_arc.py) */
struct aura_row { uint16_t gu_id; uint8_t joint; uint8_t iv[4]; };
static const struct aura_row s_aura[] = {
    { 0x20, 3, { 40, 20, 30, 40 } },    /* Tigrex: em011_0 -> em011_017 elements 0 / 1 / 2, 1018 em011_018 (C) */
    { 0x45, 1, { 40, 20, 30, 0 } },     /* Seltas Queen: em026_0 -> em026_002 elements 0 / 1 / 2 (C), 1018 not read */
    /* the ports (their 4U MEFs, C; the joint of 1013 / 1014; a 1015 on another joint is in its PEL record) */
    { 0x105, 3, { 40, 20, 30, 60 } },   /* Black Gravios: em040_0 in em041.arc */
    { 0x139, 3, { 40, 20, 30, 60 } },   /* Stygian Zinogre: em048_0 in em049.arc */
    { 0x143, 3, { 40, 20, 30, 40 } },   /* Tigerstripe Zamtrios em092 (1015 on joint 132) */
    { 0x144, 11, { 40, 20, 30, 40 } },  /* Tidal Najarala em093 (1015 on 12, 1018 on 13) */
    { 0x14c, 1, { 40, 20, 30, 60 } },   /* Desert Seltas em094 */
    { 0x145, 1, { 40, 20, 30, 40 } },   /* Desert Seltas Queen em095 */
    { 0x146, 1, { 40, 20, 30, 40 } },   /* Shrouded Nerscylla em096 */
    { 0x107, 4, { 40, 20, 30, 40 } },   /* Monoblos em101 (1015 and 1018 on 3) */
};

struct frz {
    void *self;
    const struct frenzy_species *sp;
    uint32_t quest;
    uint16_t id, serial;        /* serial: the last action start seen (EN_ACT_SERIAL) */
    uint8_t type;               /* 4U mVirusType, the spawn state */
    uint8_t on, pending, once;  /* mVirusMonster, mPreVirusMonster, W+0x544 */
    uint8_t times, look, step;  /* times overcome (W+0x7af3), the look shown, our actions' step */
    uint8_t chain, phase, pose; /* the start's chain (0 first, 1 later), its step's phase, 4U W+0x790d */
    float step_t;               /* the start step's wait */
    uint8_t vis_logged;         /* TEST_FRENZY: the overlay state last logged + 1 */
    uint8_t aura_logged;        /* TEST_FRENZY: the aura state last logged + 1 */
    float aura;                 /* 4U W+0x7938: the 1013 timer */
    int16_t counter, thr;       /* W+0x7af6, W+0x7af4 */
    float wait, window, cooldown, decay;   /* mVirusWaitTimer, mAntiVirusWaitTimer, mVirusChangeTimer, W+0x7af8 */
};
#define FRZ_N 16                /* the enemy manager has 10 monster slots */
static struct frz s_frz[FRZ_N];
static void *s_pack, *s_unpack; /* the monster whose action message is being packed / unpacked */
static uint32_t s_rand = 0x2545f491u;

static uint32_t rnd(void)
{
    s_rand ^= s_rand << 13;
    s_rand ^= s_rand >> 17;
    s_rand ^= s_rand << 5;
    return s_rand;
}

static uint8_t quest_state(uint32_t quest, uint16_t id)
{
    for (const struct frenzy_quest *q = s_quests; quest && q->quest; q++)
        if (q->quest == quest && q->em_id == id) return q->state;
    return 0;
}

static struct frz *find(void *self)
{
    for (int i = 0; self && i < FRZ_N; i++) if (s_frz[i].self == self) return &s_frz[i];
    return 0;
}

static struct frz *find_rec(const uint8_t *rec)
{
    for (int i = 0; rec && i < FRZ_N; i++) if (s_frz[i].self && REC(s_frz[i].self) == rec) return &s_frz[i];
    return 0;
}

static int16_t threshold(const struct frz *f)
{
    void *q = *(void **)MAIN(QUEST_MGR);
    int g = q && questRank(q) > 4;
    int16_t t = (int16_t)((g ? f->sp->thr_g : f->sp->thr) + THR_STEP * f->times);
#ifdef TEST_FRENZY
    logf("frenzy: %x test threshold %d instead of 4U's %d", f->id, TEST_THR, t);   /* the topple before the kill */
    t = TEST_THR;
#endif
    return t;
}

/* 4U 0x68e524: a tick every step_s from after_s, each with chance %, else max_s (S: the first tick at after_s) */
static float timer_of(const struct frenzy_timer *t)
{
    if (t->step_s != 0xffff)
        for (uint32_t s = t->after_s; s < t->max_s; s += t->step_s)
            if (rnd() % 100 < t->chance) return 60.0f * (float)s;
    return 60.0f * (float)t->max_s;
}

static const struct frenzy_timer *timer_b(const struct frz *f)
{
    return &frenzy_timer_b[f->type >= 2 ? f->type - 2 : 0];   /* state 1: record 0 (G: 4U's index for it not read) */
}

/* 4U 0x93f6e4 */
static void spawn(struct frz *f)
{
    f->counter = 0;
    f->decay = DECAY_STEP_F;
    f->thr = threshold(f);
    if (f->type == 1) {
        f->on = f->once = 1;
        f->window = WINDOW_F;
        f->pose = 4;                                    /* 0x93f6e4's tail: 4 if frenzied, else 0 (C) */
    } else if (f->type >= 2 && f->type <= 5) {
        f->wait = timer_of(&frenzy_timer_a[f->type - 2]);
    } else if (f->type >= 9) {
        logf("frenzy: %x state %u is an Apex state: not ported yet, no frenzy", f->id, f->type);   /* TODO Apex */
    }
    logf("frenzy: spawn %x (4U em %u) quest %u state %u: frenzied %u, timer %u f, threshold %d", f->id, f->sp->em4u,
         f->quest, f->type, f->on, (uint32_t)f->wait, f->thr);
}

static struct frz *state_of(void *self)
{
    struct frz *f = find(self);
    uint16_t id = FIELD(uint16_t, self, EN_ID);
    uint32_t quest;
    uint8_t type;
    if (f) return f;
    quest = port_quest_id();
    if (!(type = quest_state(quest, id))) return 0;
    for (int k = 0; k < FRENZY_SPECIES_N; k++) {
        if (frenzy_species[k].gu_id != id) continue;
        for (int i = 0; i < FRZ_N; i++) {
            if (s_frz[i].self) continue;
            f = &s_frz[i];
            *f = (struct frz){ .self = self, .sp = &frenzy_species[k], .quest = quest, .id = id, .type = type,
                               .serial = FIELD(uint16_t, self, EN_ACT_SERIAL) };
            spawn(f);
            return f;
        }
        logf("frenzy: %x: no free entry", id);
        return 0;
    }
    return 0;
}

/* 4U 0x94b154 plays the frenzy material animations on slot 3 (C), the last of the 4 slots GU's evaluator 0xb0ffc4
 * applies in order, so they win over a class animation on slot 0 (GU's 'Normal' autoplay goes there, 0xb0cbe0); a
 * non-looping entry holds its last frame in both games (C: GU 0xb0ffc4 clamps it), which is 4U's steady 'Virus' state */
#define MAT_SLOT 3
static void play(void *self, const char *name)
{
    uint32_t n = FIELD(uint32_t, self, 0xfc), hits = 0;
    for (uint32_t i = 0; i < n; i++) {
        void *m = matGet(self, i), *set = m ? FIELD(void *, m, 0x74) : 0;
        int k = set ? animFind(set, name) : -1;
        if (k >= 0) { animPlay(m, MAT_SLOT, (uint32_t)k); hits++; }
    }
    logf("frenzy: %x material animation %s on %u of %u materials", FIELD(uint16_t, self, EN_ID), name, hits, n);
}

/* the class action start of 4U's frenzy action (vt47: W+0x53a = 1, 0x9482d4, W+0x544 = 1) */
static void frenzy_start(struct frz *f, const char *how)
{
    f->on = f->once = 1;
    f->pending = 0;
    f->window = WINDOW_F;
    logf("frenzy: %x start (%s), threshold %d", f->id, how, f->thr);
}

/* 4U 0x937664 */
static void frenzy_overcome(struct frz *f)
{
    f->on = f->pending = 0;
    f->once = 1;
    f->pose = 0;                                        /* 0x93797c (C) */
    f->counter = 0;
    f->times++;
    f->thr = threshold(f);
    f->cooldown = COOLDOWN_F;
    f->wait = timer_of(timer_b(f));
    f->aura_logged = 0;
    logf("frenzy: %x overcome %u, next threshold %d, re-arm after %u f + %u f", f->id, f->times, f->thr,
         (uint32_t)COOLDOWN_F, (uint32_t)f->wait);
}

/* 4U 0x93732c's blocks: the sleep / roar flags (W+0x41a / 0x41b / 0x3e3 -> rec+0x3a2 / 0x3a3 / 0x36b, game.h's
 * sleepFlag pair), its reactions 10/98 and 10/104, status bits 1 / 4 / 16, the 60-s window; GU's think block (slot
 * 253: categories 11 / 14, death) stands for 4U's dead / captured / held tests (S) */
static int overcome_blocked(void *self, const struct frz *f)
{
    uint8_t *r = REC(self), cat = FIELD(uint8_t, self, EN_ACT_CAT), num = FIELD(uint8_t, self, EN_ACT_NUM);
    typedef int (*blocked_t)(void *);
    if (f->window > 0.0f || r[0x3a2] || r[0x3a3] || r[0x36b]) return 1;
    if (cat == 10 && (num == 98 || num == 104)) return 1;
    if (statusBit(self, 1) || statusBit(self, 4) || statusBit(self, 16)) return 1;
    return ((blocked_t)((*(uint32_t **)self)[SLOT_THINK_BLOCKED]))(self) != 0;
}

/* 4U 0x93868c: a weighted pick of the action's speed factor */
static float speed_pick(const int16_t (*t)[2], uint32_t n)
{
    int32_t sum = 0, r;
    /* not vectorized: clang makes this sum NEON widening adds (vaddw.s16), which MHGU Recomp's interpreter does not
     * run ("unsupported neon 3diff", Test 1 crash) */
#pragma clang loop vectorize(disable) interleave(disable)
    for (uint32_t i = 0; i < n; i++) sum += t[i][0];
    if (sum <= 0) return 1.0f;
    r = (int32_t)(rnd() % (uint32_t)sum);
    for (uint32_t i = 0; i < n; i++) if ((r -= t[i][0]) < 0) return (float)t[i][1] / 100.0f;
    return 1.0f;
}

/* setAction 0x76154 at 0x768f4, past both slot-218 recomputes that write GU's rage speed to REC_SPEED and before the
 * class's slot 125 sets the action's first motion (= 4U setAction 0x90f758..0x90f78c: the factor pick, then 0x922d1c):
 * FRZ_SPEEDPICK picks from table +0x20 for categories 2 / 4, +0x18 for 7, other categories keep 1 (G: 4U stores a
 * register it does not set on that path); FRZ_SPEED multiplies, capped by block +0x24 (2 / 4), +0x1c (7), else 10
 * (none). GU's other slot-218 calls are the spawn 0xb8f2c and the first update 0xa5900 (C). The other REC_SPEED
 * writers are class code at their own action starts (0xb0978 = 1.0 from 63 class sites, Tigrex's roar 0xe1c058 step 0,
 * C), no per-frame one; GU's own factor this+0xb724 / cap +0xb728 (on while byte +0xb720) sits inside slot 218 (C) */
int frenzy_speed_act_c(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    struct frz *f = find(self);
    float *s, v, factor = 1.0f;
    uint8_t cat;
    if (!f || !f->on || !(f->sp->flags & FRZ_SPEED)) return 0;
    s = &FIELD(float, REC(self), REC_SPEED);
    cat = FIELD(uint8_t, self, EN_ACT_CAT);
    if (f->sp->flags & FRZ_SPEEDPICK) {
        if (cat == 2 || cat == 4) factor = speed_pick(f->sp->other, f->sp->n_other);
        else if (cat == 7) factor = speed_pick(f->sp->atk, f->sp->n_atk);
    }
    v = *s * factor;
    if ((cat == 2 || cat == 4) && v > f->sp->cap_other) v = f->sp->cap_other;
    if (cat == 7 && v > f->sp->cap_atk) v = f->sp->cap_atk;
#ifdef TEST_FRENZY
    logf("frenzy: %x action %u/%u: speed %u x factor %u -> %u (/1000)", f->id, cat, FIELD(uint8_t, self, EN_ACT_NUM),
         (uint32_t)(*s * 1000.0f), (uint32_t)(factor * 1000.0f), (uint32_t)(v * 1000.0f));
#endif
    *s = v;
    return 0;
}

int frenzy_frame_c(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    struct frz *f = state_of(self);
    if (!f) return 0;
    if (f->window > 0.0f) timerDown(self, &f->window, 1.0f);
    if (f->cooldown > 0.0f) timerDown(self, &f->cooldown, 1.0f);
    if (timerDown(self, &f->decay, 1.0f)) {             /* 4U 0x947558 */
        if (f->counter > 0) f->counter--;
        f->decay = DECAY_STEP_F;
    }
    if (FIELD(uint8_t, self, EN_CONTROLLED)) {
        /* 4U 0x93f51c */
        if (!f->on && !f->pending && f->cooldown <= 0.0f && f->type >= 1 && f->type <= 5) {
            int fire;
            if (f->type == 1) fire = f->once && timerDown(self, &f->wait, 1.0f);
            else if (!f->once) {
                int32_t hp = FIELD(int32_t, REC(self), REC_HP), max = FIELD(int32_t, REC(self), REC_HP + 4);
                fire = timerDown(self, &f->wait, 1.0f) ||
                       (int64_t)hp * 100 < (int64_t)max * frenzy_timer_a[f->type - 2].hp_pct;
            } else fire = timerDown(self, &f->wait, 1.0f);
            if (fire) {
                f->pending = 1;
                logf("frenzy: %x armed (pending), hp %d / %d", f->id, FIELD(int32_t, REC(self), REC_HP),
                     FIELD(int32_t, REC(self), REC_HP + 4));
            }
        }
        if (f->on && f->counter >= f->thr &&
            !(FIELD(uint8_t, self, EN_ACT_CAT) == 10 && FIELD(uint8_t, self, EN_ACT_NUM) == ACT_OVERCOME)) {
            if (overcome_blocked(self, f)) f->counter = (int16_t)(f->thr - 1);
            else {
                logf("frenzy: %x counter %d >= %d: overcome requested", f->id, f->counter, f->thr);
                f->counter = f->thr;
                setAction(self, 10, ACT_OVERCOME, 2, 0);
            }
        }
    }
    if (f->look != f->on) {
        f->look = f->on;
        play(self, f->on ? "Normal_to_VirusLv1" : "VirusLv1_to_Normal");
    }
    return 0;
}

static const struct start_row *start_row_of(uint16_t id)
{
    for (uint32_t i = 0; i < sizeof s_start / sizeof s_start[0]; i++) if (s_start[i].gu_id == id) return &s_start[i];
    return 0;
}

/* a start step's MEF code post (4U 0x390f9c on the monster's effect object): our arc's PEL u list 2 record */
static void start_post(const struct frz *f, void *self, uint16_t mef, const char *when)
{
    void *eff = efx_self(self, AURA_PEL + mef);
    logf("frenzy: %x start effect MEF %u (PEL %u) %s -> %x%s", f->id, mef, AURA_PEL + mef, when, (uint32_t)eff,
         eff ? "" : " (no PEL record: tools/frenzy_arc.py)");
}

int frenzy_act_c(uint32_t *regs)
{
    void *self = (void *)regs[R4];
    struct frz *f = find(self);
    uint8_t cat, num;
    uint16_t serial;
    if (!f) return 0;
    cat = FIELD(uint8_t, self, EN_ACT_CAT);
    num = FIELD(uint8_t, self, EN_ACT_NUM);
    serial = FIELD(uint16_t, self, EN_ACT_SERIAL);
    if (serial != f->serial) {                          /* an action start */
        f->serial = serial;
        f->step = f->phase = 0;
        f->chain = f->once;                             /* 4U class condition 5: W+0x544 (and +0x545) clear -> first */
        if (cat == 10 && num == ACT_OVERCOME) frenzy_overcome(f);
    }
    if (cat == 1 && num == ACT_START) {
        const struct start_row *row = start_row_of(f->id);
        const struct start_step *chain, *s;
        if (!row) { VCALL0(self, SLOT_ACTION_END); return 1; }
        chain = f->chain ? row->later : row->first;
        if (row->roar) { sleepFlagA(self); sleepFlagB(self); }
        for (;;) {                                      /* phase 0: the step's start, 1: its motion, 2: its wait */
            s = &chain[f->step];
            if (f->phase == 0) {
                if (s->on) frenzy_start(f, "action");
                f->pose = s->pose;
                logf("frenzy: %x start %s chain step %u: motion %x blend %u, pose %u", f->id, f->chain ? "later" : "first",
                     f->step, s->mot, s->blend, f->pose);
                setTargetMode(self, 0);
                stopMove(self);
                setMotionEx(self, s->mot, row->mflags, (float)s->blend, 0.0f);
                for (int i = 0; i < 2; i++) if (s->efx[i]) start_post(f, self, s->efx[i], "at the step start");
                f->phase = 1;
                break;
            }
            if (f->phase == 1) {
                if (s->frame_efx && atFrame(self, (float)s->frame)) start_post(f, self, s->frame_efx, "at its frame");
                if (!isMotionEnd(self)) break;
                if (s->pose_end) f->pose = s->pose_end;
                f->step_t = (float)s->wait;
                f->phase = 2;
                if (s->wait) logf("frenzy: %x start step %u: wait %u f, pose %u", f->id, f->step, s->wait, f->pose);
            }
            if (s->cond0) cond0Set(self, s->cond0);
            if (f->step_t > 0.0f && !timerDown(self, &f->step_t, 1.0f)) break;
            if (f->step + 1 < START_STEPS && chain[f->step + 1].mot) {
                f->step++;
                f->phase = 0;
                continue;
            }
            logf("frenzy: %x start chain done, frenzied %u", f->id, f->on);
            VCALL0(self, SLOT_ACTION_END);
            break;
        }
        return 1;
    }
    if (cat == 10 && num == ACT_OVERCOME) {
        if (f->sp->overcome) scriptRun(self, f->sp->overcome, 0);
        else VCALL0(self, SLOT_ACTION_END);
        return 1;
    }
    return 0;
}

#ifdef TEST_NEXT_ACTION
int nextact_pick_c(uint32_t *regs);   /* module/nextact.c: one hook per site */
#endif

int frenzy_pick_c(uint32_t *regs)
{
    struct frz *f;
#ifdef TEST_NEXT_ACTION
    nextact_pick_c(regs);
#endif
    f = find((void *)regs[R0]);
    if (!f || !f->pending || f->on || regs[R1] != 7) return 0;
    if (start_row_of(f->id)) {
        logf("frenzy: %x pick %u/%u -> the start action (%s chain)", f->id, regs[R1], regs[R2], f->once ? "later" : "first");
        regs[R1] = 1;
        regs[R2] = ACT_START;
        return 0;
    }
    frenzy_start(f, "start row not filled: no motion");
    return 0;
}

int frenzy_hit_c(uint32_t *regs)
{
    struct frz *f = find((void *)regs[R5]);
    int32_t d = (int16_t)regs[R0], v, site = s_hit_site, floor = site >= 0 ? s_sites[site].floor : 0;
    s_hit_site = -1;
    if (!f || !f->on || d < 1) return 0;
    if (!floor) {                                      /* 4U adds the value only in the hunter's damage calc (S) */
#ifdef TEST_FRENZY
        logf("frenzy: %x hit %d from %s: not counted", f->id, d, site >= 0 ? s_sites[site].what : "no marked site");
#endif
        return 0;
    }
    v = (int32_t)(0.035f * (float)d);
    if (v < floor) v = floor;
    f->counter = (int16_t)(f->counter + v);
    f->decay = DECAY_HIT_F;
#ifdef TEST_FRENZY
    logf("frenzy: %x hit %d part %u from %s +%d -> counter %d / %d", f->id, d, regs[R4], s_sites[site].what, v,
         f->counter, f->thr);
#endif
    return 0;
}

int frenzy_attack_c(uint32_t *regs)
{
    uint8_t *sp = STACK(regs), *rec = sp + 24;          /* the record copy; sp+0x14 = the monster's record */
    struct frz *f = find_rec(*(uint8_t **)(sp + 0x14));
    if (!f || !f->on) return 0;
    if ((f->sp->flags & FRZ_INFECT) && (rec[0x13] & 0x40)) rec[0x13] |= 0x08;
    if ((f->sp->flags & FRZ_POWER) && (rec[0x1f] & 7) < 7) rec[0x1f] = (uint8_t)(rec[0x1f] + 1);
    return 0;
}

int frenzy_op80_c(uint32_t *regs)
{
    struct frz *f = find((void *)regs[R0]);
    if (!f || !f->on || *(const uint8_t *)regs[R1] != 0) return 0;
    regs[R0] = 0;
    return 1;
}

int frenzy_rage_c(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    struct frz *f = find(self);
    if (!f || !f->on || rageShort(self)) return 0;
    FIELD(float, self, EN_RAGE_T) = RAGE_F;
    return 1;
}

int frenzy_stamina_c(uint32_t *regs)
{
    struct frz *f = find((void *)regs[R0]);
    if (f && f->on && (f->sp->flags & FRZ_STAMINA))
        regs[R1] = (uint32_t)(int32_t)(int16_t)(f->sp->stamina * (float)(int32_t)regs[R1]);
    return 0;
}

int frenzy_look_c(uint32_t *regs)
{
    typedef int (*blocked_t)(void *);
    void *self = (void *)regs[R4];
    struct frz *f = find(self);
    uint32_t *w, before;
    int show;
    if (!f) return 0;
    w = &FIELD(uint32_t, self, EN_GROUP_VIS + 4 * (GROUP_A >> 5));   /* GROUP_A and GROUP_B share a word */
    before = *w;
    show = f->on && !((blocked_t)((*(uint32_t **)self)[SLOT_THINK_BLOCKED]))(self);
    if (show) *w |= 1u << (GROUP_A & 31) | 1u << (GROUP_B & 31);
#ifdef TEST_FRENZY
    if (f->vis_logged != show + 1) {
        f->vis_logged = (uint8_t)(show + 1);
        logf("frenzy: %x groups %u / %u %s (visibility word %x after GU's parts states, %x now)", f->id, GROUP_A,
             GROUP_B, show ? "shown" : "left hidden", before, *w);
    }
#else
    (void)before;
#endif
    return 0;
}

int frenzy_pack_begin_c(uint32_t *regs) { s_pack = (void *)regs[R0]; return 0; }
int frenzy_unpack_begin_c(uint32_t *regs) { s_unpack = (void *)regs[R0]; return 0; }

int frenzy_pack_c(uint32_t *regs)
{
    struct frz *f = find(s_pack);
    if (f) STACK(regs)[152 + 19] = (uint8_t)(0x80 | f->on | f->once << 1);
    return 0;
}

int frenzy_unpack_c(uint32_t *regs)
{
    struct frz *f = find(s_unpack);
    uint8_t b = ((const uint8_t *)regs[R1])[19];
    if (!f || !(b & 0x80)) return 0;
    if (f->on != (b & 1) || f->once != (b >> 1 & 1))
        logf("frenzy: %x net: frenzied %u -> %u, once %u -> %u", f->id, f->on, b & 1, f->once, b >> 1 & 1);
    f->on = b & 1;
    f->once = b >> 1 & 1;
    if (f->on) f->pending = 0;
    return 0;
}

int frenzy_aura_c(uint32_t *regs)
{
    void *self = (void *)regs[R4];
    struct frz *f = find(self);
    const struct aura_row *row = 0;
    uint8_t *rec = REC(self);
    float *t, *rage = &FIELD(float, rec, 0x5c6c), *tired = &FIELD(float, rec, 0x5c70);
    uint32_t k;
    void *eff;
    if (!f) return 0;
    for (uint32_t i = 0; i < sizeof s_aura / sizeof s_aura[0]; i++)
        if (s_aura[i].gu_id == f->id) { row = &s_aura[i]; break; }
    if (!row) return 0;
    if (f->pose == 2 || f->pose == 3 || f->pose == 7 || f->pose == 8) {   /* 4U 0x91a18c: the pose's 1018 alone */
        if (row->iv[3] && timerDown(self, &f->aura, 1.0f)) {
            eff = efx_self(self, AURA_PEL + 1018);
            f->aura = (float)row->iv[3];
#ifdef TEST_FRENZY
            if (f->aura_logged != 4) {
                f->aura_logged = 4;
                logf("frenzy: %x aura pose %u: PEL %u (4U MEF 1018) every %u f -> effect %x", f->id, f->pose,
                     AURA_PEL + 1018, row->iv[3], (uint32_t)eff);
            }
#endif
            (void)eff;
        }
        return 1;
    }
    if (!f->on) return 0;                               /* GU's own rage / tired posts */
    if (rageOn(self) == 1) { k = 1; t = rage; f->aura = 0.0f; *tired = 0.0f; }
    else if (tiredOn(self) == 1) { k = 2; t = tired; f->aura = 0.0f; *rage = 0.0f; }
    else { k = 0; t = &f->aura; *rage = *tired = 0.0f; }
    if (timerDown(self, t, 1.0f) && (k || rec[REC_STATE] != 4)) {
        eff = efx_self(self, AURA_PEL + 1013 + k);
        *t = (float)row->iv[k];
#ifdef TEST_FRENZY
        if (f->aura_logged != k + 1) {
            f->aura_logged = (uint8_t)(k + 1);
            logf("frenzy: %x aura %s: PEL %u (4U MEF %u) on joint %u every %u f -> effect %x", f->id,
                 k == 1 ? "enraged" : k == 2 ? "tired" : "frenzied", AURA_PEL + 1013 + k, 1013 + k, row->joint,
                 row->iv[k], (uint32_t)eff);
        }
#endif
        (void)eff;
    }
    return 1;
}

int frenzy_dtor_c(uint32_t *regs)
{
    struct frz *f = find((void *)regs[R0]);
    if (f) {
        logf("frenzy: %x gone (frenzied %u, overcome %u times)", f->id, f->on, f->times);
        *f = (struct frz){ 0 };
    }
    return 0;
}

void frenzy_arc_path(uint32_t *regs)
{
    static uint32_t s_quest;
    uint32_t id = regs[R3] & 0xffff, quest = port_quest_id();
    if (regs[R2] != 48 || !quest_state(quest, (uint16_t)id) || port_by_em(id) >= 0) return;
    regs[R3] = (regs[R3] & ~0xf00u) | 0xf00u;
    if (s_quest != quest) {
        s_quest = quest;
        logf("frenzy: quest %u: enemy arc %x -> variant 15", quest, id);   /* logf has no field widths */
    }
}
