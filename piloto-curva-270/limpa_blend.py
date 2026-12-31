"""Tira do .blend o caminho da pasta pessoal (mesmo tamanho em bytes, estrutura intacta). Uso: limpa_blend.py arquivo.blend"""
import sys,subprocess,re,os
from pathlib import Path
f=Path(sys.argv[1]);b=f.read_bytes();z=b[:4]==b'\x28\xb5\x2f\xfd'
if z:b=subprocess.run(['zstd','-dc',str(f)],capture_output=True,check=True).stdout
casa=os.path.expanduser('~').encode();n=b.count(casa);b=b.replace(casa,b'/'+b'\0'*(len(casa)-1));assert os.path.basename(casa) not in b
t=f.with_suffix('.tmp');t.write_bytes(b)
if z:subprocess.run(['zstd','-q','-f','-10',str(t),'-o',str(f)],check=True);t.unlink()
else:t.replace(f)
print(f.name,'trechos trocados',n,'bytes',f.stat().st_size)
