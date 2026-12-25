"""Build from the saved schematic on the test server, climb from the dock, walk in, farm for an hour."""
import sys,os,collections
from mc import *; import litematic
c=R(); X,Z=eval(os.environ['SITE']); C=(X-1,62,Z-1); O=(X,214,Z); n='T0'; t=time.time(); mins=int(sys.argv[1])
num=lambda s:int((re.findall(r'(?:data: |has )(-?\d+)',s) or [0])[0]); get=lambda k:c(f'data get entity {n} {k}')
def pos():
    for _ in range(20):
        p=re.findall(r'(-?[\d.]+)d',get('Pos'))
        if len(p)==3: return [round(float(v)-o,2) for v,o in zip(p,O)]
        time.sleep(.3)
    raise SystemExit('bot gone')
for i in range(6): c(f'player T{i} kill')
time.sleep(1); c(f'player {n} spawn at {O[0]+13.5} 63 {O[2]+8.5} facing 0 0 in minecraft:overworld in spectator'); time.sleep(8)
for y in range(63,256,8): c(f'fill {O[0]-40} {y} {O[2]-8} {O[0]+32} {min(y+7,255)} {O[2]+28} air')
c('kill @e[type=!player]'); b=litematic.read('sea-mob-farm.litematic'); print('errors',place(c,{p:k for p,k in b.items() if k!='minecraft:air'},C))
run(c,60); miss=lambda:[(p,k) for p,k in b.items() if 'air' not in k and 'passed' not in c(f'execute if block {C[0]+p[0]} {C[1]+p[1]} {C[2]+p[2]} {k}')]; print('missing after 3 s',miss()[:6],flush=True)
c(f'gamemode survival {n}'); c(f'effect clear {n}'); c(f'tp {n} {O[0]+13.5} 63 {O[2]+8.4} 0 0'); run(c,10); print('dock',pos())
c(f'tp {n} {O[0]+13.5} 63 {O[2]+9.5} 0 0'); c(f'player {n} jump continuous'); g=gt(c)
while pos()[1]<-24.05 and gt(c)-g<5000: run(c,40)
c(f'player {n} stop'); run(c,20)
if pos()[1]<-24.5: raise SystemExit(('not at top',pos()))
print('top',pos(),'climb',(gt(c)-g)/20,'s')
c(f'player {n} look at {O[0]+12.5} {O[1]-23.0} {O[2]+9.5}'); c(f'player {n} use once'); run(c,5); print('door open','passed' in c(f'execute if block {O[0]+12} {O[1]-24} {O[2]+9} oak_door[open=true]'))
c(f'player {n} look west'); c(f'player {n} move forward'); run(c,40); c(f'player {n} stop'); print('inside',pos(),flush=True)
c(f'player {n} look at {O[0]+12.95} {O[1]-22.9} {O[2]+9.1}'); c(f'player {n} use once'); run(c,5); print('door shut','passed' in c(f'execute if block {O[0]+12} {O[1]-24} {O[2]+9} oak_door[open=false]'),pos())
c(f'item replace entity {n} weapon.mainhand with iron_sword'); c(f'item replace entity {n} weapon.offhand with cooked_beef 64')
c(f'player {n} look at {O[0]+9.5} {O[1]-22.6} {O[2]+9.5}'); c(f'player {n} attack interval 13'); c(f'scoreboard players set {n} dmg 0'); c(f'scoreboard players set {n} dead 0')
near=lambda a,b_:c(f'execute as @e[type=!player,type=!item,type=!experience_orb,x={O[0]-1},y={O[1]+a},z={O[2]-1},dx=19,dy={b_-a},dz=19] run data get entity @s Health').count('has the')
x0=num(get('XpTotal')); g=gt(c); last=0
for m in range(mins//5):
    if m!=6: c(f'item replace entity {n} weapon.mainhand with iron_sword')
    else: c(f'item replace entity {n} weapon.mainhand with air'); print('  5 min without a sword:')
    c(f'effect give {n} saturation 1 4 true')
    for _ in range(10): run(c,600)
    x=num(get('XpTotal'))-x0; print((gt(c)-g)//1200,'min xp',x,'+',x-last,'floors',near(1,12),'canal',near(-2,0),'kill',near(-24,-20),'dmg',num(c(f'scoreboard players get {n} dmg'))/10,'hp',get('Health')[-6:],'food',num(get('foodLevel')),'sword wear',num(get('SelectedItem.components."minecraft:damage"')),'at',pos(),round(time.time()-t),flush=True); last=x
print('deaths',num(c(f'scoreboard players get {n} dead')),'broken',miss()[:6],'orbs left',c('execute as @e[type=experience_orb] run data get entity @s Value').count('has'),'items lying',c('execute as @e[type=item] run data get entity @s Item.id').count('has'))
I=collections.Counter()
for x in(11,12):
    for k in c(f'data get block {O[0]+x} {O[1]-25} {O[2]+8} Items').split('}, {'):
        q=re.search(r'count: (\d+)',k); i=re.search(r'(?<![\w.])id: "minecraft:(\w+)"',k)
        if i: I[i[1]]+=int(q[1]) if q else 1
print('chest',I.most_common(9))
