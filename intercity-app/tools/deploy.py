"""Record real local deployment attempts and observed recovery; never synthesize data."""
import argparse
import datetime as dt
import json
from pathlib import Path
import subprocess
import time
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / "deployment-events.jsonl"
UTC = dt.timezone.utc

def now():
    return dt.datetime.now(UTC).isoformat()

def entries():
    return [json.loads(line) for line in LOG.read_text(encoding="utf-8").splitlines() if line.strip()] if LOG.exists() else []

def append(event):
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")

def health():
    try:
        with urlopen("http://127.0.0.1:8080/health", timeout=3) as r:
            return json.load(r).get("status") == "ok"
    except (OSError, ValueError):
        return False

def deploy():
    # Require a real committed code revision for lead-time attribution.
    if subprocess.check_output(["git", "status", "--porcelain", "--", "intercity-app", "lab6/booking.py", "lab12/booking.py"], cwd=ROOT.parent, text=True, shell=False).strip():
        raise SystemExit("Commit the application changes first. No deployment event recorded.")
    revision=subprocess.check_output(["git","rev-parse","HEAD"], cwd=ROOT.parent, text=True, shell=False).strip()
    committed=subprocess.check_output(["git","show","-s","--format=%cI","HEAD"], cwd=ROOT.parent, text=True, shell=False).strip()
    start=now()
    event={"revision":revision,"commit_time":committed,"start":start,"environment":"local-compose"}
    try:
        subprocess.run(["docker","compose","up","-d","--build","--force-recreate","app"],cwd=ROOT,check=True)
        for _ in range(60):
            if health():
                # The compose target must actually be running, not another local server.
                container=subprocess.check_output(["docker","compose","ps","-q","app"],cwd=ROOT,text=True).strip()
                if container:
                    probe=subprocess.run(["docker","compose","exec","-T","app","python","-c","import urllib.request; assert urllib.request.urlopen('http://127.0.0.1:8080/health',timeout=3).status==200"],cwd=ROOT,capture_output=True,shell=False)
                    if probe.returncode==0:
                        event.update(status="SUCCESS",end=now())
                        append(event)
                        print(json.dumps(event)); return
            time.sleep(2)
        raise RuntimeError("Health verification timeout")
    except (OSError,RuntimeError,subprocess.CalledProcessError) as e:
        event.update(status="FAILED",end=now(),error=str(e),service_healthy_after=health())
        append(event)
        raise SystemExit(str(e))

def report():
    events=entries()
    if not events:
        print("No observed deployments. Metrics unavailable.");return
    parse=dt.datetime.fromisoformat
    end=dt.datetime.now(UTC)
    start=end-dt.timedelta(days=30)
    observed=[e for e in events if parse(e["end"])>=start]
    if not observed:
        print("No observed deployments in the last 30 days.");return
    success=[e for e in observed if e["status"]=="SUCCESS"]
    failure=[e for e in observed if e["status"]=="FAILED"]
    leads=[(parse(e["end"])-parse(e["commit_time"])).total_seconds()/3600 for e in success]
    # Recovery proxy only for failed attempts that left the service unhealthy.
    restores=[]
    for e in failure:
        if e.get("service_healthy_after") is not False: continue
        recovered=next((s for s in success if parse(s["end"])>parse(e["end"])),None)
        if recovered: restores.append((parse(recovered["end"])-parse(e["end"])).total_seconds()/3600)
    print("Observed local Compose deployment metrics (30-day rolling window; not production DORA)")
    print(f"Attempts={len(observed)}, successful={len(success)}, failures={len(failure)}")
    print(f"Successful deployments/week={len(success)*7/30:.2f}")
    print("Mean commit-to-healthy hours="+(f"{sum(leads)/len(leads):.3f}" if leads else "N/A"))
    print(f"Failed attempt rate={len(failure)/len(observed)*100:.2f}%")
    print("Mean observed recovery proxy hours="+(f"{sum(restores)/len(restores):.3f}" if restores else "N/A"))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=("deploy","report"))
    args=p.parse_args()
    deploy() if args.action=="deploy" else report()
