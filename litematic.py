"""Write and read .litematic files. Usage: litematic.py <out> [floors]"""
import struct, gzip, sys, io, time
DV = 5141  # Minecraft 26.4
def pay(t, v):
    if t in (1, 2, 3, 4, 5, 6): return struct.pack('>' + ' bhiqfd'[t], v)
    if t == 8: e = v.encode(); return struct.pack('>H', len(e)) + e
    if t == 9: return struct.pack('>bi', v[0], len(v[1])) + b''.join(pay(v[0], x) for x in v[1])
    if t == 10: return b''.join(struct.pack('>b', a) + pay(8, k) + pay(a, w) for k, (a, w) in v.items()) + b'\0'
    if t == 12: return struct.pack('>i', len(v)) + struct.pack(f'>{len(v)}q', *v)
def parse(f, t):
    r = lambda c: struct.unpack('>' + c, f.read(struct.calcsize(c)))[0]
    if t in (1, 2, 3, 4, 5, 6): return r(' bhiqfd'[t])
    if t == 8: return f.read(r('H')).decode()
    if t == 9: e, n = r('b'), r('i'); return [parse(f, e) for _ in range(n)]
    if t == 10:
        d = {}
        while (k := r('b')): name = parse(f, 8); d[name] = parse(f, k)
        return d
    if t == 12: n = r('i'); return list(struct.unpack(f'>{n}q', f.read(8 * n)))
    raise ValueError(t)
def write(b, path, name, desc):
    lo = [min(p[i] for p in b) for i in range(3)]; sz = [max(p[i] for p in b) - lo[i] + 1 for i in range(3)]
    pal = ['minecraft:air'] + sorted(set(b.values()) - {'minecraft:air'}); idx = {k: i for i, k in enumerate(pal)}
    bits = max(2, (len(pal) - 1).bit_length()); vol = sz[0] * sz[1] * sz[2]; L = [0] * ((vol * bits + 63) // 64)
    for (x, y, z), k in b.items():
        o = bits * ((y - lo[1]) * sz[0] * sz[2] + (z - lo[2]) * sz[0] + x - lo[0]); v = idx[k] << (o % 64)
        L[o // 64] |= v & (2**64 - 1)
        if v >> 64: L[o // 64 + 1] |= v >> 64
    L = [v - 2**64 if v >> 63 else v for v in L]
    def st(k):
        nm, _, p = k.partition('['); d = {'Name': (8, nm)}
        if p: d['Properties'] = (10, {a.split('=')[0]: (8, a.split('=')[1]) for a in p[:-1].split(',')})
        return d
    v3 = lambda a: (10, {k: (3, v) for k, v in zip('xyz', a)}); now = int(time.time() * 1000); E = lambda: (9, (10, []))
    root = {'Version': (3, 6), 'SubVersion': (3, 1), 'MinecraftDataVersion': (3, DV),
        'Metadata': (10, {'Name': (8, name), 'Author': (8, 'sea-mob-farm'), 'Description': (8, desc), 'RegionCount': (3, 1), 'TotalVolume': (3, vol),
            'TotalBlocks': (3, sum(k != 'minecraft:air' for k in b.values())), 'TimeCreated': (4, now), 'TimeModified': (4, now), 'EnclosingSize': v3(sz)}),
        'Regions': (10, {'farm': (10, {'Position': v3((0, 0, 0)), 'Size': v3(sz), 'BlockStatePalette': (9, (10, [st(k) for k in pal])), 'BlockStates': (12, L),
            'TileEntities': E(), 'Entities': E(), 'PendingBlockTicks': E(), 'PendingFluidTicks': E()})})}
    with open(path, 'wb') as f: f.write(gzip.compress(b'\x0a\0\0' + pay(10, root)))
    return lo, sz
def read(path):
    """-> {(x, y, z) from the lowest corner: block}"""
    f = io.BytesIO(gzip.open(path).read()); f.read(3); g = parse(f, 10)['Regions']['farm']; sx, sy, sz = g['Size'].values(); P = g['BlockStatePalette']; bits = max(2, (len(P) - 1).bit_length())
    S = [v & (2**64 - 1) for v in g['BlockStates']] + [0]; out = {}
    for i in range(sx * sy * sz):
        o = i * bits; e = P[((S[o // 64] | S[o // 64 + 1] << 64) >> (o % 64)) & ((1 << bits) - 1)]; pr = e.get('Properties')
        y, q = divmod(i, sx * sz); z, x = divmod(q, sx); out[x, y, z] = e['Name'] + ('[' + ','.join(f'{a}={w}' for a, w in pr.items()) + ']' if pr else '')
    return out
if __name__ == '__main__':
    import farm
    fl = int(sys.argv[2]) if len(sys.argv) > 2 else 4; b = farm.full(fl)
    print(write(b, sys.argv[1], 'Sea mob farm', f'{fl} floors, no redstone. Player stands at Y 190 when the lowest corner is at Y 62'))
