/* em092_shell.c: Dah'ren Mohran's shell entry (em092.h dah_shell_4u / dah_shell_frame / dah_shell_release), the
 * family, and a registry of our live shells. The classes: em092_shell005.c (tremor), em092_shell012.c (thrown rock),
 * em092_shell016.c (7.21 capsules), em092_shell020.c (the rock on the back / on the ship). C = read in 4U code, S =
 * strong, G = guess.
 *
 * ---- the callers' contract: dah_shell_4u(self, wrapper, &c), arguments exactly where 4U passes them ----
 * 4U r0 is the shell manager (not used here); r1 the owner (0 = self). A POINTER argument goes in its 4U register /
 * stack word as the (uint32_t) GU address of the translated data; when that word is 0 the next unused c->ptr[k]
 * (k = 0, 1 in argument order) is taken instead. A FLOAT passed on the 4U stack goes in its stk word as its bit
 * pattern (a union, as 4U stores the s register). Result: the GU shell, or 0 (dropped, logged).
 *
 *  0x661d18 (uShell005, factory case 5; C 0x661d18):
 *      r1 owner, r2 &pos float[3], r3 subtype (u8), stk[0] group (u16, 0xffff = none), s0 scale.
 *      Dah'ren: 7.9 0x82db34 (sub 9, group 0xffff, scale 6.8), 7.10 0x82de98 (sub 9, group 0xffff, scale 4.0).
 *  0x661f6c (uShell012, case 12; C):
 *      r1 owner, r2 subtype (u8), r3 &A offset float[3] (pos = owner W+0x198 + A), stk[0] &B velocity,
 *      stk[1] &C acceleration, stk[2] group (u16). Dah'ren: 0x82d35c / 0x82d440 / 0x82d524 (7.8), 0x8317e4,
 *      0x8348dc: sub 2, A = joint 100 position - owner position, C = (0, -2, 0).
 *  0x6620c4 (uShell016, case 16; C):
 *      r1 owner, r2 &spawn block (dah_spawn016: joint +0, offset +8, byte +0x18, x angle +0x1a, y angle +0x1c),
 *      r3 subtype, stk[0] group (u16), stk[1] float (-> +0x2a8), stk[2] &vec or 0 (-> +0x280), s0 length.
 *      Dah'ren 7.21: 0x82e4d0 sub 5 {joint 101, (0, -300, 350), 0, 0} length 15000; 0x82e508 sub 6 {joint 101,
 *      (0, 0, 600)} length 0; both group 0xffff, stk[1] 0, stk[2] 0.
 *  0x6621a0 (uShell020, case 20; C):
 *      r1 owner, r2 kind (u8), r3 joint (u32), stk[0] &A float[3], stk[1] &B float[3], s0 duration.
 *      Dah'ren 0x835cf8: kind 0, joint 101, A (0, -183, 141), B (0, 776, -208); the result goes to W+0x20.
 *      The launch is not a wrapper: 4U calls 0xc743a4 directly (0x82d858, 0x82e91c, 0x82e9c4, 0x82ea70, 0x82ebdc,
 *      0x82eff8, 0x82f0b4) = dah_shell20_launch (em092_shell.h).
 *
 * Multiplayer: 4U's shell manager creates shells locally (Dalamadur's dala_meteor.c finding); GU replays the action
 * on every machine, so every machine posts its own shells, as 4U. */
#include "em092_shell.h"

const struct shell_family dah_shells = {DAH_SHELL_FILE, DAH_SHELL_ROW, "dahport"};

/* ---- registry: shell -> owner (cleared by the owner's release before the owner goes) ---- */
#define REG_N 48
static void *s_reg_shell[REG_N], *s_reg_owner[REG_N];

void dah_shell_track(void *shell, void *owner)
{
    for (int i = 0; i < REG_N; i++)
        if (!s_reg_shell[i]) { s_reg_shell[i] = shell; s_reg_owner[i] = owner; return; }
    static uint32_t s_n;
    if (++s_n <= 5) logf("dahport: shell registry full (%u), %x untracked", (uint32_t)REG_N, (uint32_t)shell);
}

int dah_shell_is_ours(void *shell)
{
    if (!shell) return 0;
    for (int i = 0; i < REG_N; i++)
        if (s_reg_shell[i] == shell) return 1;
    return 0;
}

void *dah_shell_tracked_owner(void *shell)
{
    if (!shell) return 0;
    for (int i = 0; i < REG_N; i++)
        if (s_reg_shell[i] == shell) return s_reg_owner[i];
    return 0;
}

/* the shell's delete: the owner's W+0x20 entries that name it are cleared (owner still known = not released) */
void dah_shell_untrack(void *shell)
{
    for (int i = 0; i < REG_N; i++) {
        if (s_reg_shell[i] != shell) continue;
        void *owner = s_reg_owner[i];
        if (owner) {
            void **w = &DAH_W(void *, owner, DW_SHELL20);
            if (w[0] == shell) w[0] = 0;
            if (w[1] == shell) w[1] = 0;
        }
        s_reg_shell[i] = s_reg_owner[i] = 0;
    }
}

/* ---- the 4U wrappers ---- */
static const void *arg_ptr(uint32_t w, const dah_call4u *c, uint32_t *k)
{
    if (w) return (const void *)w;
    if (*k < 2) return c->ptr[(*k)++];
    return 0;
}

static float u2f(uint32_t u)
{
    union { uint32_t u; float f; } x;
    x.u = u;
    return x.f;
}

void *dah_shell_4u(void *self, uint32_t wrapper4u, const dah_call4u *c)
{
    static uint32_t s_n;
    if (!c) return 0;
    void *owner = c->r[1] ? (void *)c->r[1] : self;
    uint32_t k = 0;
    void *sh = 0;
    switch (wrapper4u) {
    case 0x661d18: {
        const float *pos = arg_ptr(c->r[2], c, &k);
        sh = dah_s005_post(owner, c->r[3] & 0xff, pos, c->stk[0] & 0xffff, c->s[0]);
        break;
    }
    case 0x661f6c: {
        const float *a = arg_ptr(c->r[3], c, &k), *b = arg_ptr(c->stk[0], c, &k), *cc = arg_ptr(c->stk[1], c, &k);
        sh = dah_s012_post(owner, c->r[2] & 0xff, a, b, cc, c->stk[2] & 0xffff);
        break;
    }
    case 0x6620c4: {
        const dah_spawn016 *sp = arg_ptr(c->r[2], c, &k);
        sh = dah_s016_post(owner, sp, c->r[3] & 0xff, c->stk[0] & 0xffff, u2f(c->stk[1]), c->s[0],
                           (const float *)c->stk[2]);
        break;
    }
    case 0x6621a0: {
        const float *a = arg_ptr(c->stk[0], c, &k), *b = arg_ptr(c->stk[1], c, &k);
        sh = dah_s020_post(owner, c->r[2] & 0xff, c->r[3], a, b, c->s[0]);
        break;
    }
    default:
        if (++s_n <= 20) logf("dahport: shell wrapper %x is not one of ours: nothing posted", wrapper4u);
        return 0;
    }
    return sh;
}

/* per frame (slot 119, after the ship): the shells run themselves (their own move slot); here only W+0x20 is kept
 * honest (an entry whose shell is gone is cleared; the shells' delete clears it too) */
void dah_shell_frame(void *self)
{
    void **w = &DAH_W(void *, self, DW_SHELL20);
    for (int i = 0; i < 2; i++)
        if (w[i] && !dah_shell_is_ours(w[i])) w[i] = 0;
}

/* the owner's delete: our shells of this owner are killed (4U: their frames see the owner gone, 0x917620 / the
 * uShell020 owner test, and end) and forget the owner, so no shell touches it afterwards */
void dah_shell_release(void *self)
{
    for (int i = 0; i < REG_N; i++) {
        if (!s_reg_shell[i] || s_reg_owner[i] != self) continue;
        s_reg_owner[i] = 0;
        void *sh = s_reg_shell[i];
        if (shell_live(sh)) VCALL0(sh, 16);   /* slot 16: kill */
    }
    DAH_W(void *, self, DW_SHELL20) = 0;
    (&DAH_W(void *, self, DW_SHELL20))[1] = 0;
}
