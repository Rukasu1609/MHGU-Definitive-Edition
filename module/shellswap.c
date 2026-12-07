/* shellswap.c: a port's own copies of GU shell families, swapped into GU's shell request for its posts only.
 * C = read in code, S = strong.
 *
 * GU caches a shell family's def per shell id for every monster (0x48c388), so a port's changed def under GU's path
 * would reach GU's own monster too. The shell request 0x48c4f0 takes the def from that cache [mgr + 0x1c + 4 * id]
 * at 0x48c5e8 and hands it to the new shell (0x4a1c84, its one caller 0x48c62c) (C): for a marked request the cache
 * holds the port's copy (found by file ID) for that one read and gets GU's back at the request's exit 0x48c54c, which
 * every path takes. A request is marked by its owner's class hooks (shellswap_mark: Desert Seltas / Queen, whose
 * copies are for some posts only) or here at the request's start 0x48c4f8 (r1 = the request: +0x4 shell id, +0xc
 * owner) when the owner's port takes every post of that id (struct shellswap any). The owner is looked up among the
 * 10 monster slots before its ID is read (requests also come from hunters and stage objects).
 * Users: Desert Seltas / Queen (monsters/desert_seltas/module/seltas_shots.c, its copies by tools/shots_seltas.py),
 * G-rank Crimson Fatalis (monsters/g_crimson_fatalis/module/em013_06_alias.c: GU Crimson's fireball families with the
 * clods hidden), Purple Gypceros (monsters/purple_gypceros/module/em009_01_shots.c: every request of Gypceros' families
 * 118..123 he owns, his shots' children included), Red Khezu (monsters/red_khezu/module/em003_01_shots.c: the
 * family-101 posts of his 7/65 and 7/86 only), Azure Rathalos (monsters/azure_rathalos/module/em002_01.c: every
 * request of Rathalos' families 87 / 93 he owns, his copies with the kinds GU posts for variant 1), Pink Rathian
 * (monsters/pink_rathian/module/em001_01.c: every request of Rathian's family 90 she owns, her copy with Gold's kinds
 * 3..5 / 38..40), Apex Deviljho (monsters/apex/module/apex_shells.c: every request of Deviljho's stomp family 213 he
 * owns, his copy with the Apex kinds 1 / 2). Multiplayer: every
 * machine runs GU's handlers and posts its own shells; the swap is local and lasts one call. Log: "mhgu-de: shell
 * swap". */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "port.h"
#include "shellswap.h"
#ifdef TEST_FRENZY
#include "alloc.h"
#include "frenzy.h"     /* HI_ENTRY */
#endif

enum { R0, R1, R2, R3, R4, R5, R12, LR };

static const struct shellswap *const s_ports[] = { &em076_01_shellswap, &em069_01_shellswap, &em013_06_shellswap,
                                                   &em009_01_shellswap, &em003_01_shellswap, &em002_01_shellswap,
                                                   &em001_01_shellswap, &em043_03_shellswap };
#define NPORTS (sizeof s_ports / sizeof s_ports[0])
#define MAX_LOG 60u

typedef void *(*file_res_t)(void *unused, uint32_t file_id);
#define fileResource FN(file_res_t, 0x152960)
#define ENEMY_MGR 0x1851fe0u            /* the enemy manager (module/main.c) */
typedef uint8_t *(*enemy_at_t)(void *mgr, uint32_t k);
#define enemyAt FN(enemy_at_t, 0x5ceb4) /* the k-th of the 10 monster slots, or 0 */

static void *s_mark;            /* the unit whose next shell request takes its copy */
static uint32_t *s_slot, s_saved;
#ifdef TEST_FRENZY
/* test builds: Apex Rajang's rock requests (rows 170 / 174, apex_shells.c apex_rock_event): how far each one gets */
static uint32_t s_rock, s_rock_n;   /* 1 = request seen, 2 = past GU's checks to the def read, 3 = shell made */
#endif

static const struct shellswap *port_of(void *owner)
{
    if (!owner) return 0;
    for (uint32_t i = 0; i < NPORTS; i++)
        if (FIELD(uint16_t, owner, EN_ID) == s_ports[i]->em) return s_ports[i];
    return 0;
}

static void note(const struct shellswap *p, const char *what, uint32_t id, uint32_t fid)
{
    static uint32_t s_n[NPORTS], s_quest;     /* a budget per port: one port's shots never mute another's */
    if (port_quest_id() != s_quest) { s_quest = port_quest_id(); for (uint32_t i = 0; i < NPORTS; i++) s_n[i] = 0; }
    uint32_t i = 0;
    while (i < NPORTS - 1 && s_ports[i] != p) i++;
    if (s_n[i]++ < MAX_LOG)
        logf("mhgu-de: shell swap %s%s: GU shell 0x%x%s (file 0x%x)", p->tag, what, id,
             fid ? " with its own family" : " (no copy)", fid);
}

void shellswap_mark(void *owner) { s_mark = owner; }

static int is_monster(void *p)
{
    void *mgr = *(void **)MAIN(ENEMY_MGR);
    for (uint32_t k = 0; mgr && k < 10; k++) if ((void *)enemyAt(mgr, k) == p) return 1;
    return 0;
}

int shellswap_any_c(uint32_t *regs)         /* 0x48c4f8, the request's start after its entry (r1 = the request) */
{
    uint8_t *req = (uint8_t *)regs[R1];
    if (!req) return 0;
    void *owner = FIELD(void *, req, 0xc);
    if (!owner || !is_monster(owner)) return 0;
#ifdef TEST_FRENZY
    uint32_t row = FIELD(uint32_t, req, 0x4);
    if (FIELD(uint16_t, owner, EN_ID) == APEX_RAJANG_EM_ID && (row == 170 || row == 174) && s_rock_n < 20) {
        s_rock = 1;
        s_rock_n++;
        logf("apex: rajang rock request row %u kind %u", row, FIELD(uint32_t, req, 0x8));
    }
#endif
    const struct shellswap *p = port_of(owner);
    if (p && p->any && p->any(FIELD(uint32_t, req, 0x4))) s_mark = owner;
    return 0;
}

int shellswap_req_c(uint32_t *regs)         /* 0x48c5e4, before the cache read: r1 = shell id, r4 = the manager */
{
#ifdef TEST_FRENZY
    if (s_rock) {
        s_rock = 2;
        logf("apex: rajang rock row %u: GU's cached def %x (0: no shell), file 0x89fd loaded at %x", regs[R1],
             FIELD(uint32_t, (void *)(uintptr_t)regs[R4], 0x1c + 4 * regs[R1]), (uint32_t)fileResource(0, 0x89fd));
    }
#endif
    void *owner = s_mark;
    if (!owner) return 0;
    s_mark = 0;
    const struct shellswap *p = port_of(owner);
    if (!p) return 0;
    uint32_t id = regs[R1], fid = p->fid(id);
    if (!fid) { note(p, "", id, 0); return 0; }
    void *def = fileResource(0, fid);
    if (!def) { note(p, " (copy not loaded)", id, 0); return 0; }
    s_slot = (uint32_t *)(uintptr_t)(regs[R4] + 0x1c + 4 * id);
    s_saved = *s_slot;
    *s_slot = (uint32_t)(uintptr_t)def;
    note(p, "", id, fid);
    return 0;
}

#ifdef TEST_FRENZY
HI_ENTRY(shellswap_made)                    /* 0x48c684, the request's success path: r8 = the new shell */
{
    (void)regs;
    if (s_rock) {
        s_rock = 3;
        logf("apex: rajang rock shell made %x", hi[2]);
    }
    return 0;
}
#endif

int shellswap_end_c(uint32_t *regs)         /* 0x48c54c, the request's exit (every path) */
{
#ifdef TEST_FRENZY
    if (s_rock && s_rock != 3)
        logf("apex: rajang rock request ended without a shell (%s)", s_rock == 1
             ? "refused before the def read: owner state, 144 shells live or the param class" : "no def or setup refused");
    s_rock = 0;
#endif
    if (s_mark) {   /* a marked request that never reached the def read (GU 0x48c4f0 exits first when the
                     * owner is dead, 144 shells live (mgr + 0x6d8c), or the param class is not the row's) */
        static uint32_t s_n;
        uint32_t live = 0, *slots = (uint32_t *)(uintptr_t)(regs[R4] + 0x6d8c);
        for (uint32_t k = 0; k < 0x90; k++)
            if (slots[k] && (FIELD(uint32_t, (void *)(uintptr_t)slots[k], 0xc) & 7) - 1 < 2) live++;
        const struct shellswap *p = port_of(s_mark);
        if (++s_n <= 30) logf("mhgu-de: shell swap %s: marked request refused by GU before its def read (%u shells live)",
                              p ? p->tag : "?", live);
    }
    if (s_slot) { *s_slot = s_saved; s_slot = 0; }
    s_mark = 0;
    return 0;
}
