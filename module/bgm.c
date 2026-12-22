/* bgm.c: the ported monsters' own battle themes (core; moved from Gogmazios' em089_bgm.c, plan of 2026-10-21).
 * A package registers its themes from its class registration (port_bgm_register, port.h).
 *
 * Files (tools/snd_bgm.py, all ADDITIONAL to the game's): Opus streams (loose) and the monster's own STQR in its arc
 * (its sequences = allocations.toml bgm_ids). GU loads its own bgm_bt from loc/arc/quest.arc (a loose bgm_bt.stqr is
 * never read: Gogmazios test 2), so bgm_stqr_c below points the lookups of our ids at the monster's STQR.
 *
 * GU picks a quest boss's battle theme in 0x4e60d4(ctl, entry, u8 *has_theme, u32 *id) (callers 0x4de1bc,
 * 0x4e4524, 0x4e567c, 0x4e5b00 in sSoundControl): entry = {u16 em descriptor (low byte = em type), ..., u16 unit
 * key @+6}; a switch on em types 12..88 sets the id (Kushala 24 -> bgm_em024_Daola), em > 88 falls to the map
 * theme. The id is a sequence id of bgm_bt.stqr. Hooks at its four calls (same registers as its entry; the selector
 * is skipped, the caller's next instruction runs): a registered monster (the unit found by the key has one of its em
 * types, or the entry says one, or it says one of its stand-ins while one of its quests runs) -> *has = 1, *id = phase
 * 1 or 2 by its phase getter. Not at the selector itself: the Forge plugin FFXIVGenU hooks it, checks 0x4ec bytes of
 * it and copies its first two words unrelocated (issue #57); a plugin's hook there runs for every other monster.
 * Before all of them: 4U's frenzy / Apex music (frenzy.c frenzy_bgm: by the monsters' pose byte, as 4U's scan), its
 * sequences in the frenzy package's own STQR; GU's per-frame re-selection (0x4e51c8's tail) switches to it and back. */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "port.h"
#include "frenzy.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define UNIT_MGR_PTR    0x1851fe0u  /* read by 0x4e6104 (GOT 0x1838bc0), passed to 0x5cf90 */
#define UNIT_EM_TYPE    0xb5f4u     /* u8 em type of a monster unit (sSoundControl 0x4ed904 reads it) */

typedef void *(*unit_by_key_t)(void *mgr, uint32_t key);   /* unit whose rec+0x1b6 == key */
#define unit_by_key FN(unit_by_key_t, 0x5cf90)
typedef void *(*file_res_t)(void *unused, uint32_t file_id);   /* loaded resource by file ID (our file_id hook) */
#define fileResource FN(file_res_t, 0x152960)

#define BGM_MAX 6
static struct {
    const struct port_bgm *b;
    uint32_t miss, last, n_theme, n_stqr, n_play;     /* log budgets, per registration */
    uint32_t id3;                                     /* port_bgm_third: optional third sequence (0 = none) */
    int (*phase3)(void *unit);
} s_bgm[BGM_MAX];
static uint32_t s_count;

void port_bgm_register(const struct port_bgm *b)
{
    for (uint32_t i = 0; i < s_count; i++) if (s_bgm[i].b == b) return;
    if (s_count >= BGM_MAX) { logf("mhgu-de: bgm: no room for %s", b->name); return; }
    s_bgm[s_count++].b = b;
}

void port_bgm_third(const struct port_bgm *b, uint32_t id, int (*phase3)(void *unit))
{
    for (uint32_t i = 0; i < s_count; i++)
        if (s_bgm[i].b == b) { s_bgm[i].id3 = id; s_bgm[i].phase3 = phase3; return; }
}

static int has_type(const uint8_t *types, uint32_t n, uint32_t t)
{
    for (uint32_t i = 0; i < n; i++) if (types[i] && types[i] == t) return 1;
    return 0;
}

/* A map with its own battle theme (allocations.toml [[map]] bgm_ids; the maintainer, 2026-11-29: the map's theme for
 * every monster without one of its own, as 4U's stages). GU gives such a monster its stage's theme (0x4e63c4, C:
 * stage 1..15 / 17 / > 27 -> the stage number, 16 -> 0x11, 19 -> 8, 20 -> 0xe, 22..24 -> stage + 100, 0 / 18 / 21 /
 * 25..27 -> none). On the alias that is the host stage's: GU's selector runs first (a plugin's hook on it too), and
 * only its host-stage answer becomes the map's sequence, served from the map's STQR by bgm_stqr_c. A host with no
 * theme (18, 21: 0x4e61a4 returns without writing *has / *id, C) gets the map's sequence where GU answered nothing:
 * the battle was silent there (Oroshi Kirin on Tower Summit, 2026-12-19). An arena host (9 / 10 / 15) answers its
 * arena themes before that switch: not handled.
 * Tower Summit also takes it from the Tigrex family's own theme: 4U's selector 0x30e16c first tests the stage (0x30e190:
 * 7 = Tower Summit, 11, 12) and gives em 11 / 12 / 80 / 121 (Tigrex, Brute, Molten, Apex: 0x30e1b8, 0x30e2dc, 0x30e304)
 * the stage's theme there, their own (0x30e414) on every other stage (C; issue #100). */
#define EM_TIGREX           0x20u   /* GU em type of all four */
#define TOWER_SUMMIT_FOLDER 34      /* maps/4u/tower_summit/package.toml folder */
#define T_STQR 0x167dbbffu          /* rSoundStreamRequest */
typedef void (*theme_select_t)(void *ctl, const uint16_t *entry, uint8_t *has, uint32_t *id);
#define themeSelect FN(theme_select_t, 0x4e60d4)

static uint32_t gu_stage_theme(uint32_t stage)
{
    if (stage == 16) return 0x11;
    if (stage == 19) return 8;
    if (stage == 20) return 0xe;
    if (stage >= 22 && stage <= 24) return stage + 100;
    if (stage == 0 || stage == 18 || stage == 21 || (stage >= 25 && stage <= 27)) return 0;
    return stage;
}

static int map_theme(uint32_t *regs)
{
    static uint32_t s_n;
    const struct port_stage *s = port_running_alias();
    if (!s || !s->bgm_id) return 0;
    uint8_t *has = (uint8_t *)regs[R2];
    uint32_t *id = (uint32_t *)regs[R3];
    uint8_t had = *has;
    *has = 0;                                   /* tells "GU answered nothing" (0x4e61a4) apart */
    themeSelect((void *)regs[R0], (const uint16_t *)regs[R1], has, id);
    uint32_t host = gu_stage_theme(s->from), gu = *has ? *id : 0;
    int tigrex = s->folder == TOWER_SUMMIT_FOLDER && (*(const uint16_t *)regs[R1] & 0xff) == EM_TIGREX;
    if (tigrex || (host ? *has && gu == host : !*has)) {
        int loaded = port_resource(s->bgm_stqr, T_STQR) != 0;
        if (loaded) {
            *has = 1;
            *id = s->bgm_id;
        }
        if (++s_n <= 20)
            logf("port: %s bgm theme %x -> %x (entry em %x)%s", s->name, gu, loaded ? *id : gu,
                 *(const uint16_t *)regs[R1], loaded ? "" : ": its STQR not loaded, GU theme kept");
    }
    if (!*has) *has = had;
    return 1;                                   /* the selector ran here: the caller's call is skipped */
}

static int select_theme(uint32_t *regs)
{
    const uint16_t *e = (const uint16_t *)regs[R1];
    if (!e || !regs[R2] || !regs[R3]) return 0;
    void *fs;
    uint32_t fid = frenzy_bgm(&fs);
    if (fid) {                                  /* 4U's frenzy / Apex music wins over every theme (frenzy.c) */
        *(uint8_t *)regs[R2] = 1;
        *(uint32_t *)regs[R3] = fid;
        return 1;
    }
    uint32_t type = e[0] & 0xff;
    void *mgr = *(void **)MAIN(UNIT_MGR_PTR);
    void *mon = mgr ? unit_by_key(mgr, e[3]) : 0;
    uint32_t mtype = mon ? FIELD(uint8_t, mon, UNIT_EM_TYPE) : 0x100;
    for (uint32_t i = 0; i < s_count; i++) {
        const struct port_bgm *b = s_bgm[i].b;
        int ours = mon && has_type(b->em_types, sizeof b->em_types, mtype);
        if (!ours && !has_type(b->em_types, sizeof b->em_types, type) &&
            !(has_type(b->standins, sizeof b->standins, type) && b->quest())) continue;
        uint32_t id = (s_bgm[i].id3 && s_bgm[i].phase3(ours ? mon : 0)) ? s_bgm[i].id3
                      : b->phase2(ours ? mon : 0) ? b->ids[1] : b->ids[0];
        if (!fileResource(0, b->stqr_file)) {     /* our STQR not loaded: keep GU's choice instead of silence */
            if (++s_bgm[i].miss <= 5) logf("%s: %s bgm stqr %x not loaded, GU theme kept", b->port, b->name, b->stqr_file);
            return 0;
        }
        *(uint8_t *)regs[R2] = 1;
        *(uint32_t *)regs[R3] = id;
        if (id != s_bgm[i].last && ++s_bgm[i].n_theme <= 20) {
            s_bgm[i].last = id;
            logf("%s: %s bgm theme %x (entry em %x key %u, unit %s)", b->port, b->name, id, e[0], e[3],
                 ours ? b->name : "none");
        }
        return 1;
    }
    return map_theme(regs);
}

int bgm_select_a_c(uint32_t *regs) { return select_theme(regs); }   /* 0x4de1bc */
int bgm_select_b_c(uint32_t *regs) { return select_theme(regs); }   /* 0x4e4524 */
int bgm_select_c_c(uint32_t *regs) { return select_theme(regs); }   /* 0x4e567c */
int bgm_select_d_c(uint32_t *regs) { return select_theme(regs); }   /* 0x4e5b00 */

/* 0xb6d72c(stqr, id) -> 140-B sequence entry or 0: rSoundStreamRequest "get sequence by id" (u16 table +0xb4, else
 * a scan of +0x68 entries at +0x6c). 52 callers: sSoundControl 0x4e1f54..0x4ebc10 and the stream player
 * 0xbe7e28..0xc03a4c, which re-resolve (stqr, id) every time and then read only entry fields (+8, +32, +0x88 the
 * pre-resolved stream object). Our ids exist only in the monster's STQR, so for them the lookup is pointed at it
 * (r0 replaced, the original body runs); the returned entry carries our own stream objects. Gogmazios test 2:
 * without this the id did not resolve in GU's bgm_bt (loaded from loc/arc/quest.arc) and the battle stayed silent. */
int bgm_stqr_c(uint32_t *regs)
{
    void *fs = frenzy_bgm_stqr(regs[R1]);
    if (fs) {
        regs[R0] = (uint32_t)(uintptr_t)fs;
        return 0;
    }
    for (uint32_t i = 0; i < s_count; i++) {
        const struct port_bgm *b = s_bgm[i].b;
        if (regs[R1] != b->ids[0] && regs[R1] != b->ids[1] && (!s_bgm[i].id3 || regs[R1] != s_bgm[i].id3)) continue;
        void *res = fileResource(0, b->stqr_file);
        if (++s_bgm[i].n_stqr <= 12)
            logf("%s: %s bgm stqr lookup id %x stqr %x -> %x%s", b->port, b->name, regs[R1], regs[R0],
                 (uint32_t)(uintptr_t)res, res ? "" : " (NOT LOADED: no entry)");
        if (res) regs[R0] = (uint32_t)(uintptr_t)res;
        return 0;
    }
    for (int k = 0; k < PORT_STAGE_N; k++) {          /* a map's own battle theme (map_theme) */
        const struct port_stage *s = &port_stages[k];
        if (!s->bgm_id || regs[R1] != s->bgm_id) continue;
        static uint32_t s_n;
        void *res = port_resource(s->bgm_stqr, T_STQR);
        if (++s_n <= 12)
            logf("port: %s bgm stqr lookup id %x -> %x%s", s->name, regs[R1], (uint32_t)(uintptr_t)res,
                 res ? "" : " (NOT LOADED: no entry)");
        if (res) regs[R0] = (uint32_t)(uintptr_t)res;
        return 0;
    }
    return 0;
}

/* 0x4e34a4(ctl, r1 channel, r2 kind, r3 STQR slot 0..4 = ctl+0x1a80+4*slot, sp0 sequence id, sp4 follow-up id,
 * sp8 force): sSoundControl "play stream request". GU's spotted loop (kind 2, com 0x15 bgm_Find_loop, sp4 = the unit
 * key; 0x4e51c8 states 2 / 3 / 6, C) becomes 4U's for a frenzy / Apex monster (frenzy_find_loop; sp0 is the caller's
 * stack word, so the request and the channel's playing id both carry ours, and GU's repeat finds it playing). Then log
 * only (while a registered monster's quest runs, or a frenzy / Apex monster lives; bounded): which area / jingle /
 * battle sequences GU asks for (slot, id) and whether the slot holds an STQR at all. */
enum { SP0 = 8 };
#define KIND_FIND 2
#define GU_FIND_LOOP 0x15
int bgm_play_c(uint32_t *regs)
{
    static uint32_t s_frz_n, s_map_n, s_key;
    uint32_t find = regs[R2] == KIND_FIND && regs[SP0] == GU_FIND_LOOP ? frenzy_find_loop(regs[SP0 + 1] & 0xffff) : 0;
    if (find) regs[SP0] = find;
    const char *port = frenzy_monster() ? "frenzy" : 0;
    uint32_t *n = &s_frz_n;
    if (!port && port_running_alias()) {        /* ported maps too: no notice sting heard on Everwood (report, 2026-12-18) */
        port = "map";
        n = &s_map_n;
    }
    uint32_t key = regs[R1] | regs[R2] << 4 | regs[R3] << 8 | regs[SP0] << 12;
    for (uint32_t i = 0; i < s_count; i++)
        if (s_bgm[i].n_play < 60 && s_bgm[i].b->quest()) {
            port = s_bgm[i].b->port;
            n = &s_bgm[i].n_play;
            break;
        }
    if (!port || *n >= 60 || key == s_key) return 0;   /* GU repeats a request every frame while it waits */
    s_key = key;
    uint32_t slot = regs[R3];
    void *stqr = slot <= 4 ? *(void **)(uintptr_t)(regs[R0] + 0x1a80 + 4 * slot) : 0;
    ++*n;
    logf("%s: bgm play ch %u kind %u slot %u id %x next %x force %u stqr %x", port, regs[R1], regs[R2], slot,
         regs[SP0], regs[SP0 + 1] & 0xffff, regs[SP0 + 2], (uint32_t)(uintptr_t)stqr);
    return 0;
}
