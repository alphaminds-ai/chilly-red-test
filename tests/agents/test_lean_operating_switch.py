import subprocess,sys,pathlib
root=pathlib.Path(__file__).resolve().parents[2]
r=subprocess.run([sys.executable,'scripts/lean_gate.py'],cwd=root,capture_output=True,text=True)
assert r.returncode==0, r.stdout+r.stderr
print('lean operating switch ok')
