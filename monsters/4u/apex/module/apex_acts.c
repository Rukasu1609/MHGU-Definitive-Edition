/* apex_acts.c: Apex AI picks that the parent's GU class has no case for (notes/ai-review.md). C = read in code
 * (GU v1.4 main, 4U v1.1), S = strong, G = guess.
 *
 * The Apex AI tables carry 4U's Apex blocks (tools/apex_ai.py); their `00 cat num` actions go to the parent's GU class,
 * whose slot 125 ends a number it has no case for at once (the base end 0xca10c / 0xca118: notes/port.md), so the
 * monster never did those moves. In 4U each of the numbers below runs the same class function as a base number, with
 * one more argument that only adds an Apex-only spawn at a frame (C): Tigrex 0x7160c0 -> 0x713c68, Diablos 0x8d607c
 * -> 0x8d465c, both `em == Apex em` tested inside, a per-class block of eruption slots at the class work
 * [W+0x8c88] with their own effects, sound 222 and timed hits. GU's twins of those functions dropped that argument
 * (C: Tigrex 0xe2d72c never tests its r1 == 1, Diablos 0xd42c8c never reads its stack argument, 0xd425a8 takes no r2),
 * and GU's classes hold no Apex code for these two species (notes/apex-wystones.md A3).
 * So an Apex pick of such a number becomes its base twin here (the GU case of the same function with the base
 * arguments), at the AI's only setAction of an EMC pick (frenzy_pick 0x85a10, module/frenzy.c: GU replicates the
 * action from there, so every machine runs the twin). A DEVIATION from 4U: the Apex eruptions at the twin's frame are
 * not ported (a state machine with new effects; open, monsters/4u/apex/notes/ai-review.md).
 * monsters/4u/apex/tools/build_apex_arc.py reads this table (its action check): keep one row per line, as below. */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

/* (Apex ID, category, 4U Apex number, base twin number): 4U class function (arguments) Apex / base, GU case of the twin */
static const struct { uint16_t id; uint8_t cat, num, base; } k_twins[] = {
    { APEX_TIGREX_EM_ID, 7, 86, 6 },     /* 0x709a48(1) / (0), 7/6 -> 0xe2d72c(0) */
    { APEX_TIGREX_EM_ID, 7, 87, 15 },    /* 0x70ab08(1) / (0), 7/15 -> 0xe2ea9c(0) */
    { APEX_TIGREX_EM_ID, 7, 88, 0 },     /* 0x70913c(2) / (0), the roar 0x204 (the "Brute roar"), 7/0 inline 0xe35b20 */
    { APEX_DIABLOS_EM_ID, 7, 48, 15 },   /* 0x8cf4c4(0, 1) / (0, 0), 7/15 -> 0xd425a8(0) */
    { APEX_DIABLOS_EM_ID, 7, 49, 40 },   /* 0x8cf4c4(2, 1) / (2, 0), 7/40 -> 0xd425a8(2) */
    { APEX_DIABLOS_EM_ID, 7, 50, 16 },   /* 0x8cf7d8(0, 0, 0, 1) / (.., 0), 7/16 -> 0xd42c8c(0, 0, 0) */
    { APEX_DIABLOS_EM_ID, 7, 51, 17 },   /* 0x8cf7d8(1, 0, 0, 1), 7/17 -> 0xd42c8c(1, 0, 0) */
    { APEX_DIABLOS_EM_ID, 7, 52, 18 },   /* 0x8cf7d8(2, 0, 0, 1), 7/18 -> 0xd42c8c(2, 0, 0) */
    { APEX_DIABLOS_EM_ID, 7, 53, 19 },   /* 0x8cf7d8(3, 0, 0, 1), 7/19 -> 0xd42c8c(3, 0, 0) */
    { APEX_DIABLOS_EM_ID, 7, 54, 20 },   /* 0x8cf7d8(4, 0, 0, 1), 7/20 -> 0xd42c8c(4, 0, 0) */
    { APEX_DIABLOS_EM_ID, 7, 56, 43 },   /* 0x8cf7d8(0, 1, 1, 1), 7/43 -> 0xd42c8c(0, 1, 1) */
    { APEX_DIABLOS_EM_ID, 2, 18, 17 },   /* 0x8cbbc4(1) / (0), the dive; GU has no 2/17 either: Black Diablos' port of
                                          * it runs (em007_02_dive, from Monoblos' slot-125 hook em007_01_act_c) */
};

void apex_act_pick(uint32_t *regs)          /* frenzy_pick_c: r0 = this, r1 / r2 = the picked pair */
{
    uint16_t id = FIELD(uint16_t, (void *)regs[R0], EN_ID);
    for (uint32_t k = 0; k < sizeof k_twins / sizeof k_twins[0]; k++)
        if (k_twins[k].id == id && k_twins[k].cat == regs[R1] && k_twins[k].num == regs[R2]) {
            static uint32_t s_n;
            if (++s_n <= 40) logf("apex: %x pick %u/%u -> its base twin %u/%u", id, regs[R1], regs[R2], regs[R1],
                                  k_twins[k].base);
            regs[R2] = k_twins[k].base;
            return;
        }
}
