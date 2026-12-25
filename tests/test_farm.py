import os, sys
import pytest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import farm, litematic

AIR = 'minecraft:air'

@pytest.mark.parametrize('floors', [1, 2, 3, 4])
def test_schematic_reads_back(tmp_path, floors):
    b = farm.full(floors); p = tmp_path / 'f.litematic'; lo, size = litematic.write(b, p, 'x', 'y'); r = litematic.read(p)
    assert all(r[x - lo[0], y - lo[1], z - lo[2]] == k for (x, y, z), k in b.items())
    assert sum(k != AIR for k in r.values()) == sum(k != AIR for k in b.values())

def test_drop_is_22_and_shaft_is_open():
    b = farm.full(4)
    for x in (8, 9):
        for z in (8, 9):
            assert all(b[x, y, z] == AIR for y in range(-22, 0))
            assert 'half=bottom' in b[x, -23, z] and 'hopper' in b[x, -24, z]

def test_dark_room_is_sealed():
    b = farm.full(4)
    for y in range(0, 12):
        for i in range(-1, 19):
            for p in ((-1, y, i), (18, y, i), (i, y, -1), (i, y, 18)): assert b[p] in ('minecraft:cobblestone', 'minecraft:stone_bricks')
    assert all('slab' in b[x, 12, z] for x in range(-1, 19) for z in range(-1, 19))

def test_no_room_for_spiders():
    b = farm.full(4)  # a carpet touches every floor block, so a spider never fits
    for l in range(4):
        for x in range(18):
            for z in range(18):
                if b[x, 3 * l, z] == 'minecraft:cobblestone' and b.get((x, 3 * l + 1, z)) in (AIR, 'minecraft:white_carpet') and not (7 < x < 10 and 7 < z < 10):
                    assert any(b.get((x + i, 3 * l + 1, z + j)) == 'minecraft:white_carpet' for i in (-1, 0, 1) for j in (-1, 0, 1))

def test_canals_stop_at_the_shaft():
    b = farm.full(4); w = [p for p, k in b.items() if k == 'minecraft:water']
    assert len(w) == 8 and all(max(min(abs(p[0] - 8), abs(p[0] - 9)), min(abs(p[2] - 8), abs(p[2] - 9))) == 8 for p in w)

def test_no_redstone():
    assert not any(s in k for k in farm.full(4).values() for s in ('redstone', 'repeater', 'comparator', 'dispenser'))
