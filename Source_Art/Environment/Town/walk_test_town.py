"""PIE test: walk paths along the real streets, check capsule clearance and report walking times at 250 cm/s."""
import unreal, json, math, os

HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
META = json.load(open(os.path.join(HERE, '..', 'Buildings', 'meta.json')))
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
V = unreal.Vector
SPEED = 2.5


def door_world(tag):
    b = next(x for x in L['buildings'] if x['tag'] == tag)
    m = META[b['type']]
    a = math.radians(b['yaw'])
    lx, ly = -m['W'] / 2 + m['door_u'], m['D'] / 2
    x = b['x'] + lx * math.cos(a) - ly * math.sin(a)
    y = b['y'] + lx * math.sin(a) + ly * math.cos(a)
    fx, fy = -math.sin(a), math.cos(a)
    return (x + fx * 2.5, y + fy * 2.5), b


def graph():
    nodes = {}
    edges = {}
    for rn, r in L['roads'].items():
        p = r['pts']
        for i, pt in enumerate(p):
            nodes.setdefault((round(pt[0], 1), round(pt[1], 1)), pt)
        for a, b in zip(p[:-1], p[1:]):
            ka, kb = (round(a[0], 1), round(a[1], 1)), (round(b[0], 1), round(b[1], 1))
            d = math.hypot(a[0] - b[0], a[1] - b[1])
            edges.setdefault(ka, []).append((kb, d))
            edges.setdefault(kb, []).append((ka, d))
    keys = list(nodes)
    for i, k in enumerate(keys):
        for k2 in keys[i + 1:]:
            d = math.hypot(k[0] - k2[0], k[1] - k2[1])
            if 0 < d < 6.0:
                edges.setdefault(k, []).append((k2, d))
                edges.setdefault(k2, []).append((k, d))
    return nodes, edges


NODES, EDGES = graph()


def nearest(p):
    return min(NODES, key=lambda k: math.hypot(NODES[k][0] - p[0], NODES[k][1] - p[1]))


def shortest(a, b):
    import heapq
    ka, kb = nearest(a), nearest(b)
    dist = {ka: 0.0}
    prev = {}
    pq = [(0.0, ka)]
    while pq:
        d, k = heapq.heappop(pq)
        if k == kb:
            break
        if d > dist.get(k, 1e18):
            continue
        for n, w_ in EDGES.get(k, []):
            nd = d + w_
            if nd < dist.get(n, 1e18):
                dist[n] = nd
                prev[n] = k
                heapq.heappush(pq, (nd, n))
    path = [kb]
    while path[-1] in prev:
        path.append(prev[path[-1]])
    path = [NODES[k] for k in reversed(path)]
    pts = [a] + path + [b]
    return pts, sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(pts[:-1], pts[1:]))


def clear_path(pts):
    bad = []
    for p, q in zip(pts[:-1], pts[1:]):
        n = max(1, int(math.hypot(q[0] - p[0], q[1] - p[1]) / 6))
        for i in range(n):
            a = (p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n)
            b = (p[0] + (q[0] - p[0]) * (i + 1) / n, p[1] + (q[1] - p[1]) * (i + 1) / n)
            za = 0
            # ground height under the start point
            hit = unreal.SystemLibrary.line_trace_single(w, V(a[0] * 100, a[1] * 100, 6000), V(a[0] * 100, a[1] * 100, -3000),
                                                         unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [pawn], unreal.DrawDebugTrace.NONE, True)
            if hit is None:
                bad.append(('nohit', a))
                continue
            gz = hit.to_tuple()[4].z if hasattr(hit, 'to_tuple') and len(hit.to_tuple()) > 4 else 0
            h = unreal.SystemLibrary.capsule_trace_single(w, V(a[0] * 100, a[1] * 100, gz + 130), V(b[0] * 100, b[1] * 100, gz + 130), 34.0, 60.0,
                                                          unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [pawn], unreal.DrawDebugTrace.NONE, True)
            if h is not None:
                bad.append(('blocked', a))
    return bad


home, hb = door_world('ArazHouse')
targets = ['Market', 'Hospital', 'TeaHouse', 'FamilyHouse', 'Workshop']
sq = (0.0, 0.0)
p, d = shortest(home, sq)
print('Square: %.0f m -> %.1f min' % (d, d / SPEED / 60))
for t in targets:
    dst, _ = door_world(t)
    p, d = shortest(home, dst)
    bad = clear_path(p)
    print('%s: %.0f m -> %.1f min, blocked samples %d %s' % (t, d, d / SPEED / 60, len(bad), bad[:2]))
exit_pt = (250.0, 480.0)
p, d = shortest(home, exit_pt)
print('Exit road end: %.0f m -> %.1f min' % (d, d / SPEED / 60))
