import pathlib,sys,re
root=pathlib.Path('wp-content')
bad=[]
for p in root.rglob('*'):
 if p.suffix in ('.php','.html','.css','.js'):
  for i,line in enumerate(p.read_text(errors='ignore').splitlines(),1):
   stripped=line.strip()
   if stripped.startswith(('/*','*','//')): continue
   if 'preg_replace' in line and 'gravatar' in line: continue  # removal filter
   if re.search(r'https?://[^"\' ]*gravatar\.com',line): bad.append(f'gravatar URL {p}:{i}')
print('\n'.join(bad) or 'asset check ok')
sys.exit(1 if bad else 0)
