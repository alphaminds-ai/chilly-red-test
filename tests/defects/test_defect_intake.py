import subprocess,json,pathlib
root=pathlib.Path(__file__).resolve().parents[2]
out=json.loads(subprocess.check_output(["python3",str(root/"scripts/defect_intake.py"),"ui","/checkout","dark contrast"]))
assert len(out["fingerprint"])==12 and out["branch"].startswith("agent/defect-hunter/")
print("defect intake pass",out["fingerprint"])
