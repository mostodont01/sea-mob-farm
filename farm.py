"""Sea mob farm: dark floors over one set of water canals, no redstone.
Local coordinates: the lowest floor's blocks are at y=0, the inside is x,z 0..2q+1.
Canals form a plus, 2 wide, water at y=-1, shaft 2x2 in the middle, kill spot 22 below."""
A = 'minecraft:air'

def build(floors=2, q=8, body='cobblestone', slab='cobblestone_slab', td='oak_trapdoor', carpet=True):
    b = {}; C = 'minecraft:' + body; n = 2 * q + 1; a, z1 = q, q + 1
    def f(x0, x1, y0, y1, zz0, zz1, k):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(zz0, zz1 + 1): b[x, y, z] = k
    top = 3 * floors                                   # roof level
    f(-1, n + 1, 0, top - 1, -1, n + 1, C); f(-1, n + 1, top, top, -1, n + 1, f'minecraft:{slab}')
    for l in range(floors):
        y = 3 * l
        f(0, n, y + 1, y + 2, 0, n, A)
        for i in range(n + 1):
            for m in (a, z1):
                b[i, y, m] = f"minecraft:{td}[half=top,open=true,facing={'south' if m == a else 'north'}]"
                b[m, y, i] = f"minecraft:{td}[half=top,open=true,facing={'east' if m == a else 'west'}]"
        f(a, z1, y, y, a, z1, C if l else A)           # closed over the shaft on upper floors
        if carpet:
            c = [v for v in range(1, q, 3)]; c += [n - v for v in c]
            for x in c:
                for z in c: b[x, y + 1, z] = 'minecraft:white_carpet'
    f(a, z1, 1, 2, a, z1, C)                           # nobody jumps straight into the shaft
    # canals
    for i in range(-1, n + 2):
        for m in range(a - 1, z1 + 2):
            for x, z in ((i, m), (m, i)):
                b[x, -2, z] = C; b[x, -1, z] = C
    for i in range(n + 1):
        for m in (a, z1): b[i, -1, m] = A; b[m, -1, i] = A
    for m in (a, z1):
        for e in (0, n): b[e, -1, m] = 'minecraft:water'; b[m, -1, e] = 'minecraft:water'
    # shaft and kill spot
    f(a - 1, z1 + 1, -25, -2, a - 1, z1 + 1, C); f(a, z1, -23, -1, a, z1, A)
    if q < 8:                                          # short canals: gates keep the water out of the shaft
        for x in (a, z1):
            for z in (a, z1): b[x, -1, z] = 'minecraft:oak_fence_gate[facing=east,open=true]'
    f(a - 1, z1 + 1, -26, -26, a - 1, z1 + 1, C)
    for x in (a - 1, z1 + 1):                          # shaft corners are not needed
        for z in (a - 1, z1 + 1): f(x, x, -21, -3, z, z, A)
    for z in (a, z1):
        for x in (a, z1): b[x, -23, z] = f'minecraft:{td}[half=bottom,facing=east,open=false]'
        b[a, -24, z] = 'minecraft:hopper[facing=east]'; b[z1 + 1, -23, z] = f'minecraft:{td}[half=top,facing=east,open=false]'
    b[z1, -24, z1] = 'minecraft:hopper[facing=north]'; b[z1, -24, a] = 'minecraft:hopper[facing=down]'
    b[z1, -25, a] = 'minecraft:hopper[facing=east]'; b[z1 + 1, -25, a] = 'minecraft:hopper[facing=east]'
    r = z1 + 2                                         # player nook: one block, open at the back
    f(r, r + 1, -26, -21, a - 1, z1 + 1, C); f(r, r + 1, -24, -22, z1, z1, A); b[r + 1, -22, z1] = C
    for h, y in (('lower', -24), ('upper', -23)):      # door right behind you, so nothing pushes you away
        b[r + 1, y, z1] = f'minecraft:oak_door[facing=east,half={h},hinge=left,open=false]'
    for x, t in ((r, 'right'), (r + 1, 'left')):       # double chest beside you, at foot level
        b[x, -25, a] = f'minecraft:chest[facing=south,type={t}]'; b[x, -24, a] = A
        b[x, -23, a] = f'minecraft:{slab}[type=top]'
    return b

def finish(b, floors, q=8, sea=62 - 214, trim='stone_bricks', slab='cobblestone_slab'):
    """Looks (stone brick corners, bands and hut) and the way up: dock, scaffolding, landing at the door."""
    n = 2 * q + 1; a, z1 = q, q + 1; r = z1 + 2; T = 'minecraft:' + trim; top = 3 * floors
    for (x, y, z), k in list(b.items()):
        if k != 'minecraft:cobblestone': continue
        ex, ez = x in (-1, n + 1), z in (-1, n + 1)
        if (ex and ez) or ((ex or ez) and y in (0, top - 1)) or y <= -20 or (y in (-3, -2) and a - 1 <= x <= z1 + 1 and a - 1 <= z <= z1 + 1): b[x, y, z] = T
    cx = r + 2
    for x in (cx, cx + 1):
        for z in (z1 - 1, z1, z1 + 1): b[x, -25, z] = f'minecraft:{slab}[type=top]'
    for x, z in ((cx, z1 - 1), (cx, z1 + 1), (cx + 1, z1 - 1), (cx + 1, z1), (cx + 1, z1 + 1)): b[x, -24, z] = 'minecraft:oak_fence'
    b[cx + 1, -23, z1] = 'minecraft:torch'
    for x in range(cx - 1, cx + 2):
        for z in range(z1 - 1, z1 + 2): b[x, sea, z] = 'minecraft:cobblestone'
    for y in range(sea + 1, -24): b[cx, y, z1] = 'minecraft:scaffolding[distance=0,bottom=false]'
    b[cx + 1, sea + 1, z1 + 1] = 'minecraft:torch'
    return b

def full(floors=4): return finish(build(floors), floors)
