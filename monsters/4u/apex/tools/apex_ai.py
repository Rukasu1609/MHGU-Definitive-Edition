"""apex_ai.py : an Apex monster's AI table = its parent's GU table with 4U's Apex differences grafted in
(notes/apex-wystones.md A4, the maintainer's decision 7: not 4U's whole table, GU's own AI changes stay).

  apex_ai.py [ENTRY ...]      print each Apex table's graft report (default: all 8; the arc builder writes the table)

4U gives each Apex the base's AI table byte for byte (C, asserted). The Apex differs from its base in two kinds of
blocks of that table (C, 4U em_data / emNNN.arc):
  - op 0x91 blocks `91 00 BODY 91 02 ELSE 91 ff` (4U: if Apex now, 0x953818's neighbour in the block-op dispatch): no
    case token, never nested;
  - op 0x46 (em number switch) cases of the Apex em itself (112 Rajang, 114 Zinogre, 115 Gravios, 119 Diablos,
    120 Tidal, 121 Tigrex: C, counted per table), whose body differs from the base em's.
GU (C, monsters/4u/black_gravios/notes/plan.md): op 0x46 is a no-op there, GU's op 0x91 (0x852bc) is a switch on the em
number (rec+0xb5f4) and 0x92 one on the variant (rec+0xb5f5). A grafted 4U Apex block has no case, so GU's own handler
skips BODY and runs ELSE (C, 0x8e144 / 0x8e044): the table runs as the parent until the core answers the Apex test
(the engine hook on 0x852bc). GU's own 0x91 em switches (Gravios' em005_00) are resolved to the Apex's em at build
time (gu_em_resolved), so every op 0x91 left in an Apex table is a 4U Apex test (asserted).

Per script that holds Apex differences (group, index as 4U's; 4U and GU number their scripts alike, C):
  B = 4U's script for the base em (0x46 reduced to the base em, Apex blocks to their ELSE), A = for the Apex em (0x46
  reduced to the Apex em, Apex blocks kept), N = GU's script normalised (its 0x91 / 0x92 switches reduced to the parent's
  em / variant, 4U's 0x46 to the base em).
  same      N == B: GU runs 4U's base script, so the Apex table takes A (A is GU's script + the Apex differences).
  grafted   N != B and the only Apex differences are 0x91 blocks: each block goes into GU's own script where its ELSE,
            with the 4U tokens around it, occurs exactly once (anchors of 1..8 tokens per side, smallest unique).
  by hand   a script the arc builder names (build_apex_arc.py HAND), placed the maintainer's way: 4U's one Apex block
            heads the script, its ELSE = 4U's whole base body, and GU's script is its leftover variant switch (op 0x92,
            notes/apex-wystones.md A3) whose cases hold that body as GU changed it; the block goes around the body
            GU runs for the alias variant (its case, else the switch's else: Zinogre's are `case 3 .. else ..`), so
            the Apex takes 4U's Apex body, else GU's own.
  placed    the rest (place()): anchored in N, mapped back to GU's tokens, so GU's switches inside a body stay. A
            block goes around the GU body that holds its ELSE; an Apex em case (A plain != B) puts A's stretch, widened
            to whole blocks and with its Apex blocks, in place of the same 4U tokens. Anchors: the smallest unique
            context, also one-sided and with the script's start / end as context (GU changed the other side); a body
            of whole blocks first by itself. The arc builder's rules: DROP (a block left out, why), EVERY (GU copied
            the ELSE into each branch of its own test: the block goes around each copy).
  module    4U's group 21 (the Apex action): GU's tables have no group 21, module/frenzy.c runs it (MODULE_G21).
  review    anything else (GU emptied the script to `a6 ff`, no unique place, KEEP_GU with its reason): GU's script is
            kept, the script is listed for the maintainer (notes/ai-review.md).
The arc builder's STAND_IN: a `14 nn` in an Apex block body calls a stand-in script instead (GU emptied nn; the stand-in
does what 4U's nn does as far as the port runs it), before the script is placed.
Every script whose N != B is listed too (grafted or not), with the native actions (`00 cat num`) and script calls
(`14 nn`) of its Apex parts, and Apex parts that call a group-1 script GU changed.
"""
import difflib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '..', 'tools'))
import emc

APEX_IF = 0x91                    # 4U: Apex test block (no case token); GU: em-number switch
EM_SWITCH_4U, EM_SWITCH_GU, VAR_SWITCH_GU = 0x46, 0x91, 0x92
MODULE_G21 = ('4U\'s group 21 (GU\'s tables end at group 20) = the Apex action (4U kind 21): module/frenzy.c runs it '
              'itself (frenzy_pick -> (1, ACT_APEX), s_apex_start: the first chain / the later roar these natives start); '
              'its `14 nn` lead-in and anything past the first / later native are not run')
EMC_4U_ONLY = {0x03, 0x06, 0x07, 0x22, 0x2a, 0x36, 0x40, 0x41, 0x46, 0x49, 0x4a, 0x4d, 0x63, 0x8b}   # as the Tidal
# port's builder (monsters/4u/tidal_najarala/tools/build_em068_01_arc.py EMC_4U_ONLY, without 0x91): ops GU's language
# runs differently (area / patrol / em switch)


def blocks(toks):
    """[(start, else, end)] token indexes of the 4U Apex blocks: a `91 00` whose next token is no `91 01` case (GU's own
    0x91 em switches open with their first case, S: GU's handler skips what stands before it); 4U never nests them (C)"""
    out, stack = [], []
    for i, t in enumerate(toks):
        if t[0] != APEX_IF: continue
        if t[1] == 0x00:
            gu = i + 1 < len(toks) and toks[i + 1][0] == APEX_IF and toks[i + 1][1] == 0x01
            assert gu or not any(f[0] for f in stack), 'nested Apex block'
            stack.append([not gu, i, None])
        elif t[1] == 0x02:
            stack[-1][2] = i
        elif t[1] == 0xff:
            apex, s0, e0 = stack.pop()
            if apex:
                assert e0 is not None, 'an Apex block without its else'
                out.append((s0, e0, i))
        else:
            assert not stack[-1][0], 'a case token in an Apex block'
    assert not stack, 'unclosed 0x91 block'
    return out


def gu_em_resolved(s, em, lens):
    """the script with GU's own op 0x91 em switches (a block holding a `91 01` case at its depth) reduced to em's
    branch, 4U Apex blocks (no case) kept. GU (C, 0x852bc -> 0x8e144 kind 0, value this+0xb5f4): at `91 00` the cases
    are tried in order, the first whose value byte == em runs its body (0x8e988), none -> the else body or past the end
    (0x8eb9c); reaching the next `91 01` / `91 02` from a body skips to `91 ff` (0x8e044). So em_only's reading, per
    block. An Apex table's em byte is fixed (the Apex ID's em), so the branch is known at build time and the core's
    op 0x91 hook only ever meets 4U's Apex test."""
    toks = emc.tokens(s, lens)
    owner, gu, stack = {}, set(), []                    # owner: 0x91 token -> its block's `91 00`; gu: GU switches
    for i, t in enumerate(toks):
        if t[0] != EM_SWITCH_GU: continue
        if t[1] == 0x00: stack.append(i)
        owner[i] = stack[-1]
        if t[1] == 0x01: gu.add(stack[-1])
        elif t[1] == 0xff: stack.pop()
    assert not stack, 'unclosed 0x91 block'
    out, frames = [], []                                # per open GU switch: [taking, taken]
    for i, t in enumerate(toks):
        if owner.get(i) in gu:
            if t[1] == 0x00: frames.append([False, False])
            elif t[1] == 0x01: f = frames[-1]; f[0] = t[2] == em and not f[1]; f[1] |= f[0]
            elif t[1] == 0x02: frames[-1][0] = not frames[-1][1]; frames[-1][1] = True
            else: frames.pop()
        elif all(f[0] for f in frames): out.append(t)
    return b''.join(out)


def plain(toks):
    """the tokens with every Apex block reduced to its ELSE body"""
    out, k = [], 0
    for s, e, n in blocks(toks):
        out += toks[k:s] + toks[e + 1:n]; k = n + 1
    return out + toks[k:]


def norm_gu(s, lens, gu_em, variant):
    """GU's script with its em / variant switches reduced (a GU table holds no 4U Apex block, asserted by the caller)"""
    s = emc.em_only(s, gu_em, lens, EM_SWITCH_GU) if any(t[0] == EM_SWITCH_GU for t in emc.tokens(s, lens)) else s
    s = emc.em_only(s, variant, lens, VAR_SWITCH_GU)
    return emc.em_only(s, 0, lens, EM_SWITCH_4U) if any(t[0] == EM_SWITCH_4U for t in emc.tokens(s, lens)) else s


def anchor(gt, before, body, after):
    """index in GU tokens gt where before + body + after starts with the smallest unique anchor, or None"""
    for k in range(1, 9):
        b, a = before[-k:] if k <= len(before) else before, after[:k]
        pat = b + body + a
        hits = [i for i in range(len(gt) - len(pat) + 1) if gt[i:i + len(pat)] == pat]
        if len(hits) == 1: return hits[0] + len(b)
        if not hits: return None
    return None


def by_hand(gt, ta, tb, variant):
    """GU tokens gt with A's one Apex block (tokens ta) around the variant's body in GU's head op-0x92 switch (module
    doc, "by hand"). Asserted: the block heads A, B (tb) = its ELSE + A's tokens after it, GU = the switch + the same
    tokens after it"""
    (s0, e0, n0), = blocks(ta)
    tail = ta[n0 + 1:]
    assert s0 == 0 and tb == ta[e0 + 1:n0] + tail, 'by hand: the Apex block does not head the script'
    assert gt[0][0] == VAR_SWITCH_GU and gt[0][1] == 0x00, 'by hand: GU\'s script does not open with a variant switch'
    depth, b0, b1, end = 0, None, None, None
    for i, t in enumerate(gt):
        if t[0] != VAR_SWITCH_GU: continue
        if t[1] == 0x00:
            depth += 1; continue
        if depth == 1 and b0 is not None and b1 is None: b1 = i
        if depth == 1 and b0 is None and (t[1] == 0x02 or t[1] == 0x01 and int.from_bytes(t[2:], 'little') == variant):
            b0 = i + 1                                  # the variant's case, else the switch's else (GU: first match)
        if t[1] == 0xff:
            depth -= 1
            if not depth:
                end = i; break
    assert b0 is not None and b1 is not None and end is not None, 'by hand: no body for variant %d in GU\'s switch' % (
        variant)
    assert gt[end + 1:] == tail, 'by hand: GU\'s script differs from 4U\'s after the switch'
    return gt[:b0] + ta[s0:e0 + 1] + gt[b0:b1] + [ta[n0]] + gt[b1:]


def kept(toks, val, op):
    """indexes of the tokens emc.em_only(.., val, op) keeps (its reading, token by token)"""
    out, frames = [], []
    for i, t in enumerate(toks):
        if t[0] == op:
            if t[1] == 0x00: frames.append([False, False])
            elif t[1] == 0x01: frames[-1][0] = t[2] == val and not frames[-1][1]; frames[-1][1] |= frames[-1][0]
            elif t[1] == 0x02: frames[-1][0] = not frames[-1][1]; frames[-1][1] = True
            else: frames.pop()
            continue
        if all(f[0] for f in frames): out.append(i)
    return out


def norm_idx(gt, gu_em, variant):
    """for each token of norm_gu's output, its index in GU's tokens gt (the same three reductions)"""
    idx = list(range(len(gt)))
    for op, val in ((EM_SWITCH_GU, gu_em), (VAR_SWITCH_GU, variant), (EM_SWITCH_4U, 0)):
        idx = [idx[k] for k in kept([gt[i] for i in idx], val, op)]
    return idx


def block_of(toks, lens):
    """{token index: (open, close)} for every token of a block op (a length-table entry >= 0x80: `op 00` opens, `op 01`
    cases, `op 02` else, `op ff` closes)"""
    out, stack = {}, []
    for i, t in enumerate(toks):
        if t[0] >= len(lens) or lens[t[0]] < 0x80: continue
        if t[1] == 0x00: stack.append([i])
        else: stack[-1].append(i)
        if t[1] == 0xff:
            m = stack.pop()
            out.update((k, (m[0], i)) for k in m)
    return out


def expand(toks, lo, hi, lens):
    """the smallest span holding [lo, hi) and every block one of its tokens belongs to"""
    blk = block_of(toks, lens)
    while True:
        a = min([lo] + [blk[i][0] for i in range(lo, hi) if i in blk])
        b = max([hi] + [blk[i][1] + 1 for i in range(lo, hi) if i in blk])
        if (a, b) == (lo, hi): return lo, hi
        lo, hi = a, b


def whole(toks, lo, hi, lens):
    """[lo, hi) holds whole blocks only (and at least one)"""
    return expand(toks, lo, hi, lens) == (lo, hi) and any(i in block_of(toks, lens) for i in range(lo, hi))


def find(nt, before, body, after, alone, every=False):
    """N positions for body, a stretch of B: the smallest unique context, one- or two-sided, the script's start and end
    counting as context (so a body GU changed on one side still finds its place by the other); alone = body is whole
    blocks, then the body by itself first (any unique context hit is that one anyway). every: all places of body by
    itself (GU copied it into each branch of its own test). [] = no unique place"""
    seq, before, after = [None] + nt + [None], [None] + before, after + [None]
    hits = lambda pat: [i for i in range(len(seq) - len(pat) + 1) if seq[i:i + len(pat)] == pat]
    if every:
        return [h - 1 for h in hits(body)]
    tries = [(0, 0)] if alone else []
    tries += [x for k in range(1, 33) for x in ((k, k), (k, 0), (0, k)) if x[0] <= len(before) and x[1] <= len(after)]
    for kb, ka in tries:
        b = before[len(before) - kb:]
        h = hits(b + body + after[:ka])
        if len(h) == 1: return [h[0] + len(b) - 1]
    return []


def place(gt, nt, idx, ta, tb, ap, lens, drop=None, every=False):
    """GU tokens gt with A's Apex parts placed where the anchors of tokens tb (4U's base script B) fall in nt (GU's
    script normalised, nt[k] = gt[idx[k]]): each Apex block around the GU body that holds its ELSE, each Apex em case
    difference (A plain != B: B's stretch -> A's, widened to whole blocks, with the Apex blocks inside it) in place of
    the same 4U tokens in GU's script. drop: {block number: why} blocks left out. (tokens, None) or (None, why)"""
    drop = drop or {}
    bl = blocks(ta)
    pidx = [i for i in range(len(ta)) if not any(s0 <= i <= e0 or i == n0 for s0, e0, n0 in bl)]
    patches, used = [], set()
    if ap != tb:                                        # the Apex em case: B's stretches -> A's
        ops = difflib.SequenceMatcher(None, tb, ap, autojunk=False).get_opcodes()
        lomap, himap = {}, {}                           # B -> A plain at a stretch's start / end: an insertion
        for op, i1, i2, j1, j2 in ops:                  # between two equal runs starts after the first, ends at the next
            if op != 'equal': continue
            for i in range(i1, i2 + 1):
                lomap.setdefault(i, j1 + i - i1); himap[i] = j1 + i - i1
        sp = []
        for op, i1, i2, j1, j2 in ops:
            if op == 'equal': continue
            lo, hi = expand(tb, i1, i2, lens) if i2 > i1 else (i1, i2)
            if sp and lo <= sp[-1][1] and i2 > i1: sp[-1] = (min(sp[-1][0], lo), max(sp[-1][1], hi))
            else: sp.append((lo, hi))
        for lo, hi in sp:
            if lo not in lomap or hi not in himap: return None, 'an Apex em case GU\'s script cannot hold whole'
            j1, j2 = lomap[lo], himap[hi]
            a_lo, a_hi = (pidx[j1], pidx[j2 - 1] + 1) if j2 > j1 else ((pidx[j1] if j1 < len(pidx) else len(ta)),) * 2
            for b, (s0, e0, n0) in enumerate(bl):       # the Apex blocks whose ELSE the stretch holds come along
                if a_lo <= e0 + 1 and n0 <= a_hi and (n0 > e0 + 1 or a_lo < n0 < a_hi):
                    a_lo, a_hi = min(a_lo, s0), max(a_hi, n0 + 1); used.add(b)
            patches.append((lo, hi, ta[a_lo:a_hi], False))
    pb, k = 0, 0
    for b, (s0, e0, n0) in enumerate(bl):
        pb += s0 - k
        n = n0 - e0 - 1
        if b not in used and b not in drop:
            if ap != tb: return None, 'an Apex block outside the Apex em case stretches'
            patches.append((pb, pb + n, (ta[s0:e0 + 1], ta[n0]), True))
        pb += n; k = n0 + 1
    out = []
    for lo, hi, rep, wrap in patches:
        at = find(nt, tb[:lo], tb[lo:hi], tb[hi:], whole(tb, lo, hi, lens), every and wrap)
        if not at: return None, 'no unique place in GU\'s script for a block (GU changed it)' if wrap else \
            'no unique place in GU\'s script for an Apex em case'
        for p in at:
            g0, g1 = (idx[p], idx[p + hi - lo - 1] + 1) if hi > lo else ((idx[p] if p < len(idx) else len(gt)),) * 2
            if hi > lo and not (expand(gt, g0, g1, lens) == (g0, g1)): return None, 'a block\'s place cuts a GU block'
            if not wrap and gt[g0:g1] != nt[p:p + hi - lo]: return None, 'a GU switch inside an Apex em case stretch'
            out.append((g0, g1, rep[0] + gt[g0:g1] + [rep[1]] if wrap else rep))
    out.sort()
    if any(out[i][1] > out[i + 1][0] for i in range(len(out) - 1)): return None, 'Apex parts overlap in GU\'s script'
    new = list(gt)
    for g0, g1, r in reversed(out):
        new[g0:g1] = r
    return new, None


def refs(toks):
    nat = sorted({(t[1], t[2]) for t in toks if t[0] == 0x00 and len(t) >= 3 and t[1] < 14})
    calls = sorted({t[1] for t in toks if t[0] == 0x14 and len(t) >= 2})
    return nat, calls


def graft(u4_bytes, gu_bytes, lens, em4_base, em4_apex, gu_em, variant, hand=(), drop=None, every=(), keep=None,
          stand_in=None):
    """(EMC bytes of the Apex table, report dict). u4 = 4U's table, gu = the parent's GU table, hand = the (group,
    index) scripts placed by hand, drop = {(group, index): {block number: why}} Apex blocks left out, every = the
    scripts whose block goes around each copy GU made of its ELSE (module doc, "placed"), keep = {(group, index): why}
    scripts left as GU's, stand_in = {script: (its stand-in, why)} calls of the Apex block bodies redirected"""
    drop, keep, stand_in = drop or {}, keep or {}, stand_in or {}
    _, u4 = emc.parse(u4_bytes)
    ver, gu = emc.parse(gu_bytes)
    tok = lambda s: emc.tokens(s, lens)
    out = [list(g) for g in gu]
    rep = dict(same=[], grafted=[], hand=[], placed=[], module=[], review=[], present=[], differs=[], blocks=0, apex_cases=0,
               calls_changed=[], resolved=[], gu_em=gu_em, variant=variant, stand_in=stand_in, calls_moved=[])
    changed1 = set()                                    # group-1 scripts whose GU body differs from 4U's base one
    for k, s in enumerate(u4[1] if len(u4) > 1 else []):
        if k < len(gu[1]):
            b = emc.em_only(bytes(b''.join(plain(tok(s)))), em4_base, lens, EM_SWITCH_4U)
            if norm_gu(gu[1][k], lens, gu_em, variant) != b: changed1.add(k)
    for gi, g in enumerate(u4):
        for si, s in enumerate(g):
            t4 = tok(s)
            nb = len(blocks(t4))
            cases = [t for t in t4 if t[0] == EM_SWITCH_4U and t[1] == 0x01 and t[2] == em4_apex]
            if not nb and not cases: continue
            A = emc.em_only(s, em4_apex, lens, EM_SWITCH_4U)
            B = bytes(b''.join(plain(tok(emc.em_only(s, em4_base, lens, EM_SWITCH_4U)))))
            A_plain = bytes(b''.join(plain(tok(A))))
            if A == B: continue                         # the Apex em's case equals the base em's, no block
            ta = tok(A)
            moved = {i for s0, e0, n0 in blocks(ta) for i in range(s0 + 1, e0)
                     if ta[i][0] == 0x14 and ta[i][1] in stand_in}
            if moved:
                A = b''.join(bytes([0x14, stand_in[t[1]][0]]) + t[2:] if i in moved else t for i, t in enumerate(ta))
                rep['calls_moved'].append('g%d s%d' % (gi, si))
            nb = len(blocks(tok(A)))                    # those of the Apex em's view
            rep['blocks'] += nb
            rep['apex_cases'] += len(cases)
            ta = tok(A)
            extra = [x for x in ta if x not in tok(B)] if A_plain != B else []
            dr = drop.get((gi, si), {})
            apex_part = sum((ta[s0 + 1:e0] for b, (s0, e0, n0) in enumerate(blocks(ta)) if b not in dr), []) + extra
            nat, calls = refs(apex_part)
            info = dict(script='g%d s%d' % (gi, si), blocks=nb, apex_case=bool(cases), native=nat, calls=calls,
                        four_u_only=sorted({x[0] for x in apex_part if x[0] in EMC_4U_ONLY and x[0] != EM_SWITCH_4U}))
            hit = sorted(set(calls) & changed1)
            if hit: rep['calls_changed'].append((info['script'], hit))
            if gi == 21 and gi >= len(gu):
                rep['module'].append(dict(info, why=MODULE_G21)); continue
            if gi >= len(gu) or si >= len(gu[gi]):
                rep['review'].append(dict(info, why='GU has no g%d s%d' % (gi, si))); continue
            G = gu[gi][si]
            gt = tok(G)
            if G == A:
                rep['present'].append(info['script']); continue
            assert not blocks(gt), 'GU g%d s%d holds an Apex block already' % (gi, si)
            N = norm_gu(G, lens, gu_em, variant)
            if N == B:
                out[gi][si] = A
                rep['same'].append(info); continue
            rep['differs'].append(info['script'])
            if (gi, si) in keep:
                rep['review'].append(dict(info, why=keep[(gi, si)])); continue
            if (gi, si) in hand:
                out[gi][si] = b''.join(by_hand(gt, ta, tok(B), variant))
                assert bytes(b''.join(plain(tok(out[gi][si])))) == G
                rep['hand'].append(info); continue
            tb = tok(B)
            bl, pos, k = blocks(ta), [], 0
            pb = 0                                      # position of the block's ELSE in B's tokens
            ok = A_plain == B and not dr
            for s0, e0, n0 in bl if ok else ():
                pb += s0 - k
                body = ta[e0 + 1:n0]
                at = anchor(gt, tb[:pb], body, tb[pb + len(body):])
                if at is None: ok = False; break
                pos.append((at, len(body), ta[s0:e0 + 1], ta[n0]))
                pb += len(body); k = n0 + 1
            spans = sorted((p, p + n) for p, n, _, _ in pos)
            if ok and all(spans[i][1] <= spans[i + 1][0] for i in range(len(spans) - 1)):
                new = list(gt)
                for at, n, head, end in sorted(pos, reverse=True):
                    new[at:at + n] = head + new[at:at + n] + [end]
                out[gi][si] = b''.join(new)
                assert bytes(b''.join(plain(tok(out[gi][si])))) == G
                rep['grafted'].append(info)
                continue
            nt = tok(N)
            if len(nt) == 2 and nt[0] == b'\xa6':
                rep['review'].append(dict(info, why='GU emptied the script (`a6 ff`): no GU body to wrap')); continue
            idx = norm_idx(gt, gu_em, variant)
            assert [gt[i] for i in idx] == nt
            new, why = place(gt, nt, idx, ta, tb, tok(A_plain), lens, dr, (gi, si) in every)
            if why:
                rep['review'].append(dict(info, why=why)); continue
            out[gi][si] = b''.join(new)
            if A_plain == B: assert bytes(b''.join(plain(tok(out[gi][si])))) == G
            rep['placed'].append(dict(info, dropped=dr))
    for gi, g in enumerate(out):
        for si, s in enumerate(g):
            if any(t[0] == EM_SWITCH_GU for t in tok(s)):
                r = gu_em_resolved(s, gu_em, lens)
                if r != s: rep['resolved'].append('g%d s%d' % (gi, si)); out[gi][si] = r
            t = tok(out[gi][si])
            assert not any(x[0] == EM_SWITCH_GU and x[1] == 0x01 for x in t), 'a GU em switch left in g%d s%d' % (gi, si)
            blocks(t)                                   # each `91 00` left is a whole 4U Apex block (asserted there)
    return emc.build(out, ver), rep


def report_lines(name, rep):
    L = ['%s: %d Apex blocks, %d Apex em cases; same %d, grafted %d, by hand %d, placed %d, already in GU %d, module %d, '
         'review %d' % (name, rep['blocks'], rep['apex_cases'], len(rep['same']), len(rep['grafted']), len(rep['hand']),
                        len(rep['placed']), len(rep['present']), len(rep['module']), len(rep['review']))]
    fmt = lambda i: '%s (%d blocks%s; native %s; calls %s%s)' % (
        i['script'], i['blocks'], ', Apex em case' if i['apex_case'] else '',
        ' '.join('%d/%d' % x for x in i['native']) or '-', ' '.join(map(str, i['calls'])) or '-',
        '; 4U-only ops %s' % ' '.join('%#x' % o for o in i['four_u_only']) if i['four_u_only'] else '')
    for i in rep['same']: L.append('  same     ' + fmt(i))
    for i in rep['grafted']: L.append('  grafted  ' + fmt(i) + ' [GU differs around it]')
    for i in rep['hand']: L.append('  by hand  ' + fmt(i) + ' [around GU\'s variant-%d body]' % rep['variant'])
    for i in rep['placed']:
        L.append('  placed   ' + fmt(i) + ' [anchored in GU\'s normalised script]')
        L += ['  dropped  %s block %d: %s' % (i['script'], b, w) for b, w in sorted(i['dropped'].items())]
    for i in rep['module']: L.append('  module   ' + fmt(i) + ': ' + i['why'])
    for i in rep['review']: L.append('  REVIEW   ' + fmt(i) + ': ' + i['why'])
    for s, h in rep['calls_changed']: L.append('  calls    %s calls group-1 scripts GU changed: %s' % (s, h))
    for c, (n, why) in sorted(rep['stand_in'].items()):
        L.append('  call     s%d -> s%d in the Apex parts of %s: %s' % (c, n, ' '.join(rep['calls_moved']), why))
    if rep['resolved']: L.append('  em       GU em switches (op 0x91) resolved to em %s: %s' % (rep['gu_em'], ' '.join(rep['resolved'])))
    return L


if __name__ == '__main__':
    import build_apex_arc
    for e in sys.argv[1:] or list(build_apex_arc.SPECIES):
        _, rep = build_apex_arc.ai_table(e)
        print('\n'.join(report_lines(e, rep)))
