import subprocess,tempfile,shutil,os,sys,numpy as np
from PIL import Image
S=__import__('os').environ['PILOTO']+'/';n=sys.argv[1];cod=n[:2]+'-'+n[2:];nome={'mj240':'Mesa de jantar MJ-240','mj220':'Mesa de jantar MJ-220'}[n]
with tempfile.TemporaryDirectory() as t:
    im=Image.open(S+f'p2/cor-{n}-4096.png').convert('RGB');im.save(t+f'/pequia-{cod}.jpg',quality=88);g=np.asarray(im.resize((2048,1024),Image.LANCZOS)).astype(float)/255;Image.fromarray(((g**2.2*np.array([.72,.67,.62]))**(1/2.2)*255).round().astype('u1')).save(t+f'/pequia-{cod}-fundo.jpg',quality=86)
    open(t+'/meta.txt','w').write('\n'.join([nome,f'ArboREAL | {nome}, padrao de fabrica, madeira a partir de fotos reais | Referencia de projeto. Sem direito de fabricacao.','3',f'Pequia {cod}','196 137 90',f'pequia-{cod}.jpg',f'Pequia {cod} fundo','138 92 56',f'pequia-{cod}-fundo.jpg','Aco pintado grafite','48 49 51','-','Tampo','Pe U 70x30 A','Pe U 70x30 B'])+'\n')
    o=S+f'p2/saida/{cod}-r2.skp';subprocess.run([S+'skpbin2','build',o,t+'/meta.txt'],input=open(S+f'p2/saida/{cod}.geo').read(),text=True,cwd=t,check=True)
with tempfile.TemporaryDirectory() as t:
    shutil.copy(o,t+'/copia.skp');print(cod,subprocess.check_output([S+'skpbin2','test',t+'/copia.skp'],text=True,cwd=t),os.path.getsize(o))
