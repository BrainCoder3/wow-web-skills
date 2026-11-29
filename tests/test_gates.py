"""Tests for skills/wow-build/scripts/gates.py"""
import contextlib
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("wow_gates", os.path.join(ROOT, "skills/wow-build/scripts/gates.py"))
gates = importlib.util.module_from_spec(spec)
sys.modules["wow_gates"] = gates
spec.loader.exec_module(gates)


def quiet(fn, *a):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = fn(*a)
    return code, out.getvalue()


class GatesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def config(self):
        with open(os.path.join(self.root, ".wow-build", "gates.json"), encoding="utf-8") as fh:
            return json.load(fh)

    def test_init_needs_a_package_json(self):
        code, out = quiet(gates.main, ["init", "--root", self.root])
        self.assertEqual(code, 2)

    def test_init_detects_scripts_and_package_manager(self):
        self.write("package.json", json.dumps({"scripts": {"lint": "eslint .", "build": "next build", "test": "vitest run", "typecheck": "tsc --noEmit"}}))
        self.write("pnpm-lock.yaml", "")
        code, _ = quiet(gates.main, ["init", "--root", self.root])
        self.assertEqual(code, 0)
        cfg = self.config()
        self.assertEqual(cfg["package_manager"], "pnpm")
        ids = [g["id"] for g in cfg["gates"]]
        self.assertEqual(ids[:4], ["typecheck", "lint", "test", "build"])
        self.assertIn("scan", ids)
        self.assertFalse(next(g for g in cfg["gates"] if g["id"] == "browser")["required"])
        self.assertIn("gates-report.json", open(os.path.join(self.root, ".wow-build", ".gitignore")).read())

    def test_run_passes_and_fails_with_exit_codes(self):
        self.write("package.json", "{}")
        os.makedirs(os.path.join(self.root, ".wow-build"))
        ok = {"id": "ok", "title": "ok", "cmd": f'"{sys.executable}" -c "print(1)"', "required": True}
        bad = {"id": "bad", "title": "bad", "cmd": f'"{sys.executable}" -c "import sys; sys.exit(3)"', "required": True}
        optional_bad = {"id": "opt", "title": "opt", "cmd": f'"{sys.executable}" -c "import sys; sys.exit(1)"', "required": False}
        with open(os.path.join(self.root, ".wow-build", "gates.json"), "w", encoding="utf-8") as fh:
            json.dump({"gates": [ok, optional_bad]}, fh)
        code, out = quiet(gates.main, ["run", "--root", self.root])
        self.assertEqual(code, 0, out)
        with open(os.path.join(self.root, ".wow-build", "gates.json"), "w", encoding="utf-8") as fh:
            json.dump({"gates": [ok, bad], "stall_after": 3}, fh)
        code, out = quiet(gates.main, ["run", "--root", self.root])
        self.assertEqual(code, 1)
        self.assertIn("bad", out)

    def test_stall_is_detected_after_three_identical_failures(self):
        self.write("package.json", "{}")
        os.makedirs(os.path.join(self.root, ".wow-build"))
        bad = {"id": "bad", "title": "bad", "cmd": f'"{sys.executable}" -c "import sys; sys.exit(1)"', "required": True}
        with open(os.path.join(self.root, ".wow-build", "gates.json"), "w", encoding="utf-8") as fh:
            json.dump({"gates": [bad], "stall_after": 3}, fh)
        codes = [quiet(gates.main, ["run", "--root", self.root])[0] for _ in range(3)]
        self.assertEqual(codes, [1, 1, 3])

    def test_scan_gate_uses_the_bundled_scanner_when_not_copied(self):
        self.write("package.json", "{}")
        gate = next(g for g in gates.default_gates(self.root) if g["id"] == "scan")
        self.assertIn("{skills}/wow-verify/scripts/scan.py", gate["cmd"])


if __name__ == "__main__":
    unittest.main()
