import zipfile,hashlib,pathlib
p=pathlib.Path('MicroDuck-1220Voice.zip')
with zipfile.ZipFile(p,'w') as z:
 for f in ['MicroDuck_1220Voice.py','Install.cmd','README.txt']:
  z.writestr(zipfile.ZipInfo(f,(2026,12,30,0,0,0)),pathlib.Path(f).read_bytes())
print(hashlib.sha256(p.read_bytes()).hexdigest())
