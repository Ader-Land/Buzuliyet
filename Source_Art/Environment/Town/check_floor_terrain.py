"""Test helper (PIE): per building, how far the terrain pokes above the floor inside the footprint, and how far below it lies (metres)."""
import unreal, json, math, os
HERE = r"C:\Users\Windows\Documents\Unreal Projects\Buzuliyet\Source_Art\Environment\Town"
L = json.load(open(os.path.join(HERE, 'layout_final.json')))
META = json.load(open(os.path.join(HERE, '..', 'Buildings', 'meta.json')))
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
res = []
for b in L['buildings']:
    m = META[b['type']]
    a = math.radians(b['yaw'])
    mx, mn = -9.0, 9.0
    for fx in (-0.4, -0.2, 0.0, 0.2, 0.4):
        for fy in (-0.35, -0.15, 0.15, 0.35):
            lx, ly = fx * m['W'], fy * m['D']
            x = b['x'] + lx * math.cos(a) - ly * math.sin(a)
            y = b['y'] + lx * math.sin(a) + ly * math.cos(a)
            hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x * 100, y * 100, (b['z'] + 1.0) * 100), unreal.Vector(x * 100, y * 100, (b['z'] - 3.0) * 100),
                                                         unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
            for h in hits:
                t = h.to_tuple()
                if 'Terrain' in t[9].get_actor_label() if hasattr(t[9], 'get_actor_label') else False:
                    d = t[4].z / 100 - b['z']
                    mx, mn = max(mx, d), min(mn, d)
    res.append((b['tag'] if b['hero'] else b['type'].replace('SM_B_', ''), round(b['x']), round(b['y']), round(mx, 2), round(mn, 2)))
bad = [r for r in res if r[3] > 0.03]
print('checked', len(res), 'bad', len(bad))
for r in bad[:60]:
    print(r)
