# Sea mob farm

A small, early-game mob / XP farm for Minecraft Java 26.4 with **no redstone**. Zombies, skeletons and creepers
spawn on 4 dark floors, step onto open trapdoors (they take them for floor), fall into water canals and
drop 22 blocks. They land with 1 health; you finish them through a gap. A chicken cannot fit through that gap.

![The farm, outside and cut open](farm.png)

**13,894 XP in one hour** in a simulated player test (Hard difficulty, over open sea, player at Y 190, iron sword).

| Floors | XP in 10 min |
|---|---|
| 2 | about 1,450 |
| 3 | about 1,700 |
| 4 | about 2,200 |

## Build
Load `sea-mob-farm.litematic` in Litematica over open ocean with its lowest corner at **Y 62**. Order:

1. Dock and scaffolding. 2. Hut, hoppers, double chest. 3. Shaft. 4. Canals: one water source in each of the 8 outer cells.
5. Floors from the bottom up: open every trapdoor, put down the carpets (they keep spiders out). 6. Slab roof. It must be completely dark inside.

Every floor works on its own as soon as a roof is on, so you can stop at 1 or 2 and add more later.

## Notes
- Keep it at about this height: at player Y 140 caves below use up the mob limit and XP dropped to a third at one spot.
- An iron sword lasts about 10 minutes. Mending solves that.
- `farm.py` generates the blocks, `litematic.py` writes the file, `bench.py` and `rehearse.py` measure it on a local test server with Carpet.

The trapdoor canal idea comes from the [Minecraft Wiki](https://minecraft.wiki/w/Tutorial:Mob_farm) and
[BuildGrid's mob farm](https://mcbuildgrid.com/builds/mob-farm); the stacked floors, kill spot and access are this project's own.
