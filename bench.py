"""bench.py <minutes> '<kwargs>' ... : one farm and one fake player per variant, 400 blocks apart, measured together."""
import sys,os,time,re,collections
SITES=eval(os.environ['SITES'])  # lowest-corner x,z of open-sea spots, e.g. '[(0,0),(400,0),(800,0)]'; ROT=int(os.environ.get('ROT',0))
from mc import *; import farm
c=R(); t=time.time(); mins=int(sys.argv[1]); V=[eval(f'dict({a})') for a in sys.argv[2:]]
c('player Bot kill')
for i in range(6): c(f'player T{i} kill')
c('scoreboard objectives add k minecraft.custom:minecraft.mob_kills'); F=[]
c('scoreboard objectives add dmg minecraft.custom:minecraft.damage_taken'); c('scoreboard objectives add dead deathCount')
for i,v in enumerate(V):
    py=v.pop('py',190); q=v.get('q',8); X,Z=SITES[(i+ROT)%3]; O=(X,py+24,Z); n=f'T{i}'; pos=f'{O[0]+q+3.5} {py} {O[2]+q+1.5} 95 14'
    c(f'player {n} spawn at {O[0]+q+3.5} {py} {O[2]+q+1.5} facing 95 14 in minecraft:overworld in spectator'); F.append((n,O,q,v,pos,py))
time.sleep(8)
for n,O,q,v,pos,py in F:
    c(f'gamemode spectator {n}'); c(f'tp {n} {pos}')
time.sleep(5)
for n,O,q,v,pos,py in F:
    for y in range(64,256,8): c(f'fill {O[0]-40} {y} {O[2]-8} {O[0]+32} {min(y+7,255)} {O[2]+28} air')
    b=farm.build(**v); e=place(c,b,O)
    d={k:w for k,w in b.items() if 'air' not in w}; bad=sum('passed' not in c(f'execute if block {O[0]+x} {O[1]+y} {O[2]+z} {w}') for (x,y,z),w in d.items() if any(s in w for s in('trapdoor','carpet','hopper','water')))
    print(n,v,'Y',py,'blocks',len(d),'errors',e,'missing',bad,flush=True)
    for z in ('gamemode survival {}','tp {} '+pos,'effect clear {}','effect give {} saturation infinite 1 true','item replace entity {} weapon.mainhand with iron_sword[unbreakable={{}}]','scoreboard players set {} k 0','scoreboard players set {} dmg 0','scoreboard players set {} dead 0'): c(z.format(n))
c('kill @e[type=!player]')
for f in F: c(f'player {f[0]} attack interval 13')
num=lambda s:int((re.findall(r'(?:data: |has )(-?\d+)',s) or [0])[0])
xp=lambda n:num(c(f'data get entity {n} XpTotal'))
def cnt(O,q,a,b): return c(f'execute as @e[type=!player,type=!item,type=!experience_orb,x={O[0]-1},y={O[1]+a},z={O[2]-1},dx={2*q+3},dy={b-a},dz={2*q+3}] run data get entity @s Health').count('has the')
D={}; x0={f[0]:xp(f[0]) for f in F}; g=gt(c); print('built',round(time.time()-t),flush=True)
for m in range(mins):
    for _ in range(12):
        run(c,100)
        for f in F:
            d=num(c(f'scoreboard players get {f[0]} dmg'))
            if d>D.get(f[0],0):
                r=c(f'execute at {f[0]} run execute as @e[type=!player,type=!item,distance=..5] run data get entity @s Pos'); print('  !',f[0],'hurt',(d-D.get(f[0],0))/10,'moved',c(f'data get entity {f[0]} Pos')[-52:],[(m[0],)+tuple(round(float(a)-o,1) for a,o in zip(m[1:],[float(w) for w in f[4].split()[:3]])) for m in re.findall(r'(\w[\w ]*?) has the following entity data: \[(-?[\d.]+)d, (-?[\d.]+)d, (-?[\d.]+)d',r) if abs(float(m[1])-float(f[4].split()[0]))<3.2 or m[0] in('Witch','Arrow','Splash Potion')][:9],flush=True); D[f[0]]=d
        for f in F: c(f'tp {f[0]} {f[4]}')
    print((gt(c)-g)//20,'s',' | '.join(f"xp {xp(n)-x0[n]} kills {num(c(f'scoreboard players get {n} k'))} up {cnt(O,q,1,3*v.get('floors',2))} canal {cnt(O,q,-2,0)} kill {cnt(O,q,-24,-20)}" for n,O,q,v,pos,py in F),round(time.time()-t),flush=True)
for n,O,q,v,pos,py in F:
    print(n,'damage',num(c(f'scoreboard players get {n} dmg'))/10,'deaths',num(c(f'scoreboard players get {n} dead')),'hp',c(f'data get entity {n} Health')[-6:],'stray',c(f'execute at {n} run execute as @e[type=!player,type=!item,type=!experience_orb,distance=40..128] run data get entity @s Pos').count('has the'),collections.Counter(re.findall(r'(\w[\w ]*?) has the',c(f'execute at {n} run execute as @e[type=!player,type=!item,distance=..60] run data get entity @s Pos'))))
    b=farm.build(**v); print('  broken blocks',[(p,w) for p,w in b.items() if 'air' not in w and 'passed' not in c(f'execute if block {O[0]+p[0]} {O[1]+p[1]} {O[2]+p[2]} {w}')][:8])
