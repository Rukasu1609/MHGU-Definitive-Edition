/* Freestanding helpers: debug log through svcOutputDebugString (Ryujinx prints it as a Guest log line). */
#pragma once
#include <stdint.h>
#include <stddef.h>

static inline void svc_output_debug_string(const char *s, size_t n)
{
    register const char *r0 __asm__("r0") = s;
    register size_t r1 __asm__("r1") = n;
    __asm__ volatile("svc #0x27" : "+r"(r0), "+r"(r1) : : "memory");
}

/* svcGetSystemTick (19.2 MHz): r0:r1 out, and the svc clears r2, r3 and r12. T3 2026-11-10: without those clobbers
 * the first save crashed (a static's address kept in r2 across the svc, read through as 0) and the link ID's
 * multipliers kept in r2 / r3 came back 0 */
static inline uint32_t systick(uint32_t *hi)
{
    register uint32_t r0 __asm__("r0"), r1 __asm__("r1");
    __asm__ volatile("svc #0x1e" : "=r"(r0), "=r"(r1) : : "r2", "r3", "r12", "memory");
    if (hi) *hi = r1;
    return r0;
}

/* the VFP square root (the module has no libm) */
static inline float vsqrtf(float x)
{
    float r;
    __asm__("vsqrt.f32 %0, %1" : "=t"(r) : "t"(x));
    return r;
}

/* logf: %x (hex), %u (unsigned), %d, %s, %c; no width/flags. */
void logf(const char *fmt, ...) __attribute__((format(printf, 1, 2)));
