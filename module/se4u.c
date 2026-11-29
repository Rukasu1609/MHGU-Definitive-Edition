/* se4u.c: 4U sounds GU has no request for (se4u.h). C = read in code, S = strong, G = guess.
 *
 * The sounds: tools/se4u.py (4U's quest-bank requests 239 / 430 / 431 / 432 with their waves as our own GU request +
 * bank, loose files romfs/nativeNX/mhgu_de/se4u.*, shipped in core).
 * GU (C): a sound request is a 36-byte entry in the sound manager's queue (manager *0x1896f5c, 64 entries from +236)
 * holding the rSoundRequest resource itself (+0x20, one reference taken: 0x887648); GU's request functions take it
 * from a unit's sound component slot (unit +0x111c, 14 slots from +0x170: 0x4d5e14), so ours fill the entry the same
 * way with our resource: 0x4efb98 (a point, kind 8; 4U 0x312484's pair, W) and 0x4efb04 (2D, kind 0), with 0x4df890
 * (4U 0x2fa04c's pair, W) as 0x4efb98's area test. The resource: sResource vt[0x30](mgr, rSoundRequest DTI, path, 1),
 * the call GU's own request loader 0xb67a0c makes for each bank of a request (bank paths -> +0x58), so the bank and
 * its waves come with it (S: loaded at once, as that loader stores the bank right away), kept for good.
 * 4U (C): 0x2fff1c puts the sound on the unit's joint (0x31218c, type 3), area-gated; here a point at that joint when
 * requested (shell.c's way for 4U 0x312100). 0x2faea8 (431) is 2D, no area test, as GU's 0x4efb04. */
#include "game.h"
#include "util.h"
#include "se4u.h"

#define RES_MGR       0x2126a64     /* sResource (behind GOT 0x1839450) */
#define DTI_RSNDREQ   0x2125bec     /* rSoundRequest (GOT 0x183962c; its DTI ctor at 0xb683bc names it) */
#define SE4U_PATH     "mhgu_de\\se4u"   /* tools/se4u.py PATH */
#define SND_MGR       (*(uint8_t **)MAIN(0x1896f5c))
#define SND_QUEUE     236
#define SND_QUEUE_N   64
#define SND_ENTRY     36
#define UNIT_AREA     0x1054        /* u8 map area of a unit [4U W+0x14c, the area 0x2fff1c's callers pass] */

typedef void *(*res_get_t)(void *mgr, void *dti, const char *path, uint32_t mode);
#define sndAreaOk     FN(int (*)(void *, uint32_t), 0x4df890)
#define resAddRef     FN(void (*)(void *), 0x887648)

/* 4U joint per request (0x937c10 / 0x937990: 1, 0x7082a0: 2); 431 is 2D */
static const struct { uint16_t se, joint; } s_joint[] = { { 239, 1 }, { 430, 1 }, { 431, 0 }, { 432, 2 } };

static void *s_req;
static uint8_t s_tried;

static void *request(void)
{
    if (!s_tried) {
        s_tried = 1;
        void *mgr = *(void **)MAIN(RES_MGR);
        res_get_t get = (*(res_get_t **)mgr)[0x30 / 4];
        s_req = get(mgr, (void *)MAIN(DTI_RSNDREQ), SE4U_PATH, 1);
        logf("se4u: request %s -> %x", SE4U_PATH, (uint32_t)(uintptr_t)s_req);
    }
    return s_req;
}

/* a free queue entry (0x4efb98's scan), 0 when all 64 are taken */
static uint8_t *queue_slot(uint8_t *m)
{
    for (int i = 0; i < SND_QUEUE_N; i++) {
        uint8_t *e = m + SND_QUEUE + SND_ENTRY * i;
        if (!e[0]) return e;
    }
    return 0;
}

void se4u_play(void *unit, uint32_t se)
{
    int k = 0;
    while (k < (int)(sizeof s_joint / sizeof s_joint[0]) && s_joint[k].se != se) k++;
    uint8_t *m = SND_MGR;
    void *req = request();
    if (k == (int)(sizeof s_joint / sizeof s_joint[0]) || !m || !req) {
        logf("se4u: SE %u not played (%s)", se, !m ? "no sound manager" : !req ? "no request" : "not ours");
        return;
    }
    uint32_t area = unit ? FIELD(uint8_t, unit, UNIT_AREA) : 0;
    if (unit && sndAreaOk(m, area) != 1) return;       /* no hunter in its area: 4U and GU drop it too */
    uint8_t *e = queue_slot(m);
    if (!e) {
        logf("se4u: SE %u not played (queue full)", se);
        return;
    }
    e[0] = 1;
    e[1] = 0;
    FIELD(uint32_t, e, 0x10) = se;
    if (unit) {                                        /* 0x4efb98 */
        float p[4];
        jointPos(unit, s_joint[k].joint, p);
        e[2] = 8;
        e[3] = 1;
        FIELD(float, e, 4) = p[0];
        FIELD(float, e, 8) = p[1];
        FIELD(float, e, 0xc) = p[2];
        FIELD(void *, e, 0x14) = unit;
        FIELD(void *, e, 0x1c) = unit;
    } else {                                           /* 0x4efb04 */
        e[2] = 0;
        e[3] = 0;
        FIELD(uint32_t, e, 0x1c) = 0;
    }
    FIELD(void *, e, 0x20) = req;
    resAddRef(req);
    logf("se4u: SE %u %s %x area %u", se, unit ? "at unit" : "2D", (uint32_t)(uintptr_t)unit, area);
}
