#!/usr/bin/env python3
"""wow gates: objective quality gates for a Next.js project, with stall detection.

    python gates.py init [--root DIR]          detect package manager/scripts, write .wow-build/gates.json (+ .gitignore for generated files)
    python gates.py run  [--root DIR] [--only ID ...]
    python gates.py list [--root DIR]

Default gates (only those the project supports are enabled): typecheck, lint, test, build, scan (scan.py --fail-on MEDIUM), browser (browser_check.mjs against
`next start`, optional), e2e (playwright test, optional). A gate = {"id","title","cmd","required","timeout"}; placeholders in cmd: {pm} package manager run prefix,
{python}, {skills} the kit's skills dir, {root}. Exit codes: 0 all required gates pass | 1 a required gate failed | 2 usage error | 3 STALLED
(the same failing set 3 runs in a row: change strategy). Stdlib only, Python 3.9+.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time

STATE = ".wow-build"
SKILLS_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))      # .../skills
GENERATED = ["gates-report.json", "gates-history.jsonl", "screens/", "reports/", "gates.env"]


def cfg_path(root: str) -> str:
    return os.path.join(root, STATE, "gates.json")


def detect_pm(root: str) -> str:
    for lock, pm in (("pnpm-lock.yaml", "pnpm"), ("yarn.lock", "yarn"), ("bun.lockb", "bun"), ("package-lock.json", "npm")):
        if os.path.exists(os.path.join(root, lock)):
            return pm
    return "npm"


def load_scripts(root: str) -> dict:
    try:
        with open(os.path.join(root, "package.json"), encoding="utf-8") as fh:
            return json.load(fh).get("scripts", {})
    except (OSError, ValueError):
        return {}


def default_gates(root: str) -> list:
    scripts = load_scripts(root)
    gates = []
    if "typecheck" in scripts or os.path.exists(os.path.join(root, "tsconfig.json")):
        gates.append({"id": "typecheck", "title": "TypeScript", "cmd": "{pm} run typecheck" if "typecheck" in scripts else "npx tsc --noEmit", "required": True, "timeout": 600})
    if "lint" in scripts:
        gates.append({"id": "lint", "title": "ESLint (a11y, boundaries, no-console)", "cmd": "{pm} run lint", "required": True, "timeout": 600})
    if "test" in scripts:
        gates.append({"id": "test", "title": "unit tests", "cmd": "{pm} run test", "required": True, "timeout": 1200})
    if "build" in scripts:
        gates.append({"id": "build", "title": "production build", "cmd": "{pm} run build", "required": True, "timeout": 1800})
    scan = os.path.join(root, ".wow", "scan.py")
    gates.append({"id": "scan", "title": "wow scan (design tells, a11y, security, perf) no MEDIUM/HIGH",
                  "cmd": '"{python}" "' + (scan if os.path.exists(scan) else "{skills}/wow-verify/scripts/scan.py") + '" . --fail-on MEDIUM', "required": True, "timeout": 300})
    browser = os.path.join(root, ".wow", "browser_check.mjs")
    gates.append({"id": "browser", "title": "real-browser pass (4 viewports, axe, console, overflow, focus)",
                  "cmd": 'node "' + (browser if os.path.exists(browser) else "{skills}/wow-verify/scripts/browser_check.mjs") + '" --base-url http://localhost:{port} --crawl 40 --out .wow-build/reports/browser',
                  "required": False, "timeout": 1800, "needs_server": True})
    if "e2e" in scripts:
        gates.append({"id": "e2e", "title": "Playwright e2e", "cmd": "{pm} run e2e", "required": False, "timeout": 1800})
    return gates


def cmd_init(a: argparse.Namespace) -> int:
    root = os.path.abspath(a.root)
    if not os.path.exists(os.path.join(root, "package.json")):
        print("no package.json found: scaffold the Next.js project first, then run init", file=sys.stderr)
        return 2
    os.makedirs(os.path.join(root, STATE), exist_ok=True)
    config = {"stall_after": 3, "package_manager": detect_pm(root), "server_command": "{pm} run start -- -p {port}", "gates": default_gates(root)}
    with open(cfg_path(root), "w", encoding="utf-8") as fh:
        json.dump(config, fh, indent=2)
    ignore = os.path.join(root, STATE, ".gitignore")
    if not os.path.exists(ignore):
        with open(ignore, "w", encoding="utf-8") as fh:
            fh.write("\n".join(GENERATED) + "\n")
    print(f"wrote {cfg_path(root)} ({len(config['gates'])} gates, package manager {config['package_manager']}). Edit it to add project-specific gates.")
    return 0


def load_config(root: str) -> dict:
    try:
        with open(cfg_path(root), encoding="utf-8") as fh:
            return json.load(fh)
    except OSError:
        print("no gates.json: run `gates.py init` first", file=sys.stderr)
        raise SystemExit(2)


def expand(cmd: str, root: str, pm: str, port: int) -> str:
    runner = {"npm": "npm", "pnpm": "pnpm", "yarn": "yarn", "bun": "bun"}.get(pm, "npm")
    return (cmd.replace("{pm}", runner).replace("{python}", sys.executable).replace("{skills}", SKILLS_DIR).replace("{root}", root).replace("{port}", str(port)))


def free_port() -> int:
    import socket
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def run_cmd(cmd: str, root: str, timeout: int) -> dict:
    start = time.time()
    try:
        proc = subprocess.run(cmd, shell=True, cwd=root, capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="replace")
        tail = (proc.stdout + "\n" + proc.stderr).strip().splitlines()[-40:]
        return {"status": "pass" if proc.returncode == 0 else "fail", "code": proc.returncode, "seconds": round(time.time() - start, 1), "tail": tail}
    except subprocess.TimeoutExpired:
        return {"status": "timeout", "seconds": round(time.time() - start, 1), "tail": ["timed out"]}


def start_server(config: dict, root: str, pm: str, port: int):
    cmd = expand(config.get("server_command", "{pm} run start -- -p {port}"), root, pm, port)
    proc = subprocess.Popen(cmd, shell=True, cwd=root, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    import urllib.request
    for _ in range(60):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=2)
            return proc
        except Exception:
            time.sleep(1)
    proc.terminate()
    return None


def cmd_run(a: argparse.Namespace) -> int:
    root = os.path.abspath(a.root)
    config = load_config(root)
    pm = config.get("package_manager", "npm")
    gates = [g for g in config["gates"] if not a.only or g["id"] in a.only]
    if not gates:
        print("no gate selected", file=sys.stderr)
        return 2
    port = free_port()
    server = None
    results = []
    try:
        for g in gates:
            res = {"id": g["id"], "title": g.get("title", g["id"]), "required": g.get("required", True)}
            if g.get("needs_server"):
                if server is None:
                    server = start_server(config, root, pm, port)
                if server is None:
                    results.append({**res, "status": "skipped", "seconds": 0, "tail": ["could not start the production server (build first?)"]})
                    continue
            results.append({**res, **run_cmd(expand(g["cmd"], root, pm, port), root, g.get("timeout", 1800))})
    finally:
        if server is not None:
            server.terminate()
    failed = [r["id"] for r in results if r["required"] and r["status"] in ("fail", "timeout")]
    state = os.path.join(root, STATE)
    os.makedirs(state, exist_ok=True)
    report = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "ok": not failed, "failed_required": failed, "gates": results}
    with open(os.path.join(state, "gates-report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    history_path = os.path.join(state, "gates-history.jsonl")
    with open(history_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"time": report["time"], "failed": sorted(failed)}) + "\n")
    for r in results:
        print(f"[{ {'pass': 'PASS', 'fail': 'FAIL', 'timeout': 'TIME', 'skipped': 'skip'}[r['status']] }] {r['id']:<10} {'req' if r['required'] else 'opt'}  {r['seconds']:>6}s  {r['title']}")
    for r in results:
        if r["status"] in ("fail", "timeout"):
            print(f"\n--- {r['id']} ({'required' if r['required'] else 'optional'}, last lines) ---")
            print("\n".join(r["tail"][-25:]))
    if not failed:
        print("\nALL REQUIRED GATES PASSED")
        return 0
    with open(history_path, encoding="utf-8") as fh:
        history = [json.loads(line) for line in fh if line.strip()]
    stall = config.get("stall_after", 3)
    recent = [h["failed"] for h in history[-stall:]]
    if len(recent) == stall and all(r == recent[0] and r for r in recent):
        print(f"\nSTALLED: the same failing set {recent[0]} for {stall} runs in a row. Change strategy (smaller step, different approach, critic/architect consult).")
        return 3
    print("\nFAILED: " + ", ".join(failed))
    return 1


def cmd_list(a: argparse.Namespace) -> int:
    for g in load_config(os.path.abspath(a.root))["gates"]:
        print(f"{g['id']:<10} {'required' if g.get('required', True) else 'optional':<9} {g['title']}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Quality gates for a Next.js project with stall detection")
    sub = ap.add_subparsers(dest="command", required=True)
    for name, fn in (("init", cmd_init), ("run", cmd_run), ("list", cmd_list)):
        p = sub.add_parser(name)
        p.add_argument("--root", default=".")
        if name == "run":
            p.add_argument("--only", nargs="*")
        p.set_defaults(fn=fn)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
