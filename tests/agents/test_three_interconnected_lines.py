import pathlib,subprocess,sys
root=pathlib.Path(__file__).resolve().parents[2]
fails=[]
for p,need in [("specs/049-three-interconnected-assembly-lines.md",["Stages 1-5","Stage 6","Stage 7","queue cap 6","backpressure","validated"]),("docs/THREE-INTERCONNECTED-ASSEMBLY-LINES.md",["Line A","Line B","Line C","queue cap 6","active cap 3","release queue cap 2","Sohail"])]:
    t=(root/p).read_text() if (root/p).exists() else ""
    for n in need:
        if n.lower() not in t.lower(): fails.append(f"{p} missing {n}")
for q,want in [('{"build_to_validation":6}',"BACKPRESSURE"),('{"unvalidated_release":1}',"BLOCK"),('{}',"FLOW")]:
    r=subprocess.run([sys.executable,"scripts/three_lines_gate.py",q],cwd=root,capture_output=True,text=True)
    if want not in r.stdout: fails.append(f"gate {q} -> {r.stdout}")
print("FAIL",fails) if fails else print("three_interconnected_lines PASS")
sys.exit(1 if fails else 0)
