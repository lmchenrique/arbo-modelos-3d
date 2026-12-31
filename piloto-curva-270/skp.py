import numpy as np,subprocess,tempfile,shutil,os
from PIL import Image
S=__import__('os').environ['PILOTO']+'/';d=np.load(S+'malha-skp.npz');v=d['v'].copy();uv=d['uv'];F=[[int(i) for i in q if i>=0] for q in d['f']];M=d['m']
y0,y1=-.366,.034;x0,x1=2.235,2.305;e=.03
c=np.array([(v[:,0].min()+v[:,0].max())/2,(v[:,1].min()+v[:,1].max())/2,0]);v-=c
# une vértices coincidentes: SketchUp precisa de arestas compartilhadas para suavizar
k=np.round(v/2e-4).astype(int);_,ix,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();P=v[ix]
tri=[]
for f,m in zip(F,M):
    for t in ([f] if len(f)==3 else [[f[0],f[1],f[2]],[f[0],f[2],f[3]]]):
        a=[inv[i] for i in t]
        if len(set(a))==3 and np.linalg.norm(np.cross(P[a[1]]-P[a[0]],P[a[2]]-P[a[0]]))>2e-8: tri.append((m,t,a))
A=np.array([a for _,_,a in tri]);vol=(P[A[:,0]]*np.cross(P[A[:,1]],P[A[:,2]])).sum()/6
# orientação coerente por propagação
from collections import defaultdict,deque
ar=defaultdict(list)
for i,a in enumerate(A):
    for j in range(3): ar[tuple(sorted((a[j],a[(j+1)%3])))].append(i)
flip=[None]*len(A)
for s0 in range(len(A)):
    if flip[s0] is not None: continue
    flip[s0]=False;q=deque([s0])
    while q:
        i=q.popleft();a=A[i]
        for j in range(3):
            e0=(a[j],a[(j+1)%3])
            for o in ar[tuple(sorted(e0))]:
                if o!=i and flip[o] is None:
                    b=A[o];mesmo=any((b[z],b[(z+1)%3])==e0 for z in range(3));flip[o]=flip[i]^mesmo;q.append(o)
tri=[(m,t[::-1],a[::-1]) if fl else (m,t,a) for (m,t,a),fl in zip(tri,flip)];A=np.array([a for _,_,a in tri]);vol=(P[A[:,0]]*np.cross(P[A[:,1]],P[A[:,2]])).sum()/6
if vol<0: tri=[(m,t[::-1],a[::-1]) for m,t,a in tri];A=A[:,::-1]
n=np.cross(P[A[:,1]]-P[A[:,0]],P[A[:,2]]-P[A[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]
print('volume',abs(vol).round(4),'arestas abertas',sum(len(q)!=2 for q in ar.values()),'de',len(ar))
L=['2',f'{len(P)} {len(tri)}']+[' '.join(f'{x:.7f}' for x in p) for p in P]
for m,t,a in tri:
    s=[]
    for j in range(3):
        q=ar[tuple(sorted((a[j],a[(j+1)%3])))];s.append(int(len(q)==2 and n[q[0]]@n[q[1]]>.70))
    L.append(f'{m} 3 '+' '.join(f'{a[j]} {uv[t[j],0]:.6f} {1-uv[t[j],1]:.6f} {s[j]}' for j in range(3)))
pol=[(y0,.70),(y0,0),(y1,0),(y1,.70),(y1-e,.70),(y1-e,e),(y0+e,e),(y0+e,.70)];B=np.array([(x,a,b) for x in (x0,x1) for a,b in pol])-c
# x cresce para a ponta reta: face de trás com normal -x, frente +x
fs=[list(range(8)),list(range(8,16))[::-1]]+[[(i+1)%8,i,8+i,8+(i+1)%8] for i in range(8)];cen=B.mean(0)
def nn(f): 
    p=B[f];return sum(np.cross(p[i],p[(i+1)%len(p)]) for i in range(len(p)))
vb=sum(B[f[0]]@nn(f) for f in fs)
if vb<0: fs=[f[::-1] for f in fs]
L+=[f'16 {len(fs)}']+[' '.join(f'{x:.7f}' for x in p) for p in B]+[f'2 {len(f)} '+' '.join(f'{i} 0 0 0' for i in f) for f in fs]
with tempfile.TemporaryDirectory() as t:
    im=Image.open(S+'cor-4096.png').convert('RGB');im.save(t+'/pequia-e8310.jpg',quality=88);g=np.asarray(im.resize((2048,1024),Image.LANCZOS)).astype(float)/255;Image.fromarray(((g**2.2*np.array([.72,.67,.62]))**(1/2.2)*255).round().astype('u1')).save(t+'/pequia-e8310-fundo.jpg',quality=86)
    o=S+'saida/curva-270-e8310.skp';subprocess.run([S+'skpbin','build',o],input='\n'.join(L),text=True,cwd=t,check=True)
with tempfile.TemporaryDirectory() as t:
    shutil.copy(o,t+'/copia.skp');print(subprocess.check_output([S+'skpbin','test',t+'/copia.skp'],text=True,cwd=t),os.path.getsize(o))
