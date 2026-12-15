/* small_port.c: what GU's small-monster code needs for a ported SMALL monster (allocations.toml [[monster]] with a
 * small em_id 0x1000 | em, the first: Delex 0x1031; monsters/4u/delex/notes/plan.md "Small-only tables").
 *
 * GU code that reads a small monster by its em number (checked 2026-12-11, GU 1.4 main, C unless marked):
 *  - the resident small-monster records (resident.arc enemy\resident\em_resident_dtbase, sEnemy +0x2580: count byte
 *    +0x68, 16-byte records at +0x64 keyed by the small em byte at record +0xc): four searchers 0x68df4 (record +0
 *    by ID), 0x68e68 (record +0 by enemy, after the class's vt+0x350), 0x68f80 (record +6 by ID), 0x69008 (pointer
 *    to record +4 by ID). No record = 0 / a NULL pointer, and every caller of 0x69008 (0x5f1a0, 0x5f374, 0x5f8f8,
 *    0x60368: the small-monster spawn groups' timers) reads through it: a null access. A port has no record (4U has
 *    no such file: its em_data / code, not ported), so its em is searched as its donor's (allocations.toml
 *    donor_index -> GU's ID): hooks small_res_a..d below (G: the donor's times, not 4U's).
 *  - sSoundControl 0x4ed8b0: float pairs by em, small table 0x1769aac of 51 entries (0..50, the next GOT target
 *    0x1769c44): em 0x31 is inside, and entry 49 equals 45 of GU's small entries (the common value). Nothing to do.
 *  - 0x4f1974 (sound number offset of a small em): byte table 0x162baf9 of 49 entries (0..48, the next pc-relative
 *    target 0x162bb2a); em 0x31 reads the next table's first byte, which is 0 = no offset, as most small ems. Nothing.
 *  - every other framework compare of the em byte with the small flag (+0xb5f7) found by tools/xref.py: single-em
 *    tests or bounded switches (default = no case): nothing indexed.
 *  - the quest's small species (0x3aad08: the distinct IDs of the running emSetList, up to 6) -> arc preload
 *    0x6a0988 -> 0x15334c and the registry CRO acquire 0x4ed9c (registry index -> the donor's CRO): no em table.
 *
 * Spawning: a small port has no GU stand-in, so its emSetList records stay in the quest files and the core drops them
 * while the port cannot spawn (small_port_blocked): the arc preload (main.c em_arc_request_c) and the spawn of a set
 * record (0x5fa14(group, record): ID u16 record +4, its one call to the spawner 0x5d628; NULL / failure = return 0,
 * handled by all 7 callers as "nothing spawned", C) are skipped. Blocked = not installed (its arc missing) or, until
 * the port's behaviour exists, always: compile switch SMALL_PORT_SPAWN (off by default, phase 2 of Delex). */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "port.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

/* on since 2026-12-13 (Delex 0.5.0: its actions, pack and spit are built; the user: "build the Delex into the fight").
 * Not played yet. Take this line out to drop the set records again. */
#define SMALL_PORT_SPAWN 1

#define GU_PAIRS 0x1597ea4u                 /* registry (id, index) pairs, 137 entries */

static int small_port(uint32_t id)          /* the port monster with this small ID, -1 = none */
{
    if ((id & 0xf000u) != 0x1000u) return -1;
    return port_by_em(id & 0xffffu);
}

/* GU's ID of the port's donor (allocations.toml donor_index), 0 = none */
static uint32_t donor_id(int m)
{
    static uint16_t s_id[PORT_N + 1];
    if (!s_id[m]) {
        const uint32_t *p = (const uint32_t *)MAIN(GU_PAIRS);
        for (int i = 0; i < 137; i++)
            if (p[2 * i + 1] == port_monsters[m].donor_index) { s_id[m] = (uint16_t)p[2 * i]; break; }
        logf("mhgu-de: small port %s: resident records of its donor %x", port_monsters[m].name, s_id[m]);
    }
    return s_id[m];
}

int small_port_blocked(uint32_t id)
{
    int m = small_port(id);
    if (m < 0) return 0;
#ifdef SMALL_PORT_SPAWN
    if (port_installed(m)) return 0;
#endif
    static uint32_t s_n;
    if (++s_n <= 8) logf("mhgu-de: small port %s (id %x) does not spawn: %s", port_monsters[m].name, id,
                         port_installed(m) ? "switch SMALL_PORT_SPAWN off" : "not installed");
    return 1;
}

/* r1 = the small ID searched -> the donor's (0x68df4 entry, 0x68f9c / 0x6901c past the small test) */
static void remap_id(uint32_t *regs)
{
    int m = small_port(regs[R1] & 0xffff);
    uint32_t d;
    if (m >= 0 && (d = donor_id(m)) != 0) regs[R1] = d;
}

int small_res_a_c(uint32_t *regs) { remap_id(regs); return 0; }
int small_res_c_c(uint32_t *regs) { remap_id(regs); return 0; }
int small_res_d_c(uint32_t *regs) { remap_id(regs); return 0; }

/* 0x68f30, 0x68e68's search loop (entered for small IDs only, 0x68e7c): r1 = the em byte searched */
int small_res_b_c(uint32_t *regs)
{
    int m = small_port(0x1000u | (regs[R1] & 0xff));
    uint32_t d;
    if (m >= 0 && (d = donor_id(m)) != 0) regs[R1] = d & 0xff;
    return 0;
}

/* 0x5fa14(group, record) entry: a set record of a small port that cannot spawn spawns nothing (returns 0) */
int small_spawn_c(uint32_t *regs)
{
    if (!regs[R1] || !small_port_blocked(FIELD(uint16_t, regs[R1], 4))) return 0;
    regs[R0] = 0;
    return 1;
}
