/* MH4U monster ports: core module (subsdk1). The ported monsters are port_monsters[] (port.h).
 * Hook C functions: int name_c(uint32_t *regs) with regs = saved r0-r5, r12, lr.
 * Return 0 to run the game's function (with any changed regs), nonzero to return to its caller with regs[0]. */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "port.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

extern uint32_t reg_files[], reg_mapicon[];   /* tables.S */
extern uint8_t notes_list[];                  /* notes.c */
void notes_init(void);                        /* notes.c */
void items_init(void);                        /* items.c */
void wystone_ui_init(void);                   /* wystone_ui.c */
void itembox_init(void);                      /* itembox.c */
void resultskip_init(void);                   /* resultskip.c */
void melody_hud_init(void);                   /* melody_hud.c */
void hd_init(void);                           /* hd.c */

/* data words (GOT-like) through which every reader reaches a table: point them at our extended copies */
static void redirect(const char *what, uint32_t word, uint32_t orig, uint32_t *copy)
{
    volatile uint32_t *p = (volatile uint32_t *)MAIN(word);
    if (*p == MAIN(orig)) {
        *p = (uint32_t)copy;
        logf("mhgu-de: %s table -> %x (readback %x)", what, (uint32_t)copy, *p);
    } else {
        logf("mhgu-de: word %x holds %x, expected %x: %s table NOT relocated", MAIN(word), *p, MAIN(orig), what);
    }
}

#define GU_FILES 0x1732a68u     /* GU's registry file manifests (pointers, per index) */

/* main's base check (position-independent build: game.h g_main_base = this module's base - build.py MAIN_GAP): the
 * icon setter's first word, `push {r4-r8, lr}`, must sit at MAIN(0x56ef50); "MISMATCH" = the loader put main and
 * this module at another distance than Ryujinx (issue #2: yuzu / Eden) */
#define CHECK_SITE 0x56ef50u
#define CHECK_WORD 0xe92d41f0u

void module_init(void)
{
    uint32_t w = *(volatile uint32_t *)MAIN(CHECK_SITE);
    logf("mhgu-de: module_init, base %x, %d monster(s); main %x: %s (word %x)", (uint32_t)(uintptr_t)&module_init,
         PORT_N, MAIN_BASE, w == CHECK_WORD ? "ok" : "MISMATCH", w);
    for (int m = 0; m < PORT_N; m++) {
        /* a monster's manifest is its donor's until its data file is read (port.c load) */
#ifdef CLONE_RATHIAN
        const uint32_t *donor = ((const uint32_t **)MAIN(GU_FILES))[0];
#else
        const uint32_t *donor = ((const uint32_t **)MAIN(GU_FILES))[port_monsters[m].donor_index];
#endif
        for (int k = 0; k < 51; k++) port_manifests[m][k] = donor[k];
        if (port_monsters[m].register_class) port_monsters[m].register_class();   /* 0: a GU class runs it */
    }
    redirect("file manifest", 0x1839618, GU_FILES, reg_files);   /* ~40 readers, indexes 137.. */
    redirect("map icon size", 0x183fff0, 0x1635354, reg_mapicon); /* cUIOQuestMapIcon 0x61a994, by em number */
    notes_init();
    items_init();
    wystone_ui_init();
    itembox_init();
    resultskip_init();
    melody_hud_init();
    hd_init();
    redirect("hunter's notes", 0x183ec4c, 0x162d9f0, (uint32_t *)notes_list);   /* 6 readers, entries 123.. */
}

#ifdef TEST_SWAP
/* test builds only: every large monster of a quest becomes ported monster TEST_SWAP_PORT (registry order, 0 =
 * the first; GOG_DEFINES="TEST_SWAP TEST_SWAP_PORT=1") */
#ifndef TEST_SWAP_PORT
#define TEST_SWAP_PORT 0
#endif
static uint32_t swap_id(uint32_t id)
{
    uint32_t t = port_monsters[TEST_SWAP_PORT].em_id;
    return (id < 0x1000 && id != t) ? t : id;
}
#endif

/* A ported monster's quests name a GU stand-in boss (allocations.toml standin_id, e.g. Kushala 0x18 for Gogmazios),
 * kept out of the quest setup's per-monster tables; it is swapped to the monster at spawn prep and creation while
 * one of its quests runs (port_running_quest: quest ID [[0x188ae38]+0xd68] until the setup 0x3ade34, then the
 * running quest [[0x188ad90]+0xe0]; the spawn loader's r4 is that object). Its companions (allocations.toml
 * companion_of, e.g. a tail half) are bosses of the same quests under stand-ins of their own. A quest listed in
 * standin_alt names the alternative stand-in instead (port_standin), and its standin_id boss stays a GU monster (e.g.
 * the Zinogre next to Stygian in 4U m10612). A guest (allocations.toml guest_in) is a monster with quests of its own
 * (of the same package or of another) that is a further boss of another entry's quests under its standin_id (Desert
 * Seltas in the Desert Seltas Queen's, the same package; Tidal Najarala and Desert Seltas as intruders of Red Khezu's /
 * Purple Gypceros' quests, another package: swapped only while installed, else the quest keeps the GU stand-in, the
 * species it stands in for, or with allocations.toml guest_no_standin leaves its intruder slot out:
 * port_intruder_strip). An upgrade (allocations.toml upgrade_in) then turns the swapped ID into the upgrading entry's
 * while that entry is installed (Tidal 0x144 -> Apex Tidal 0x344 in 11453), or a GU-native parent's ID named in the
 * quest
 * (Rajang 0x17 -> Apex Rajang 0x317 in Desert Seltas' 11138). */
static const uint32_t s_upgrades[PORT_UPGRADE_COUNT][4] = PORT_UPGRADES;   /* {quest, parent ID, upgraded ID, only} */

/* the upgraded ID of id in quest qid, installed; 0 = none */
static uint32_t upgrade(uint32_t id, uint32_t qid)
{
    for (uint32_t u = 0; qid && u < PORT_UPGRADE_COUNT; u++) {
        int m = port_by_em(s_upgrades[u][2]);
        if (id == s_upgrades[u][1] && qid == s_upgrades[u][0] && m >= 0 && port_installed(m))
            return s_upgrades[u][2];
    }
    return 0;
}

/* An intruder slot there for an entry that is not installed leaves the intruder roll: allocations.toml upgrade_only
 * (the parent ID's slot is there for the upgrade alone: Apex Seregios in Black Gravios' 11430) and guest_no_standin (a
 * guest
 * of another package whose GU stand-in cannot play the quest's map: Tidal Najarala in Red Khezu's 11259, GU's Najarala
 * has no area data for the Frozen Seaway). C unless marked.
 * The quest's record [quest manager +0xa4] is GU's cQuestData object (0x39b848: an element of 0x110 bytes, set at
 * 0x3adea4), not a byte copy of questData: mEmType_1..5 (u16) at +0x64 + 14 k (the file packs each boss record into
 * 13 bytes, the object pads it to 14; 0x3aa104 reads slot k's rows at +0x69 + 14 k, its size at +0x6e + 14 k),
 * mStrayRand (the quest's chance) at +0xd6, mStrayRand_3..5 (the slots' weights) at +0xdc... GU's roll 0x3ab588 (one
 * caller, 0x3acab8, past the chance, in the objective init 0x3abc00) lists the slots whose weight is not 0; below 100
 * in total, the rest is shared out to the listed weights in proportion (0x3ab744..0x3ab8f4). So a weight of 0 takes
 * the slot out and its share goes to the others, the quest's chance kept, for both lists (the maintainer's rule: in
 * 11259 the Tetsucabra takes all of the quest's 30 %). Called from that objective init before the roll (frenzy.c
 * frenzy_subq_init); a replay writes the same values again. The slot's record stays: its stand-in's arc still loads
 * with the quest (the loader requests every boss record's, S). Online every machine rolls with its own packages. */
#define QREC_CHANCE 0xd6u
#define QREC_WEIGHT 0xdcu
#define QREC_BOSS   0x64u

static void slot_out(uint8_t *rec, uint32_t qid, uint32_t id, const char *who, const char *name)
{
    for (uint32_t s = 2; s < 5; s++)
        if (rec[QREC_WEIGHT + s - 2] && FIELD(uint16_t, rec, QREC_BOSS + 14 * s) == id) {
            rec[QREC_WEIGHT + s - 2] = 0;
            logf("mhgu-de: quest %u: intruder slot %u (%x) out: %s %s is not installed, chance %u %% kept", qid, s, id,
                 who, name, rec[QREC_CHANCE]);
        }
}

void port_intruder_strip(uint8_t *quest)
{
    uint8_t *rec = quest ? FIELD(uint8_t *, quest, 0xa4) : 0;
    uint32_t qid = quest ? FIELD(uint32_t, quest, 0xe0) : 0;
    for (uint32_t u = 0; rec && u < PORT_UPGRADE_COUNT; u++) {
        int m = port_by_em(s_upgrades[u][2]);
        if (s_upgrades[u][3] && qid == s_upgrades[u][0] && !(m >= 0 && port_installed(m)))
            slot_out(rec, qid, s_upgrades[u][1], "its upgrade", m >= 0 ? port_monsters[m].name : "?");
    }
    for (int m = 0; rec && qid && m < PORT_N; m++) {
        int k = port_guest_index(m, qid);
        if (k >= 0 && (port_monsters[m].guest_no_standin >> k & 1) && !port_installed(m))
            slot_out(rec, qid, port_monsters[m].standin_id, "the guest", port_monsters[m].name);
    }
}

static uint32_t standin_swap(uint32_t id)
{
    int k = -1, q = port_running_quest(&k);
    uint32_t qid = port_quest_id(), u;      /* any quest: a shared package's (the 4U quests') has guests and upgrades */
    for (int m = 0; qid && m < PORT_N; m++) {
        uint16_t s = q >= 0 && PORT_OWNER(m) == q ? port_standin(m, k)
                   : port_guest(m, qid) && port_installed(m) ? port_guest_standin(m, qid) : 0;   /* a guest of another
                      package not installed: its GU stand-in spawns as itself (Desert Seltas -> Seltas in 11142) */
        if (s && (id & 0xffff) == s) return (u = upgrade(port_monsters[m].em_id, qid)) ? u : port_monsters[m].em_id;
    }
    return (u = upgrade(id & 0xffff, qid)) ? u : id;   /* a GU-native parent named in a mod quest */
}

/* 0x4ebcc(id, serial, spawn data, r3): monster factory */
int em_create_c(uint32_t *regs)
{
#ifdef TEST_SWAP
    regs[R0] = swap_id(regs[R0] & 0xffff);
#endif
    regs[R0] = standin_swap(regs[R0]);
    int m = port_by_em(regs[R0] & 0xffff), t;
    if (m >= 0) {
        logf("mhgu-de: em_create %s id=%x serial=%x lr=%x", port_monsters[m].name, regs[R0], regs[R1],
             regs[LR] - MAIN_BASE);
        notes_guest_spawned(m);       /* a guest of another package met: its Notes entry may open (notes.c) */
    } else if (!(regs[R0] & 0x1000) && (t = port_tour_of(port_quest_id())) >= 0 && port_tours[t].tour) {
        /* a Harvest Tour has no target: every large monster is an intruder (GU's roll, questData +0xCC..) */
        static uint32_t s_n;
        if (++s_n <= 40) logf("mhgu-de: tour %u: intruder id=%x serial=%x lr=%x", port_quest_id(), regs[R0],
                              regs[R1], regs[LR] - MAIN_BASE);
    }
    return 0;
}

/* port_quest_run (port.h): one count per quest load. The quest loader 0x3adbcc calls the spawn prep for its bosses in
 * order, r5 = quest object + 0x1324 + 36 k for boss k (its loop: 0x3add68..0x3add78, C); a call whose k does not
 * grow starts a new load. */
#define LOADER_BOSSES 0x1324u
#define LOADER_STEP   36u
static uint32_t s_quest_run, s_load_k = ~0u;

uint32_t port_quest_run(void)
{
    return s_quest_run;
}

/* 0x68a70(quest, id): spawn prep, requests the monster's arc */
int quest_prep_c(uint32_t *regs)
{
#ifdef TEST_SWAP
    regs[R1] = swap_id(regs[R1] & 0xffff);
#endif
    if (regs[LR] - MAIN_BASE == 0x3adcf8) {   /* the quest loader's call: r4 = quest object [0x188ad90] */
        static uint32_t s_n;
        uint32_t k = (regs[R5] - regs[R4] - LOADER_BOSSES) / LOADER_STEP;
        if (k <= s_load_k) s_quest_run++;
        s_load_k = k;
        if (++s_n <= 20) logf("mhgu-de: quest_prep quest %u (obj %u) id=%x", port_quest_id(),
                              FIELD(uint32_t, regs[R4], 0xe0), regs[R1]);
    }
    regs[R1] = standin_swap(regs[R1]);
    int m = port_by_em(regs[R1] & 0xffff);
    if (m >= 0) logf("mhgu-de: quest_prep %s id=%x lr=%x", port_monsters[m].name, regs[R1], regs[LR] - MAIN_BASE);
    return 0;
}

/* 0x15334c(mgr, id): requests nativeNX/arc/enemy/em%03d_%02d.arc (kind 48). GU's callers (C, all direct): the quest
 * start state machine 0x5d74 in its state 4 (0x62e4 -> preload list 0x3b512c on [0x188ad90]+0x1b68, 0x62ec -> 0x6a0988)
 * and the running quest's boss loader 0x3a4694 (sQuest_vt7 0x39f8b8 -> 0x3a1c68 case 2, same list). State 4 is set
 * only at 0x7618, right after state 3 ran the quest setup 0x3ade34 (0x75c0, writes [[0x188ad90]+0xe0]) and cleared the
 * accepted quest (0x7608), so port_quest_id() is the running quest at every request (C; in game too: Gogmazios' 11491
 * with Dalamadur installed requested only em089, issue5 / issue11 logs, though both stand in Kushala 0x18).
 * With a stand-in, also request the arc of each installed monster it stands in for in this quest, so it is resident
 * before the spawn-prep swap (without it the swapped ID's arc came only at spawn: dtbase null, crash at 0x71284); the
 * call re-enters this hook with the monster's ID and passes through. No quest = no extra arc (Gogmazios' rule loaded
 * every stand-in's arc then; no GU caller gets there, and a GU-native parent like an Apex one is in GU quests too). */
int em_arc_request_c(uint32_t *regs)
{
#ifdef TEST_SWAP
    regs[R1] = swap_id(regs[R1] & 0xffff);
#endif
    uint32_t id = regs[R1] & 0xffff, q = port_quest_id(), lr = regs[LR] - MAIN_BASE;
    if (small_port_blocked(id)) return 1;   /* a small port that cannot spawn: no arc request (small_port.c); every
                                               caller (0x3b512c, 0x3a4694, 0x69ef6c, 0x6a0988) ignores the result */
    int m = port_by_em(id);
    if (m >= 0) logf("mhgu-de: em_arc_request %s id=%x lr=%x", port_monsters[m].name, regs[R1], lr);
#ifdef TEST_FRENZY
    else logf("mhgu-de: em_arc_request quest %u id=%x lr=%x", q, regs[R1], lr);
#endif
    if (!q) {
        static uint32_t s_n;
        if (++s_n <= 8) logf("mhgu-de: em_arc_request id=%x lr=%x with no quest: no stand-in arcs", regs[R1], lr);
        return 0;
    }
    for (m = 0; m < PORT_N; m++) {
        const struct port_monster *p = &port_monsters[m];
        uint16_t gs = port_guest(m, q) ? port_guest_standin(m, q) : 0;   /* a guest's ID there (alt_in) */
        if (!((p->standin_id && id == p->standin_id) || (p->standin_alt && id == p->standin_alt) || (gs && id == gs)) ||
            !port_installed(m)) continue;
        if (port_quest_owner(q, 0) != PORT_OWNER(m) && !gs) continue;
        FN(void (*)(uint32_t, uint32_t), 0x15334c)(regs[R0], p->em_id);
    }
    /* and the arc of the monster that upgrades this one in the quest (the request of the stand-in's re-enters here) */
    uint32_t u = upgrade(id, q);
    if (u) FN(void (*)(uint32_t, uint32_t), 0x15334c)(regs[R0], u);
    return 0;
}

/* 0x69c258(res, index): record of a per-monster array resource (count at res+0x68, 137 entries); null for a ported
 * index -> enemy+0x7628 = 0 -> crash at 0x69c1cc. The monster borrows its donor's record. */
int em_record_c(uint32_t *regs)
{
    int m = port_by_index(regs[R1]);
    if (m < 0) return 0;
#ifdef CLONE_RATHIAN
    regs[R1] = 0;
#else
    regs[R1] = port_monsters[m].donor_index;
#endif
    logf("mhgu-de: em_record index %u (count %u) -> %u", port_monsters[m].index, FIELD(uint32_t, regs[R0], 0x68),
         regs[R1]);
    return 0;
}

/* 0x3a75c8(obj, id, kind, r3): quest-end tally into the quest's 137-entry array (obj+0x110 + index*8: size,
 * hunts +0x114, captures +0x116; index = 0x50b64(id), no bound). At the end the writer 0x38da40 walks all 137
 * indexes, turns each back into an ID (0x50bdc) and adds it to the save (0x526d94 hunts, 0x526e00 captures,
 * 0x526eb0 / 0x526ef8 size records). A ported index would overflow, so each monster is counted in a save slot (an
 * unused 'dummy' registry index 105..111), which no game screen lists (large-monster list 0x162bf0c, Guild Card log
 * table) and the save editor can show: its own (allocations.toml save_index, e.g. 105 for Gogmazios), or one it
 * borrows for the quest (save = "lease": save.c save_slot_tally, whose hooks keep its numbers in the mod's store).
 * Hook 0x3a75fc, right after `bl 0x50b64`: only the index (r0) is remapped. The ID (r4) must stay the monster's:
 * the objective loop of the same function compares it with each objective's target (obj+0xf0, 0x3a7960) and marks
 * the hunt done there. Test 2026-10-20 10:24: remapping the ID at the entry tallied the kill, quest never ended.
 * r5 = obj (0x3a75d0), the quest whose entries save_slot_tally checks. */
int stats_add_c(uint32_t *regs)
{
    int m = port_by_index(regs[R0]);
    if (m < 0) return 0;
    regs[R0] = save_slot_tally(m, (uint8_t *)regs[R5]);
    /* kind = r2 at the entry, spilled to [sp+0x3c]; the caller's sp is just above the 8 saved registers */
    uint32_t kind = FIELD(uint32_t, regs, 32 + 0x3c);
    /* A companion (a Dalamadur tail half) is part of its owner's kill, not a hunt of its own: counted, its slot showed
     * in the quest result as "dummy5" with a 0.00 cm record. GU adds 1 to the entry's count right after this hook
     * (0x3a7618..0x3a7638, u16, capped at 9999), so the count is taken 1 back first and ends where it was (0 -> 0xffff
     * -> 0). The index itself stays: the rest of the tally (objectives, rewards) reads it. With 0 hunts and captures
     * the quest-end writer skips the entry, size records included (0x38da84). */
    if (port_monsters[m].owner >= 0)
        FIELD(uint16_t, (uint8_t *)regs[R5], 0x110 + 8 * regs[R0] + (kind == 1 ? 6 : 4))--;
    logf("mhgu-de: %s quest-end tally kind %u -> save slot %u%s", port_monsters[m].name, kind, regs[R0],
         port_monsters[m].owner >= 0 ? " (companion: not counted)" : port_lease(m) ? " (leased)" : "");
    /* the quest clears when its rule's objectives are done (quest+0xe8 from questData +0x1d; check 0x3a027c): a
     * one-hunt quest needs +0x1d = 0 (Tigerstripe test 2026-10-21, monsters/4u/tigerstripe_zamtrios/notes/plan.md) */
    return 0;
}

/* 0x3a7bd8, in the same tally's "hunt all large monsters" branch (objective state bit 0x1000), after its five
 * compares: a boss slot (quest+0x12d8 + 16 i: u16 ID, u8 +2 = 0 to count; filled at spawn by 0x3aa104 from the
 * questData boss record) gets kill bit i of the objective's +0xf2 when its ID is the killed one (r4). A ported
 * monster's slot holds its stand-in, never the ID it dies as, so its quest never cleared (issue #44: 10776, slot 0
 * 0x39, Stygian dies as 0x139); this counts the swapped ID too. The objective (r8) is not saved: every unfinished
 * hunt-all objective gets the bits, as GU's loop gives each of them the same ones. r5 = the quest. */
int hunt_all_slot_c(uint32_t *regs)
{
    uint8_t *quest = (uint8_t *)regs[R5];
    uint32_t killed = regs[R4] & 0xffff, bits = 0;
    for (int i = 0; i < 5; i++) {
        uint16_t s = FIELD(uint16_t, quest, 0x12d8 + 16 * i);
        if (s && s != killed && !FIELD(uint8_t, quest, 0x12da + 16 * i) && (standin_swap(s) & 0xffff) == killed)
            bits |= 1u << i;
    }
    if (!bits) return 0;
    for (int k = 0; k < 3; k++) {       /* the objectives, 12 B each: GU's loop takes this branch for these states */
        uint32_t st = FIELD(uint32_t, quest, 0xec + 12 * k);
        if ((st & 0x1040) == 0x1000 && (st & 9) != 9) FIELD(uint16_t, quest, 0xf2 + 12 * k) |= (uint16_t)bits;
    }
    logf("mhgu-de: hunt-all quest %u: %x killed, slot bits %x (its stand-in)", port_quest_id(), killed, bits);
    return 0;
}

#ifdef MOTION_GUARD
/* Test switch MOTION_GUARD (issue #45 diagnosis). 0x88f4a8, in the material update loop 0x88f45c: r4 = the model,
 * r5 = its material [r4+0xf8][i] whose animation set +0x74 is not 0. The evaluator 0xb0ea4c (the material's vt+0x20,
 * tools/mrl_anim.py) reads each of 4 slots (+0x50 + 8 k: u16 index, bit 15 = off) as [[set+0x10] + 4 + 4 * index]
 * ({count, entry*[count]}) with no check. A slot past the count or on a null entry is logged once per set and index
 * and the material is not evaluated (MID_EXIT 0x88f4d4: the loop's next one) instead of the bad read. */
int motion_guard_c(uint32_t *regs)
{
    static uint32_t s_seen[32][2], s_n;
    uint8_t *c = (uint8_t *)regs[R5], *set = FIELD(uint8_t *, c, 0x74), *tab = FIELD(uint8_t *, set, 0x10);
    uint32_t n = tab ? FIELD(uint32_t, tab, 0) : 0;
    for (uint32_t k = 0; k < 4; k++) {
        uint32_t w = FIELD(uint32_t, c, 0x50 + 8 * k), idx = w & 0xffff, i;
        if (w & 0x8000 || (idx < n && FIELD(uint32_t, tab, 4 + 4 * idx))) continue;
        for (i = 0; i < s_n && (s_seen[i][0] != (uint32_t)(uintptr_t)set || s_seen[i][1] != idx); i++) ;
        if (i == s_n && s_n < 32) {
            s_seen[s_n][0] = (uint32_t)(uintptr_t)set, s_seen[s_n][1] = idx, s_n++;
            logf("mhgu-de: motion guard: model %x (vt main+%x) material %x slot %u: animation %u of %u: not evaluated",
                 regs[R4], FIELD(uint32_t, regs[R4], 0) - MAIN_BASE, regs[R5], k, idx, n);
        }
        return 1;
    }
    return 0;
}
#endif

/* 0x55bda4(mgr, id) -> monsterName GMD entry, = 0x50b64(id) (entry k = registry index k). Entry 137 already
 * starts the GMD's second list (Rathian), so a ported index reads its name_entry (an unused 'dummy' entry that
 * items.c renames in the loaded GMD), and a save slot leased for a quest its lessee's (the quest result names the
 * size record by the slot's ID, save.c). Replacement hook (build.py REPLACE_HOOKS). */
typedef int (*em_index_t)(uint32_t id);
#define em_index FN(em_index_t, 0x50b64)
int name_index_c(uint32_t *regs)
{
    int idx = em_index(regs[R1] & 0xffff), m = idx >= 0 ? port_by_index((uint32_t)idx) : -1;
    if (m < 0 && idx >= 0) m = save_lessee_of_index((uint32_t)idx);
    regs[R0] = (uint32_t)(m >= 0 ? (int)port_monsters[m].name_entry : idx);
    return 1;
}

/* stats_hunted (0x3a3930) and save_hunts (0x523104) moved to save.c with the other save readers */

/* 0x687b0(mgr) caches the enemy resident tables (file IDs 0xde1a..0xde1f) in mgr+0x257c..0x2590 (C); hook 0x6880c,
 * r0 = em_size_scale_data (file 0xde1e): count +0x64, element k = 0x51904(res, k) = {+4 u32 registry index, +8 f32
 * base size (cm), +12 / +16 / +20 mini / silver / gold ratio, +24, +28}, read by the index of an ID (0x67310: size
 * and crown of a size %, 0x672bc). A ported monster's size record is filed under its save slot (stats_add), whose
 * GU element (a dummy) is all zero: the quest result showed a wrong size (user 2026-10-26). The slot's element =
 * the donor's with the 4U base size and crowns (package.toml [size]). 0x67310: mini if size % <= mini x 100, gold
 * if >= gold x 100, silver if >= silver x 100, so zeros would make every size gold: a monster without crowns in 4U
 * gets thresholds out of reach. A slot leased for a quest (save.c) shows its lessee's (size_slot_dress). */
typedef uint8_t *(*size_elem_t)(void *res, uint32_t k);
#define size_elem FN(size_elem_t, 0x51904)
#define ENEMY_MGR 0x1851fe0u    /* the manager 0x687b0 caches the resident tables in (boot, 0xb6f0): size data +0x2584 */
#define SLOT_FIRST 105u
static void *s_size_res;                 /* the size data the slots' as-built values were taken from */
static uint32_t s_size_built[7][6];      /* +8..+28 of the elements of slots 105..111 as built (owners' data in) */

static uint8_t *size_find(void *res, uint32_t index)   /* the (last) element of registry index `index`, 0 = none */
{
    uint8_t *found = 0;
    for (uint32_t k = 0, n = FIELD(uint32_t, res, 0x64); k < n; k++) {
        uint8_t *e = size_elem(res, k);
        if (FIELD(uint32_t, e, 4) == index) found = e;
    }
    return found;
}

static void size_set(uint8_t *slot, const uint8_t *donor, const struct port_monster *p)
{
    if (donor)
        for (uint32_t o = 12; o < 32; o += 4) FIELD(float, slot, o) = FIELD(float, donor, o);
    FIELD(float, slot, 8) = p->size[0];
    FIELD(float, slot, 12) = p->size[1];
    FIELD(float, slot, 16) = p->size[1] > 0.0f ? p->size[2] : 100.0f;
    FIELD(float, slot, 20) = p->size[1] > 0.0f ? p->size[3] : 100.0f;
}

int size_data_c(uint32_t *regs)
{
    static uint32_t s_n;
    void *res = (void *)regs[R0];
    if (!res) return 0;
    for (int m = 0; m < PORT_N; m++) {
        const struct port_monster *p = &port_monsters[m];
        if (p->owner >= 0 || p->size[0] <= 0.0f || port_lease(m)) continue;   /* a lessee has no slot of its own */
        uint8_t *slot = size_find(res, p->save_index), *donor = size_find(res, p->donor_index);
        if (!slot) continue;
        size_set(slot, donor, p);
        if (++s_n <= 8)
            logf("mhgu-de: %s size record: slot %u = base %d cm, crowns %d / %d / %d %%", p->name, p->save_index,
                 (int)p->size[0], (int)(p->size[1] * 100.0f), (int)(p->size[2] * 100.0f), (int)(p->size[3] * 100.0f));
    }
    s_size_res = res;
    for (uint32_t k = 0; k < 7; k++) {
        uint8_t *e = size_find(res, SLOT_FIRST + k);
        for (uint32_t w = 0; w < 6; w++) s_size_built[k][w] = e ? FIELD(uint32_t, e, 8 + 4 * w) : 0;
    }
    return 0;
}

/* save.c: slot `slot`'s size record shows lessee m's size data (m < 0: as built). Only on the size data the as-built
 * values came from, read again from its manager (a reload would have run size_data first). */
void size_slot_dress(uint32_t slot, int m)
{
    uint8_t *mgr = *(uint8_t **)MAIN(ENEMY_MGR), *e;
    void *res = mgr ? FIELD(void *, mgr, 0x2584) : 0;
    if (!res || res != s_size_res || slot < SLOT_FIRST || slot >= SLOT_FIRST + 7 || !(e = size_find(res, slot)))
        return;
    if (m < 0) {
        for (uint32_t w = 0; w < 6; w++) FIELD(uint32_t, e, 8 + 4 * w) = s_size_built[slot - SLOT_FIRST][w];
        return;
    }
    const struct port_monster *p = &port_monsters[m];
    if (p->size[0] > 0.0f) size_set(e, size_find(res, p->donor_index), p);
    else FIELD(float, e, 8) = -1.0f;     /* no size data: a negative base shows no size (0x67310) */
}
