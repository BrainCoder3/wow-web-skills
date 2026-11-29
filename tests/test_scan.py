"""Tests for skills/wow-verify/scripts/scan.py (fixtures: a vibe-coded site and a clean one)."""
import contextlib
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("wow_scan", os.path.join(ROOT, "skills/wow-verify/scripts/scan.py"))
scan = importlib.util.module_from_spec(spec)
sys.modules["wow_scan"] = scan
spec.loader.exec_module(scan)
FIX = os.path.join(ROOT, "tests", "fixtures")


def rules(project):
    return {f.rule for f in scan.scan(os.path.join(FIX, project))}


class SlopSiteTests(unittest.TestCase):
    def test_every_vibe_coded_tell_is_found(self):
        found = rules("slop_site")
        for rule in ("DSG001", "DSG002", "DSG003", "DSG004", "DSG005", "DSG006", "DSG007", "DSG008", "DSG009", "DSG012",
                     "A11Y001", "A11Y002", "A11Y004", "A11Y005", "A11Y006", "A11Y008",
                     "SEC001", "SEC002", "SEC003", "SEC004", "SEC005", "SEC006", "SEC007", "SEC008", "SEC009", "SEC010", "SEC011", "SEC012", "SEC014", "SEC015", "SEC017",
                     "PERF001", "PERF003", "PERF004", "PERF005", "PERF006", "ARCH003", "ARCH005"):
            self.assertIn(rule, found, rule)

    def test_score_is_low_and_grade_reflects_it(self):
        total, by_cat = scan.score(scan.scan(os.path.join(FIX, "slop_site")))
        self.assertLess(total, 60)
        self.assertEqual(scan.grade(total), "F" if total < 55 else "D")
        self.assertLess(by_cat["security"][1], 30)

    def test_exit_code_and_json(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = scan.main([os.path.join(FIX, "slop_site"), "--json"])
        self.assertEqual(code, 1)
        data = json.loads(out.getvalue())
        self.assertTrue(any(f["rule"] == "SEC005" for f in data["findings"]))
        self.assertIn("security", data["categories"])


class CleanSiteTests(unittest.TestCase):
    def test_clean_site_has_no_finding_at_all(self):
        self.assertEqual([(f.rule, f.path) for f in scan.scan(os.path.join(FIX, "clean_site"))], [])

    def test_clean_site_scores_100_and_exits_0(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = scan.main([os.path.join(FIX, "clean_site"), "--fail-on", "LOW"])
        self.assertEqual(code, 0)
        self.assertIn("100/100", out.getvalue())


class RuleDetailTests(unittest.TestCase):
    def make(self, files):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for rel, text in files.items():
            path = os.path.join(tmp.name, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
        return tmp.name

    def test_sanitised_inner_html_is_not_flagged(self):
        root = self.make({"app/page.tsx": "import DOMPurify from 'isomorphic-dompurify'\nexport default function P({h}:{h:string}){return <div dangerouslySetInnerHTML={{__html: DOMPurify.sanitize(h)}} />}\n"})
        self.assertNotIn("SEC001", {f.rule for f in scan.scan(root)})

    def test_json_ld_is_not_flagged(self):
        root = self.make({"app/page.tsx": "export default function P(){return <script type=\"application/ld+json\" dangerouslySetInnerHTML={{__html: JSON.stringify({a:1})}} />}\n"})
        self.assertNotIn("SEC001", {f.rule for f in scan.scan(root)})

    def test_action_with_session_check_passes_and_without_fails(self):
        good = self.make({"app/a.ts": "'use server'\nimport {verifySession} from '@/lib/dal'\nexport async function f(){ await verifySession() }\n"})
        bad = self.make({"app/a.ts": "'use server'\nexport async function f(){ return 1 }\n"})
        self.assertNotIn("SEC005", {f.rule for f in scan.scan(good)})
        self.assertIn("SEC005", {f.rule for f in scan.scan(bad)})

    def test_env_file_ignored_by_gitignore_is_not_flagged(self):
        root = self.make({".env": "A=1\n", ".gitignore": ".env\n"})
        self.assertNotIn("SEC011", {f.rule for f in scan.scan(root)})

    def test_unsafe_eval_only_in_development_is_accepted(self):
        root = self.make({"next.config.mjs": "const isDev = process.env.NODE_ENV === 'development'\nconst csp = `script-src 'self'${isDev ? \" 'unsafe-eval'\" : ''}`\n"})
        self.assertNotIn("SEC016", {f.rule for f in scan.scan(root)})

    def test_next_font_pairing_is_not_flagged_but_inter_alone_is(self):
        pair = self.make({"app/layout.tsx": "import { Inter, Fraunces } from 'next/font/google'\nexport const metadata={title:'x',description:'y'}\nexport default function L(){return <html lang='en'/>}\n"})
        solo = self.make({"app/layout.tsx": "import { Inter } from 'next/font/google'\nexport const metadata={title:'x',description:'y'}\nexport default function L(){return <html lang='en'/>}\n"})
        self.assertNotIn("DSG003", {f.rule for f in scan.scan(pair)})
        self.assertIn("DSG003", {f.rule for f in scan.scan(solo)})

    def test_redirect_with_validation_is_accepted(self):
        root = self.make({"app/r.ts": "export function go(searchParams){ const n = searchParams.get('next'); if (!n.startsWith('/')) return; redirect(searchParams.get('next')) }\n"})
        self.assertNotIn("SEC012", {f.rule for f in scan.scan(root)})

    def test_bad_usage_exit_code(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(scan.main(["/nonexistent/dir"]), 2)


if __name__ == "__main__":
    unittest.main()
