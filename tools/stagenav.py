"""stagenav.py : walkable-ground graph of a stage area from its collision (g00 floors, w00 walls), for monster
navigation data (way points, point_pos edge / far points).

A grid of STEP over the area: each cell holds every floor height of the g00 triangles over it (several levels);
a node's clearance is the horizontal distance to the nearest w00 wall sample between 30 and 500 above it (the
height of a large monster's body, G); neighbour nodes (8 directions) connect when their heights differ by at most
MAX_SLOPE per unit of distance. Paths: Dijkstra over nodes with at least a given clearance; lines: a straight
segment is walkable when every sample along it has a floor node within MAX_DY of the interpolated height and the
clearance asked.
"""
import heapq, math, struct
import numpy as np

STEP = 100.0
MAX_SLOPE = 0.7          # |dy| / horizontal distance between neighbour nodes (G: ~35 degrees)
MAX_DY = 80.0
WALL_SAMPLE = 150.0
BUCKET = 500.0


def sbc_tris(d, floor_ids=False):
    """(n, 3, xyz) triangles of a GU-layout SBC (sbc.parse); floor_ids: also each triangle's floor id (its group's
    word 1 top byte, stage4u2gu collision_floors)"""
    import sbc
    s = sbc.parse(d)
    V = np.frombuffer(s['verts'], '<f4').reshape(-1, 4)[:, :3]
    G = [struct.unpack_from('<2I', s['groups'], 32 * i)[1] >> 24 for i in range(s['nG'])]
    out, fl = [], []
    for p in s['parts']:
        t0, tn, v0 = p['pairs'][2], p['pairs'][3], p['pairs'][4]
        for k in range(tn):
            vi = struct.unpack_from('<3H', s['tris'], 32 * (t0 + k) + 12)
            out.append(V[[v0 + x for x in vi]])
            fl.append(G[struct.unpack_from('<H', s['tris'], 32 * (t0 + k) + 18)[0]])
    out = np.array(out, np.float64)
    return (out, np.array(fl)) if floor_ids else out


class Nav:
    def __init__(self, g00, w00):
        T, F = sbc_tris(g00, floor_ids=True)
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        # floor id 0 = no walkable floor (caps / out-of-area sheets, e.g. 4U m02a08d's plane at y 6000; the relation
        # tables leave floor 0 out too, stage4u2gu relation_table)
        self.floors = T[(np.abs(n[:, 1]) > 0.5) & (F != 0)]
        self.cells = {}                                   # (ix, iz) -> sorted heights
        for a, b, c in self.floors:
            lo, hi = np.minimum(np.minimum(a, b), c), np.maximum(np.maximum(a, b), c)
            for ix in range(int(math.ceil(lo[0] / STEP)), int(math.floor(hi[0] / STEP)) + 1):
                for iz in range(int(math.ceil(lo[2] / STEP)), int(math.floor(hi[2] / STEP)) + 1):
                    h = _height(a, b, c, ix * STEP, iz * STEP)
                    if h is not None:
                        L = self.cells.setdefault((ix, iz), [])
                        if all(abs(h - q) > 40 for q in L): L.append(h)
        self.nodes, self.index = [], {}
        for (ix, iz), hs in sorted(self.cells.items()):
            for h in sorted(hs):
                self.index[(ix, iz, h)] = len(self.nodes)
                self.nodes.append((ix * STEP, h, iz * STEP))
        self.P = np.array(self.nodes) if self.nodes else np.zeros((0, 3))
        W = _samples(sbc_tris(w00), WALL_SAMPLE)
        self.wb = {}
        for p in W:
            self.wb.setdefault((int(p[0] // BUCKET), int(p[2] // BUCKET)), []).append(p)
        self.wb = {k: np.array(v) for k, v in self.wb.items()}
        self.clear = self.clearances()
        self.adj = [[] for _ in self.nodes]
        for (ix, iz, h), i in self.index.items():
            for dx, dz in ((1, 0), (0, 1), (1, 1), (1, -1)):
                for h2 in self.cells.get((ix + dx, iz + dz), []):
                    dist = STEP * math.hypot(dx, dz)
                    if abs(h2 - h) <= MAX_SLOPE * dist:
                        j = self.index[(ix + dx, iz + dz, h2)]
                        self.adj[i].append((j, dist)); self.adj[j].append((i, dist))

    def clearance(self, p, cap=1500.0):
        bx, bz = int(p[0] // BUCKET), int(p[2] // BUCKET)
        r = int(cap // BUCKET) + 1
        best = cap
        for i in range(bx - r, bx + r + 1):
            for k in range(bz - r, bz + r + 1):
                W = self.wb.get((i, k))
                if W is None: continue
                m = (W[:, 1] > p[1] + 30) & (W[:, 1] < p[1] + 500)
                if m.any():
                    best = min(best, float(np.min(np.hypot(W[m, 0] - p[0], W[m, 2] - p[2]))))
        return best

    def clearances(self, cap=1500.0):
        """clearance() of every node, the nodes of one bucket at a time: the same distances, numpy-wide (one call per
        node took most of a map's stage step)"""
        out = np.full(len(self.nodes), cap)
        r = int(cap // BUCKET) + 1
        by = {}
        for n, p in enumerate(self.nodes):
            by.setdefault((int(p[0] // BUCKET), int(p[2] // BUCKET)), []).append(n)
        for (bx, bz), ns in by.items():
            W = [self.wb[(i, k)] for i in range(bx - r, bx + r + 1) for k in range(bz - r, bz + r + 1)
                 if (i, k) in self.wb]
            if not W: continue
            W, P = np.concatenate(W), self.P[ns]
            x0, z0 = bx * BUCKET - cap, bz * BUCKET - cap       # walls past the cap from the bucket's edges never count
            W = W[(W[:, 0] >= x0) & (W[:, 0] <= x0 + BUCKET + 2 * cap) &
                  (W[:, 2] >= z0) & (W[:, 2] <= z0 + BUCKET + 2 * cap)]
            m = (W[None, :, 1] > P[:, None, 1] + 30) & (W[None, :, 1] < P[:, None, 1] + 500)
            d = np.where(m, np.hypot(W[None, :, 0] - P[:, None, 0], W[None, :, 2] - P[:, None, 2]), np.inf)
            out[ns] = np.minimum(cap, d.min(axis=1))
        return out

    def near(self, p, min_clear=0.0, dy=300.0, maxd=1e9):
        """nearest node to p (x / z distance, floor within dy of p's height) with clearance >= min_clear"""
        if not len(self.P): return None
        d = np.hypot(self.P[:, 0] - p[0], self.P[:, 2] - p[2])
        ok = (np.abs(self.P[:, 1] - p[1]) <= dy) & (self.clear >= min_clear) & (d <= maxd)
        if not ok.any(): return None
        return int(np.argmin(np.where(ok, d, np.inf)))

    def dijkstra(self, sources, min_clear):
        dist = {s: 0.0 for s in sources}
        prev = {}
        q = [(0.0, s) for s in sources]
        heapq.heapify(q)
        while q:
            d, i = heapq.heappop(q)
            if d > dist.get(i, 1e18): continue
            for j, w in self.adj[i]:
                if self.clear[j] < min_clear: continue
                nd = d + w
                if nd < dist.get(j, 1e18):
                    dist[j] = nd; prev[j] = i; heapq.heappush(q, (nd, j))
        return dist, prev

    def line_ok(self, p, q, min_clear):
        """a straight walk p -> q: floor under every sample (within MAX_DY of the line), clearance >= min_clear"""
        n = max(2, int(math.dist((p[0], p[2]), (q[0], q[2])) / (STEP / 2)))
        for k in range(n + 1):
            t = k / n
            s = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t)
            hs = self.cells.get((int(round(s[0] / STEP)), int(round(s[2] / STEP))), [])
            if not any(abs(h - s[1]) <= MAX_DY for h in hs): return False
            if self.clearance(s, cap=min_clear + 1) < min_clear: return False
        return True

    def simplify(self, path, min_clear):
        """string pulling: the fewest nodes of path whose straight lines are walkable"""
        out = [path[0]]
        i = 0
        while i < len(path) - 1:
            j = len(path) - 1
            while j > i + 1 and not self.line_ok(self.nodes[path[i]], self.nodes[path[j]], min_clear):
                j -= 1
            out.append(path[j]); i = j
        return out


def _height(a, b, c, x, z):
    e0, e1 = c - a, b - a
    d00 = e0[0] ** 2 + e0[2] ** 2; d01 = e0[0] * e1[0] + e0[2] * e1[2]; d11 = e1[0] ** 2 + e1[2] ** 2
    den = d00 * d11 - d01 * d01
    if abs(den) < 1e-9: return None
    px, pz = x - a[0], z - a[2]
    d20 = px * e0[0] + pz * e0[2]; d21 = px * e1[0] + pz * e1[2]
    u = (d11 * d20 - d01 * d21) / den; v = (d00 * d21 - d01 * d20) / den
    if u < -1e-6 or v < -1e-6 or u + v > 1 + 1e-6: return None
    return float(a[1] + u * e0[1] + v * e1[1])


def _samples(T, step):
    """points every `step` over each triangle, in the order and with the float operations of a point-by-point loop
    (a + (b - a) * i / n + (c - a) * j / n), a triangle at a time"""
    pts = []
    for a, b, c in T:
        n = int(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / step) + 1
        i, j = np.array([(i, j) for i in range(n + 1) for j in range(n + 1 - i)], np.float64).T
        pts.append(a + (b - a) * i[:, None] / n + (c - a) * j[:, None] / n)
    return np.concatenate(pts) if pts else np.zeros((0, 3))
