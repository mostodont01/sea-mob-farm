"""RCON helpers for a LOCAL throwaway test server with the Carpet mod."""
import os,socket,struct,time,re
class R:
    def __init__(s):
        for _ in range(90):
            try: s.k=socket.create_connection(('127.0.0.1',int(os.environ.get('RCON_PORT',25575))),3);break
            except OSError: time.sleep(1)
        s.k.settimeout(60); s.f=s.k.makefile('rb'); s.snd(7,3,os.environ['RCON_PASSWORD']); assert s.rd()[0]==7
    def snd(s,i,k,b):
        d=struct.pack('<ii',i,k)+b.encode()+b'\0\0'; s.k.sendall(struct.pack('<i',len(d))+d)
    def rd(s):
        r=s.f.read(struct.unpack('<i',s.f.read(4))[0]); return struct.unpack('<i',r[:4])[0],r[8:-2].decode(errors='replace')
    def __call__(s,b):
        s.snd(8,2,b); time.sleep(.01); s.snd(9,99,''); o=''
        while 1:
            i,x=s.rd()
            if i==9: return o
            o+=x
def gt(c): return int(re.findall(r'(\d+) tick',c('time query gametime'))[0])
def run(c,n):
    a=gt(c); c(f'tick sprint {n}')
    for _ in range(600):
        time.sleep(.1)
        if gt(c)-a>=n: return
    raise SystemExit('sprint too slow')
def place(c,b,O):
    late=lambda k:3 if any(w in k for w in('water',)) else 2 if any(w in k for w in('wire','repeater','comparator','sign','torch','carpet','trapdoor')) else 0
    bad=0
    # runs of equal blocks along x -> fill
    for lv in (0,2,3):
        ks=sorted((y,z,x) for (x,y,z),k in b.items() if late(k)==lv); i=0
        while i<len(ks):
            y,z,x=ks[i]; k=b[x,y,z]; j=i
            while j+1<len(ks) and ks[j+1]==(y,z,ks[j][2]+1) and b[ks[j+1][2],y,z]==k: j+=1
            r=c(f'fill {O[0]+x} {O[1]+y} {O[2]+z} {O[0]+ks[j][2]} {O[1]+y} {O[2]+z} {k}')
            if 'filled' not in r and 'No blocks' not in r: print(k,r); bad+=1
            i=j+1
    return bad
