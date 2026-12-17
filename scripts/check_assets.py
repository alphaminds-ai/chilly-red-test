import pathlib,sys
root=pathlib.Path('wp-content')
missing=[]
for p in root.rglob('*'):
 if p.suffix in ('.php','.html','.css','.js'):
  t=p.read_text(errors='ignore')
  if 'gravatar.com' in t: missing.append(f'gravatar reference {p}')
print('\n'.join(missing) or 'asset check ok')
sys.exit(1 if missing else 0)
