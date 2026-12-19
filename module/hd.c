/* hd.c: the HD texture switch. The HD pack (tools/hdtex.py pack, its own mod folder) ships our upscaled textures as
 * loose files <texture path>_hd[N].tex listed in mhgu_de\hd_files.lst, whole copies <path>_hd.arc of the arcs whose
 * effect lists or animations change too (rescaled for the bigger textures), and the HD icon atlases as
 * mhgu_de\<atlas>_hd.tex; they are used only while an HD texture mod is installed, so removing either one brings back
 * the normal files, with no rebuild.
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

#define RES_MGR 0x2126a64           /* sResource (behind GOT 0x1839450) */
#define ARC_FILTER 0x2124da0        /* rArchive's entry filter: object, function, adjust (C++ member pointer) */
#define MGR_RENAME 0x13040          /* sResource +0x13040 / +0x13044: file name callback and its argument */
#define RES_REFS 0x48               /* cResource reference count */
#define RES_FLAGS 0x50              /* bit 4: the load failed */
typedef void *(*res_get_t)(void *mgr, void *dti, const char *path, uint32_t mode);
typedef void (*res_release_t)(void *res);
#define res_release FN(res_release_t, 0x887660)   /* sResource vt[0x3c](mgr, res) */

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

static int same_n(const char *a, const char *b, uint32_t n)
{
    for (uint32_t i = 0; i < n; i++)
        if (a[i] != b[i]) return 0;
    return 1;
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

/* Per-file HD textures. rArchive's load (vt[11], 0xb39f58) asks an entry filter about every table-of-contents entry
 * before it loads any (0xb3a374: blx to the member pointer in ARC_FILTER, r0 = object, r1 = the arc's path, r2 = the
 * entry's DTI, r3 = the entry; 0 skips the entry). GU never sets it (no writer of the three words). sResource keys a
 * resource by (path, DTI) and an arc reuses a resident one instead of reading its own copy (vt[0x34] 0xbca65c, the
 * async queue 0xbca058; C), so the filter loads a listed texture loose first, under the entry's own path: the file
 * name callback at sResource +0x13040 (0xbcb200, "%s\\%s.%s" of root, path and extension; GU only clears it) turns
 * <path>.tex into <path>_hd[N].tex for that load. N: the 4U maps' overlays reuse GU's texture names, each map with its
 * own picture (hdtex.py pack). Our reference is dropped once the arc holds its own (or four arcs later), so memory
 * and lifetime stay the arc's.
 *
 * hd_files.lst, little-endian: "HDF1", u32 arcs, u32 files; per arc (sorted by hash) {u32 hash of its path, u32
 * first file, u32 files}; per file {u32 hash of its path, u32 type, u32 N}; hashes FNV-1a 32 (hdtex.py fnv). */
#define LIST_ARCS 4096u
#define LIST_FILES 8192u
#define HELD_MAX 512u

typedef struct { uint32_t hash, first, n; } hd_arc_rec;
typedef struct { uint32_t hash, type, n; } hd_file_rec;
static hd_arc_rec s_arcs[LIST_ARCS];
static hd_file_rec s_files[LIST_FILES];
static uint32_t s_narcs;
static uint8_t s_list;              /* 0 not read, 1 none, 2 read */
static struct { void *res; uint32_t age; } s_held[HELD_MAX];
static uint32_t s_nheld;
static const char *s_arc;           /* the arc being filtered: its path and its path's hash */
static uint32_t s_arc_hash;
static const hd_arc_rec *s_cur;
static char s_want[PATH_MAX_GU + 1];
static uint32_t s_want_n;

static uint32_t fnv(const char *p, uint32_t max)
{
    uint32_t h = 2166136261u;
    for (uint32_t i = 0; i < max && p[i]; i++) h = (h ^ (uint8_t)p[i]) * 16777619u;
    return h;
}

static int read_list(void)
{
    static const char name[] = "app:/nativeNX/mhgu_de/hd_files.lst";
    fs_file f;
    uint32_t got = 0, h[3], nf;
    if (fs_open(&f, name, 1)) {
        logf("mhgu-de: hd: no %s (HD pack not installed, or an older one)", name);
        return 0;
    }
    int ok = !fs_read(&got, f, 0, h, sizeof h) && got == sizeof h && h[0] == 0x31464448u;
    if (ok) {
        s_narcs = h[1], nf = h[2];
        ok = s_narcs <= LIST_ARCS && nf <= LIST_FILES &&
             !fs_read(&got, f, 12, s_arcs, s_narcs * 12) && got == s_narcs * 12 &&
             !fs_read(&got, f, 12 + s_narcs * 12, s_files, nf * 12) && got == nf * 12;
        for (uint32_t i = 0; ok && i < s_narcs; i++) ok = s_arcs[i].first + s_arcs[i].n <= nf;
    }
    fs_close(f);
    logf(ok ? "mhgu-de: hd: %s: %u arcs, %u files" : "mhgu-de: hd: %s is damaged or too big (%u arcs, %u files)",
         name, s_narcs, nf);
    if (!ok) s_narcs = 0;
    return ok;
}

/* sResource's file name callback while our load runs: "<root>\<path>.<ext>" -> "<root>\<path>_hd[N].<ext>" for that
 * path only (another thread's load passes unchanged) */
static void hd_rename(char *buf, void *n)
{
    uint32_t len = 0, dot = 0;
    for (; buf[len] && len < 500; len++)
        if (buf[len] == '.') dot = len;
    if (dot < s_want_n || !same_n(buf + dot - s_want_n, s_want, s_want_n)) return;
    char suf[6] = { '_', 'h', 'd', 0, 0, 0 };
    uint32_t k = (uint32_t)(uintptr_t)n, ns = 3;
    if (k > 1) suf[ns++] = (char)('0' + k);
    for (uint32_t i = len + 1; i-- > dot;) buf[i + ns] = buf[i];
    for (uint32_t i = 0; i < ns; i++) buf[dot + i] = suf[i];
}

/* a new arc: drop our references the arcs now hold too (refcount 2 and up), or that are four arcs old */
static void release_held(void)
{
    uint32_t k = 0;
    for (uint32_t i = 0; i < s_nheld; i++) {
        uint8_t *r = s_held[i].res;
        if (FIELD(uint32_t, r, RES_REFS) >= 2 || ++s_held[i].age >= 4) res_release(r);
        else s_held[k++] = s_held[i];
    }
    s_nheld = k;
}

static void load_file(void *dti, const uint8_t *e, uint32_t n)
{
    void *mgr = *(void **)MAIN(RES_MGR);
    uint32_t *cb = &FIELD(uint32_t, mgr, MGR_RENAME);
    if (cb[0] || s_nheld == HELD_MAX) {
        static uint8_t s_said;
        if (!s_said++) logf("mhgu-de: hd: %s, HD textures skipped", cb[0] ? "file name callback in use" : "too many");
        return;
    }
    for (s_want_n = 0; s_want_n < PATH_MAX_GU && e[s_want_n]; s_want_n++) s_want[s_want_n] = (char)e[s_want_n];
    s_want[s_want_n] = 0;
    cb[1] = n;
    cb[0] = (uint32_t)(uintptr_t)hd_rename;
    uint8_t *r = (*(res_get_t **)mgr)[0x30 / 4](mgr, dti, s_want, 1);
    cb[0] = 0;
    cb[1] = 0;
    if (!r) return;
    if (FIELD(uint32_t, r, RES_FLAGS) & 0x10) logf("mhgu-de: hd: %s_hd load failed", s_want);
    s_held[s_nheld].res = r, s_held[s_nheld++].age = 0;
}

/* rArchive's entry filter (ARC_FILTER), for every entry of every arc: a listed texture is loaded first, HD */
static uint32_t hd_filter(void *self, const char *arc, void *dti, const uint8_t *e)
{
    (void)self;
    if (!hd_on()) return 1;
    if (!s_list) s_list = read_list() ? 2 : 1;
    if (s_list != 2 || !arc || !dti || !e) return 1;
    uint32_t h = fnv(arc, PATH_MAX_GU);
    if (arc != s_arc || h != s_arc_hash) {
        s_arc = arc, s_arc_hash = h, s_cur = 0;
        release_held();
        for (uint32_t lo = 0, hi = s_narcs; lo < hi;) {
            uint32_t m = (lo + hi) / 2;
            if (s_arcs[m].hash == h) { s_cur = &s_arcs[m]; break; }
            if (s_arcs[m].hash < h) lo = m + 1; else hi = m;
        }
    }
    if (!s_cur) return 1;
    uint32_t ph = fnv((const char *)e, PATH_MAX_GU), ty = FIELD(uint32_t, e, 0x40);
    for (uint32_t i = s_cur->first; i < s_cur->first + s_cur->n; i++)
        if (s_files[i].hash == ph && s_files[i].type == ty) {
            load_file(dti, e, s_files[i].n);
            break;
        }
    return 1;
}

void hd_init(void)
{
    volatile uint32_t *f = (volatile uint32_t *)MAIN(ARC_FILTER);
    if (f[0] || f[1] || f[2]) {
        logf("mhgu-de: hd: arc entry filter already set (%x %x %x): per-file HD textures off", f[0], f[1], f[2]);
        return;
    }
    f[2] = 0;                           /* adjust 0: a plain function, this = the object */
    f[1] = (uint32_t)(uintptr_t)hd_filter;
    f[0] = (uint32_t)(uintptr_t)s_arcs; /* any non-zero object: the filter runs only with one */
}
