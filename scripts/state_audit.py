#!/usr/bin/env python3
"""Stateful oracle audit: simulate a benchmark task with mutable state + reset/replay.
Mirrors the Oracle-failures lesson: if state is not restored, later oracles read stale state.
No GPU, no network.
"""
from __future__ import annotations
import hashlib, json, sqlite3, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INITIAL = {"accounts": {"opex": 1000, "cash": 500}}

def make_db(path: Path):
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE IF NOT EXISTS accounts(name TEXT PRIMARY KEY, balance INTEGER NOT NULL)")
    con.execute("DELETE FROM accounts")
    con.executemany("INSERT INTO accounts VALUES (?,?)", INITIAL["accounts"].items())
    con.commit(); con.close()

def state_hash(path: Path) -> str:
    con = sqlite3.connect(path)
    rows = con.execute("SELECT name,balance FROM accounts ORDER BY name").fetchall()
    con.close()
    return hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()

def apply_transfer(path: Path, src: str, dst: str, amount: int, allow_negative: bool = False):
    con = sqlite3.connect(path)
    b = con.execute("SELECT balance FROM accounts WHERE name=?", (src,)).fetchone()
    if b is None or (b[0] - amount < 0 and not allow_negative):
        con.close(); return False
    con.execute("UPDATE accounts SET balance=balance-? WHERE name=?", (amount, src))
    con.execute("UPDATE accounts SET balance=balance+? WHERE name=?", (amount, dst))
    con.commit(); con.close(); return True

def oracle_transfer(path: Path, src: str, dst: str, amount: int) -> bool:
    con = sqlite3.connect(path)
    s = con.execute("SELECT balance FROM accounts WHERE name=?", (src,)).fetchone()
    d = con.execute("SELECT balance FROM accounts WHERE name=?", (dst,)).fetchone()
    con.close()
    if not s or not d: return False
    return s[0] == INITIAL["accounts"][src] - amount and d[0] == INITIAL["accounts"][dst] + amount

def run_task(tmp: Path, *, buggy_reset: bool = False, replay: bool = False) -> dict:
    db = tmp / ("state_buggy.sqlite" if buggy_reset else "state.sqlite")
    make_db(db)
    init = state_hash(db)
    ok_apply = apply_transfer(db, "opex", "cash", 200)
    if buggy_reset:
        # Simulate the Oracle-failures defect: reward resets DB before reading state,
        # so the oracle reads the reference/initial state instead of the result state.
        make_db(db)
        okay_oracle = oracle_transfer(db, "opex", "cash", 200)
        return {"ok_apply": ok_apply, "buggy_oracle": okay_oracle}
    ok_oracle = oracle_transfer(db, "opex", "cash", 200)
    final = state_hash(db)
    if replay:
        # replay from clean state must produce same hash
        db2 = tmp / "state_replay.sqlite"; make_db(db2)
        apply_transfer(db2, "opex", "cash", 200)
        return {"replay_equal": state_hash(db2) == final, "final": final}
    # correct harness: oracle checked before restoring initial state for next task
    make_db(db)
    restored = state_hash(db)
    return {"init": init, "final": final, "restored": restored,
            "ok_apply": ok_apply, "ok_oracle": ok_oracle,
            "reset_ok": restored == init}

def main() -> int:
    out = {}
    with tempfile.TemporaryDirectory(prefix="vap_state_") as td:
        tmp = Path(td)
        base = run_task(tmp)
        # mutation 1: wrong oracle expectation must fail
        db_bad = tmp / "state_bad.sqlite"; make_db(db_bad)
        apply_transfer(db_bad, "opex", "cash", 300)
        wrong_oracle_rejected = not oracle_transfer(db_bad, "opex", "cash", 200)
        # mutation 2: replay from clean state deterministic
        rep = run_task(tmp, replay=True)
        # mutation 3: buggy pre-oracle reset must produce a detectable false oracle failure
        buggy_dir = tmp / "buggy"; buggy_dir.mkdir(exist_ok=True)
        buggy = run_task(buggy_dir, buggy_reset=True)
        buggy_detected = bool(buggy["ok_apply"]) and (buggy["buggy_oracle"] is False)
        controls = [
            {"control": "reset_restores_initial_state", "ok": base["reset_ok"]},
            {"control": "state_oracle_accepts_correct_transfer", "ok": base["ok_apply"] and base["ok_oracle"]},
            {"control": "state_oracle_rejects_wrong_transfer", "ok": wrong_oracle_rejected},
            {"control": "replay_from_clean_state_deterministic", "ok": rep["replay_equal"]},
            {"control": "buggy_pre_oracle_reset_detected", "ok": bool(buggy_detected)},
        ]
        out = {"ok": all(c["ok"] for c in controls), "controls": controls,
               "state_hashes": {"initial": base["init"], "after_correct_task": base["final"],
                                "restored_for_next_task": base["restored"]}}
    (ROOT / "results" / "state_audit.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))
    return 0 if out["ok"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
