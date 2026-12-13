/* hd.c: the HD texture switch. The HD pack (tools/hdtex.py pack, its own mod folder) ships upscaled copies of our arcs
 * as <path>_hd.arc and of the HD icon atlases as mhgu_de\<atlas>_hd.tex; they are used only while an HD texture mod is
 * installed, so removing either one brings back the normal files, with no rebuild.
 *
 * HD texture mod: Monkbreh's HD Textures upscales the starter armour's and the weapons' albedo 2x. At the first use
 * the table of contents (ARC\0, u16 version, u16 count, u32 0, then 0x50-byte entries {char path[64], u32 type, u32
 * packed size, u32 unpacked size | flags << 29, u32 offset}) of four reference arcs is read: a reference texture
 * bigger than GU's means an HD mod (any other that upscales those textures counts too; an HD UI alone does not).
 *
 * Hook hd_arc @0x152a7c, in GU's arc request 0x1529a8(mgr, kind, p1, p2, owner), before its sResource vt[0x30](mgr,
 * rArchive, path, 2) with r2 = path. 0x15339c builds the path from the String "arc\" (a language kind prepends
 * "eng\"), so a path is the file's under nativeNX/ without ".arc": arc\enemy\em089_00 = nativeNX/arc/enemy/
 * em089_00.arc. The request is kept by (kind, p1, p2, owner), not by path (as stage_alias.c's folder rewrite), so only
 * the file read changes. The builder's five other callers load quest arcs only. */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "hd.h"

enum { R0, R1, R2 };

typedef struct { void *h; } fs_file;
typedef uint32_t (*fs_entry_type_t)(uint32_t *type, const char *path);
typedef uint32_t (*fs_open_t)(fs_file *out, const char *path, int mode);
typedef uint32_t (*fs_read_t)(uint32_t *out, fs_file f, int64_t offset, void *buf, uint32_t size);
typedef void (*fs_close_t)(fs_file f);
#define fs_entry_type FN(fs_entry_type_t, 0x13f049c)   /* nn::fs::GetEntryType (type 1 = file) */
#define fs_open FN(fs_open_t, 0x13f04b4)               /* nn::fs::OpenFile (mode 1 = read) */
#define fs_read FN(fs_read_t, 0x13f0448)               /* nn::fs::ReadFile(size_t *, handle, offset, buf, size) */
#define fs_close FN(fs_close_t, 0x13f046c)             /* nn::fs::CloseFile */

#define TOC_MAX 32u                 /* the references' entry counts are below it */
#define PATH_MAX_GU 64u             /* cResource path field */

/* GU's unpacked size of each reference texture (its arc's table of contents); Monkbreh's: 0x15c34 / 0x2b238 */
static const struct { const char *file, *entry; uint32_t gu; } s_ref[] = {
    { "app:/nativeNX/arc/player/com/m/001/body.arc", "player\\mod\\m\\pl001\\m_body001_BM", 0x5e34 },
    { "app:/nativeNX/arc/player/com/f/001/body.arc", "player\\mod\\f\\pl001\\f_body001_BM", 0x5e34 },
    { "app:/nativeNX/arc/weapon/w00/001.arc", "weapon\\w00\\two001\\two001_BM", 0xb438 },
    { "app:/nativeNX/arc/weapon/w03/001.arc", "weapon\\w03\\lan001\\lan001_BM", 0xb438 },
};
#define NREF (sizeof s_ref / sizeof s_ref[0])

static uint8_t s_state;             /* 0 not checked, 1 off, 2 on */
static uint8_t s_toc[0xC + 0x50 * TOC_MAX];

static char *put(char *p, const char *s) { while (*s) *p++ = *s++; *p = 0; return p; }

static int same(const char *a, const char *b)
{
    while (*a && *a == *b) a++, b++;
    return *a == *b;
}

/* 1: the reference's texture is bigger than GU's; 0: GU's size, or no such file / entry */
static int ref_upscaled(uint32_t k)
{
    fs_file f;
    uint32_t got = 0;
    if (fs_open(&f, s_ref[k].file, 1)) return 0;
    int ok = !fs_read(&got, f, 0, s_toc, sizeof s_toc) && got >= 0xC && FIELD(uint32_t, s_toc, 0) == 0x00435241u;
    fs_close(f);
    if (!ok) return 0;
    uint32_t n = FIELD(uint16_t, s_toc, 6);
    if (n > (got - 0xC) / 0x50) n = (got - 0xC) / 0x50;
    for (uint32_t i = 0; i < n; i++) {
        uint8_t *e = s_toc + 0xC + 0x50 * i;
        e[63] = 0;
        if (same((const char *)e, s_ref[k].entry)) return (FIELD(uint32_t, e, 0x48) & 0x1fffffffu) > s_ref[k].gu;
    }
    return 0;
}

int hd_on(void)
{
    if (!s_state) {
        uint32_t up = 0;
        for (uint32_t k = 0; k < NREF; k++) up += (uint32_t)ref_upscaled(k);
        s_state = up ? 2 : 1;
        logf("mhgu-de: hd %s (HD texture references upscaled: %u of %u)", up ? "on" : "off", up, (uint32_t)NREF);
    }
    return s_state == 2;
}

int hd_file(const char *path)
{
    uint32_t type = 0;
    return !fs_entry_type(&type, path) && type == 1;
}

int hd_arc_c(uint32_t *regs)
{
    static char s_buf[8][PATH_MAX_GU];
    static uint32_t s_next;
    const char *path = (const char *)(uintptr_t)regs[R2];
    if (!path || !hd_on()) return 0;
    char file[96], *p = put(file, "app:/nativeNX/");
    uint32_t n = 0;
    for (; path[n] && n + 3 < PATH_MAX_GU; n++) *p++ = path[n] == '\\' ? '/' : path[n];
    if (path[n]) return 0;          /* no room for "_hd" in GU's path field */
    put(p, "_hd.arc");
    if (!hd_file(file)) return 0;
    char *b = s_buf[s_next++ & 7];  /* a few in flight: sResource copies the path into its resource */
    put(put(b, path), "_hd");
    regs[R2] = (uint32_t)(uintptr_t)b;
    logf("mhgu-de: hd arc %s", b);
    return 0;
}
