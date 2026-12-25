#!/usr/bin/env python3
"""Check that zsim passes good firmware and fails bad firmware. Needs Docker and a Zephyr workspace. Takes a few minutes the first time."""
import pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
ZSIM, APP = HERE.parent / "scripts/zsim", HERE / "app"
CASES = [
    ("good test, native", ["run", APP], 0, "PROJECT EXECUTION SUCCESSFUL"),
    ("good test, Arm", ["run", APP, "--arm"], 0, "PROJECT EXECUTION SUCCESSFUL"),
    ("good suite, Twister", ["test", APP], 0, "1 of 1 executed test configurations passed"),
    ("failed test", ["run", APP, "--", "-DBUG=1"], 1, "PROJECT EXECUTION FAILED"),
    ("write past an array", ["run", APP, "--", "-DBUG=2"], 1, "main.c"),
    ("test that hangs", ["run", APP, "--seconds", "4", "--", "-DBUG=3"], 1, "did not finish"),
    ("failed test, Arm", ["run", APP, "--arm", "--", "-DBUG=1"], 1, "PROJECT EXECUTION FAILED"),
    ("Arm option gone in the next run", ["run", APP, "--arm"], 0, "PROJECT EXECUTION SUCCESSFUL"),
    ("folder with no suite", ["test", APP / "src"], 1, "no test ran"),
    ("bad --send", ["run", APP, "--broker", "--send", "hello"], 1, "--send is"),
    ("bad --drop", ["run", APP, "--broker", "--drop", "5"], 1, "--drop is"),
    ("wrong setting", ["run", APP, "--", "-DCONFIG_NOT_A_SETTING=y"], 1, "NOT_A_SETTING"),
]
bad = 0
for name, args, code, text in CASES:
    done = subprocess.run([str(ZSIM), *map(str, args)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    ok = done.returncode == code and text in done.stdout
    bad += not ok
    print("PASS " if ok else "FAIL ", name, "" if ok else f"(status {done.returncode})\n{done.stdout[-1500:]}", flush=True)
pair = [subprocess.Popen([str(ZSIM), "run", str(APP)], stdout=subprocess.DEVNULL) for _ in range(2)]
ok = [p.wait() for p in pair] == [0, 0]
print("PASS " if ok else "FAIL ", "two runs at once")
sys.exit(bool(bad) or not ok)
