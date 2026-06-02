import chess, chess.engine, subprocess, shutil, json, re
from datetime import datetime
ENGINE = "/Users/brianmarshall/Downloads/torchchess-elo800-main/engine.py"
EVAL   = "/Users/brianmarshall/Downloads/chess_eval.py"
BACKUP = "/Users/brianmarshall/Downloads/engine_backup.py"
LOG    = "/Users/brianmarshall/Downloads/autoresearch_log.jsonl"
def run_eval():
    r = subprocess.run(["python3", EVAL], capture_output=True, text=True, timeout=1200)
    out = r.stdout + r.stderr
    m = re.search(r"Final:.*?TorchChess\s+([\d.]+)", out)
    return (float(m.group(1)), out) if m else (None, out)
def backup(): shutil.copy2(ENGINE, BACKUP)
def restore(): shutil.copy2(BACKUP, ENGINE)
def main():
    print("Chess AutoResearch\n==================")
    backup()
    print("Running baseline (20 min)...")
    elo, _ = run_eval()
    if not elo: print("ERROR"); return
    best = elo
    print(f"Baseline: {elo}\n")
    n = 1
    while True:
        desc = input(f"Experiment {n} (or quit): ").strip()
        if desc == "quit": break
        print("Evaluating...")
        new_elo, out = run_eval()
        if not new_elo: print("ERROR\n"+out[-200:]); restore(); continue
        kept = new_elo > best
        if kept: best = new_elo; backup()
        else: restore()
        d = new_elo - elo
        print(f"{'KEPT' if kept else 'REVERTED'}: {elo:.1f} -> {new_elo:.1f} ({d:+.1f})\n")
        with open(LOG,"a") as f:
            f.write(json.dumps({"experiment":n,"description":desc,"elo_before":elo,"elo_after":new_elo,"delta":round(d,1),"kept":kept,"timestamp":datetime.now().isoformat()})+"\n")
        elo = best
        n += 1
    print(f"Best ELO: {best}")
main()
