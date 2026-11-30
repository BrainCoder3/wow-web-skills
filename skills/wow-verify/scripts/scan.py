#!/usr/bin/env python3
"""wow scan: static review of a Next.js (App Router) project for the things that make a site look vibe-coded, feel broken or be unsafe.

    python scan.py <project-dir> [--fail-on HIGH|MEDIUM|LOW] [--json] [--verbose]

Five categories, each scored 0-100: Design originality, Accessibility, Security, Performance, Code quality.
It is a HEURISTIC scanner (regex + light structure): every finding must be confirmed by reading the code and, for design, by LOOKING at the
rendered page (skills/wow-verify). A clean scan is not proof of a beautiful or secure site.

Exit codes: 0 = no finding at or above --fail-on (default MEDIUM) | 1 = findings | 2 = bad usage.
Stdlib only, Python 3.9+.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, field
from typing import Callable, Optional

VERSION = "1.0.0"
SEV_ORDER = {"HIGH": 3, "MEDIUM": 2, "LOW": 1, "INFO": 0}
SKIP_DIRS = {"node_modules", ".next", ".git", "dist", "build", "out", "coverage", ".turbo", ".vercel", "playwright-report", "test-results", ".wow-build"}
CODE_EXT = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs")
STYLE_EXT = (".css", ".scss")
TEXT_EXT = CODE_EXT + STYLE_EXT + (".md", ".mdx", ".json", ".html")

# id -> (severity, category, title, advice)
RULES = {
    # --- design originality (the "vibe coded" tells) ---------------------------------------------------------------------
    "DSG001": ("MEDIUM", "design", "Default blue/indigo-to-purple gradient (the #1 AI tell)", "Derive the accent from the brand/art direction (OKLCH tokens); use one confident hue, flat or a subtle same-hue tonal ramp."),
    "DSG002": ("LOW", "design", "Gradient headline text (bg-clip-text + transparent)", "Use solid, high-contrast type; spend the effect budget on one signature moment, not on every heading."),
    "DSG003": ("MEDIUM", "design", "Single default typeface (Inter/Roboto/Poppins/Arial only)", "Choose a deliberate pairing: one distinctive display face + one clean text face (next/font), with a real type scale."),
    "DSG004": ("MEDIUM", "design", "Generic marketing buzzwords / filler openers in copy", "Replace with a concrete claim: who it is for, the problem, the measurable outcome, in words only this product could use."),
    "DSG005": ("LOW", "design", "Emoji used as icons/bullets in headings or lists", "Use a consistent icon set (one stroke width) or typography; no emoji bullets."),
    "DSG006": ("HIGH", "design", "Placeholder content left in (lorem ipsum, Acme, John Doe, Your Company, Feature One)", "Write real content; placeholders must never ship."),
    "DSG007": ("LOW", "design", "Three identical cards in an equal grid (flat hierarchy)", "Give the content hierarchy: one dominant item, varied sizes, asymmetry, editorial rhythm."),
    "DSG008": ("HIGH", "design", "Create-Next-App default metadata/title/favicon left in", "Write a specific <title>, description, Open Graph image, icons."),
    "DSG009": ("LOW", "design", "Random stock/placeholder image services (unsplash random, picsum, placehold)", "Use real product screenshots, owned photography or purposeful illustration."),
    "DSG010": ("LOW", "design", "Em-dash confetti in copy", "Use em-dashes sparingly; vary sentence rhythm."),
    "DSG011": ("LOW", "design", "Identical fade-in-on-scroll motion repeated everywhere", "Tie motion to meaning (state change, orientation, feedback); vary timing; one signature sequence."),
    "DSG012": ("LOW", "design", "Boilerplate assets left in /public (next.svg, vercel.svg...)", "Delete unused boilerplate; ship real brand assets."),
    "DSG013": ("MEDIUM", "design", "No design tokens (no CSS variables/theme for color, type scale, spacing)", "Define tokens once (colors in OKLCH, fluid type scale, spacing, radii, motion) and use only tokens."),
    "DSG014": ("LOW", "design", "Hedging/AI-style phrasing in copy ('may help', 'can potentially', 'in today's fast-paced')", "Take a position; state the benefit plainly."),
    # --- accessibility ------------------------------------------------------------------------------------------------------
    "A11Y001": ("HIGH", "a11y", "Image without alt text", "Meaningful alt for content images, alt=\"\" for decorative ones."),
    "A11Y002": ("MEDIUM", "a11y", "Focus outline removed without a visible replacement", "Keep or restyle :focus-visible (>= 3:1 contrast, 2px+)."),
    "A11Y003": ("HIGH", "a11y", "Zoom disabled (user-scalable=no / maximum-scale=1)", "Never block pinch-zoom (WCAG 1.4.4)."),
    "A11Y004": ("MEDIUM", "a11y", "Clickable div/span without role, key handler or tabIndex", "Use <button>/<a>; if not possible add role, tabIndex and keyboard handlers."),
    "A11Y005": ("MEDIUM", "a11y", "<html> without lang attribute", "Set lang on <html> in the root layout."),
    "A11Y006": ("MEDIUM", "a11y", "Animations present but no prefers-reduced-motion handling", "Honor prefers-reduced-motion: reduce (CSS media query or useReducedMotion)."),
    "A11Y007": ("LOW", "a11y", "Positive tabIndex", "Use tabIndex 0 or -1 only; fix DOM order instead."),
    "A11Y008": ("LOW", "a11y", "Icon-only button/link without accessible name", "Add aria-label or visually hidden text."),
    "A11Y009": ("MEDIUM", "a11y", "Skip link uses visually-hidden: it never becomes visible on focus", "Use a skip-link style that un-clips on :focus-visible and give <main> tabIndex={-1} (WCAG 2.4.1/2.4.7)."),
    # --- security ---------------------------------------------------------------------------------------------------------
    "SEC001": ("HIGH", "security", "dangerouslySetInnerHTML without sanitisation", "Render text via React; if HTML is unavoidable sanitise with a vetted library on the server and keep a strict CSP."),
    "SEC002": ("HIGH", "security", "Secret-looking value exposed through NEXT_PUBLIC_", "NEXT_PUBLIC_ values are shipped to every browser; keep secrets server-side."),
    "SEC003": ("HIGH", "security", "Auth token/credential stored in localStorage/sessionStorage", "Use httpOnly, Secure, SameSite cookies set by the server."),
    "SEC004": ("HIGH", "security", "eval / new Function / document.write", "Remove; these defeat CSP and invite XSS."),
    "SEC005": ("HIGH", "security", "Server Action ('use server') without an authorisation check", "A Server Action is a public POST endpoint: validate input and verify session + resource ownership inside the action (data access layer)."),
    "SEC006": ("MEDIUM", "security", "Route handler with mutating verb and no auth/validation evidence", "Treat route.ts as a public API: authenticate, authorise the object, validate with a schema, rate limit."),
    "SEC007": ("MEDIUM", "security", "No security headers / CSP configured (next.config headers() or proxy)", "Set CSP (nonce or hash based), HSTS, X-Content-Type-Options, frame-ancestors, Referrer-Policy, Permissions-Policy."),
    "SEC008": ("MEDIUM", "security", "productionBrowserSourceMaps enabled", "Do not publish source maps in production."),
    "SEC009": ("MEDIUM", "security", "images.remotePatterns/domains too broad or dangerouslyAllowLocalIP", "Allow explicit hosts/paths only; never allow local IPs."),
    "SEC010": ("LOW", "security", "Insecure http:// URL in code", "Use https."),
    "SEC011": ("HIGH", "security", "Secret/credential committed (env file or key pattern)", "Remove, rotate, load from the environment, add to .gitignore."),
    "SEC012": ("MEDIUM", "security", "Redirect target taken from user input without allow-list", "Validate against same-origin relative paths or an allow-list (open redirect)."),
    "SEC013": ("MEDIUM", "security", "Server-side fetch of a user-controlled URL (SSRF risk)", "Allow-list hosts, resolve and block private ranges, set timeouts and size caps."),
    "SEC014": ("LOW", "security", "target=\"_blank\" without rel=\"noopener noreferrer\"", "Add rel=\"noopener noreferrer\"."),
    "SEC015": ("MEDIUM", "security", "Cookie set without httpOnly/secure/sameSite", "Set httpOnly: true, secure: true, sameSite: 'lax' (or 'strict')."),
    "SEC016": ("MEDIUM", "security", "CSP allows 'unsafe-eval' or wildcard sources in production", "Use nonce/hash + 'strict-dynamic'; 'unsafe-eval' only in development."),
    "SEC017": ("MEDIUM", "security", "Wildcard CORS (Access-Control-Allow-Origin: *) or allowedOrigins wildcard", "List exact origins; never wildcard with credentials."),
    "SEC018": ("LOW", "security", "Sensitive module without the server-only guard", "import 'server-only' in modules that touch secrets/DB so they can never reach a Client Component."),
    "SEC019": ("MEDIUM", "security", "Client IP taken from the leftmost x-forwarded-for value (client-controlled)", "Use the platform's trusted client-IP header or the right-most trusted hop; never key a rate limit on a spoofable header; never share an 'unknown' bucket."),
    "SEC020": ("HIGH", "security", "FormData spread into a strict schema without removing the framework $ACTION_ fields", "Next.js adds hidden $ACTION_* inputs on hard page loads: drop keys starting with $ACTION_ (or pick an allow-list) before z.strictObject, and test the form after a hard page load in a real browser."),
    # --- performance ------------------------------------------------------------------------------------------------------------
    "PERF001": ("LOW", "perf", "Raw <img> instead of next/image", "Use next/image (sizes, priority for LCP, modern formats)."),
    "PERF002": ("LOW", "perf", "Fonts loaded from a <link>/@import instead of next/font", "Use next/font (self-hosted, no layout shift)."),
    "PERF003": ("MEDIUM", "perf", "'use client' on a layout/page (turns the whole subtree into client JS)", "Keep layouts/pages as Server Components; push 'use client' down to small interactive leaves."),
    "PERF004": ("LOW", "perf", "Heavy library import (moment, full lodash)", "Use date-fns/Intl or per-method imports."),
    "PERF005": ("LOW", "perf", "Client-side data fetch in useEffect for initial render data", "Fetch in a Server Component or with a data library with caching."),
    "PERF006": ("LOW", "perf", "Animating layout properties (width/height/top/left) in CSS keyframes/transitions", "Animate transform and opacity only."),
    "PERF007": ("MEDIUM", "perf", "generateStaticParams on a closed set without dynamicParams = false", "Unknown slugs would be rendered and cached forever (render amplification): export const dynamicParams = false."),
    # --- code quality --------------------------------------------------------------------------------------------------------------
    "ARCH001": ("LOW", "code", "File longer than 400 lines", "Split by responsibility (feature folder: ui / hooks / server / types)."),
    "ARCH002": ("LOW", "code", "Many 'any' types", "Type the data (zod schemas + inferred types)."),
    "ARCH003": ("LOW", "code", "console.log left in source", "Use a logger or remove."),
    "ARCH004": ("LOW", "code", "TODO/FIXME/HACK markers", "Resolve or ticket them before release."),
    "ARCH005": ("MEDIUM", "code", "No error/loading/not-found boundaries in the App Router", "Add error.tsx, loading.tsx and not-found.tsx so failures and waits are designed states."),
}
CATEGORIES = [("design", "Design originality"), ("a11y", "Accessibility"), ("security", "Security"), ("perf", "Performance"), ("code", "Code quality")]
PENALTY = {"HIGH": 10, "MEDIUM": 4, "LOW": 1, "INFO": 0}


@dataclass
class Finding:
    rule: str
    path: str
    line: int
    snippet: str = ""

    @property
    def severity(self) -> str:
        return RULES[self.rule][0]


@dataclass
class Project:
    root: str
    files: dict = field(default_factory=dict)      # rel path -> text

    def code_files(self):
        return {p: t for p, t in self.files.items() if p.endswith(CODE_EXT)}


def read_project(root: str) -> Project:
    proj = Project(root=root)
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in SKIP_DIRS and not d.startswith(".git")]
        for f in fn:
            if f.endswith(TEXT_EXT) or f.startswith(".env") or f == ".gitignore":
                full = os.path.join(dp, f)
                try:
                    if os.path.getsize(full) > 1_500_000:
                        continue
                    with open(full, encoding="utf-8", errors="replace") as fh:
                        proj.files[os.path.relpath(full, root).replace("\\", "/")] = fh.read()
                except OSError:
                    pass
    return proj


def line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def regex_rule(rule: str, pattern: str, flags: int = 0, only: Optional[Callable[[str], bool]] = None, skip_tests: bool = True):
    rx = re.compile(pattern, flags)

    def run(proj: Project) -> list:
        out = []
        for path, text in proj.files.items():
            if only and not only(path):
                continue
            if skip_tests and _is_test(path):
                continue
            for m in rx.finditer(text):
                out.append(Finding(rule, path, line_of(text, m.start()), text[m.start(): m.start() + 90].splitlines()[0]))
        return out

    return run


def _is_test(path: str) -> bool:
    return bool(re.search(r"(^|/)(__tests__|tests?|e2e|fixtures|stories)/|\.(test|spec|stories)\.[jt]sx?$", path))


def _is_code(path: str) -> bool:
    return path.endswith(CODE_EXT)


def _is_ui(path: str) -> bool:
    return path.endswith((".tsx", ".jsx", ".mdx", ".md", ".css", ".scss")) or "/app/" in "/" + path


def _app_dir(path: str) -> bool:
    return bool(re.match(r"^(src/)?app/", path))


# --------------------------------------------------------------------------------------------------------------------------------------
# rule implementations
# --------------------------------------------------------------------------------------------------------------------------------------
BUZZ = [
    "seamless", "robust", "cutting-edge", "cutting edge", "future-ready", "best-in-class", "unlock the", "elevate your", "supercharge", "revolutionize",
    "game-changer", "game changing", "next-generation", "next generation", "world-class", "state-of-the-art", "empower your", "take your .* to the next level",
    "build the future", "all-in-one platform", "scale without limits", "streamline your", "harness the power", "unleash",
]
HEDGE = ["in today's fast-paced", "in today’s fast-paced", "in the ever-evolving", "a rich tapestry", "the landscape of", "may help you", "can potentially", "delve into", "navigate the complexities"]


def copy_text(text: str) -> list:
    """JSX text and string literals that look like prose (rough)."""
    chunks = re.findall(r">\s*([^<>{}\n][^<>{}]{12,})\s*<", text)
    chunks += re.findall(r"(?:title|description|subtitle|heading|tagline|text|label|cta)\s*[:=]\s*[\"'`]([^\"'`\n]{12,})[\"'`]", text, re.I)
    return chunks


def rule_buzzwords(proj: Project) -> list:
    out = []
    buzz = re.compile("|".join(BUZZ), re.I)
    hedge = re.compile("|".join(re.escape(h) for h in HEDGE), re.I)
    for path, text in proj.files.items():
        if _is_test(path) or not (_is_ui(path) and path.endswith((".tsx", ".jsx", ".mdx", ".md", ".ts", ".js"))):
            continue
        for chunk in copy_text(text):
            m = buzz.search(chunk)
            if m:
                out.append(Finding("DSG004", path, line_of(text, text.find(chunk)), chunk[:90]))
            h = hedge.search(chunk)
            if h:
                out.append(Finding("DSG014", path, line_of(text, text.find(chunk)), chunk[:90]))
    return out


def rule_em_dash(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not path.endswith((".tsx", ".jsx", ".mdx", ".md")):
            continue
        prose = " ".join(copy_text(text)) if path.endswith(("sx",)) else text
        if prose.count("—") >= 6:
            out.append(Finding("DSG010", path, 1, f"{prose.count(chr(0x2014))} em-dashes"))
    return out


def rule_fonts(proj: Project) -> list:
    code = proj.code_files()
    families = set()
    for text in code.values():
        families.update(re.findall(r"import\s*\{([^}]*)\}\s*from\s*[\"']next/font/google[\"']", text))
    names = {n.strip().split(" as ")[0].strip() for chunk in families for n in chunk.split(",") if n.strip()}
    local_font = any("next/font/local" in t for t in code.values())
    css_fonts = set()
    for p, t in proj.files.items():
        if p.endswith(STYLE_EXT):
            css_fonts.update(m.strip().strip("'\"") for m in re.findall(r"font-family\s*:\s*([^;}]+)", t) for m in m.split(",")[:1])
    default = {"Inter", "Roboto", "Poppins", "Arial", "Open_Sans", "Open Sans", "Helvetica", "system-ui", "sans-serif", "var(--font-inter)"}
    declared = {n for n in names} | ({c for c in css_fonts if c and not c.startswith("var(")})
    if not declared and not local_font:
        return []   # nothing declared at all: DSG013/other rules or the browser default will show it
    distinct = {d for d in declared if d not in {"inherit", "sans-serif", "serif", "monospace"}}
    if local_font or len(distinct) >= 2:
        return []
    if distinct and distinct <= default | {"Inter"}:
        layout = next((p for p in proj.files if re.match(r"^(src/)?app/layout\.[tj]sx?$", p)), "app/layout.tsx")
        return [Finding("DSG003", layout, 1, "fonts: " + ", ".join(sorted(distinct)))]
    return []


def rule_tokens(proj: Project) -> list:
    css = [t for p, t in proj.files.items() if p.endswith(STYLE_EXT)]
    tailwind_cfg = any(re.search(r"tailwind\.config|@theme", p + t[:2000]) for p, t in proj.files.items() if p.endswith((".ts", ".js", ".mjs", ".css")))
    vars_declared = sum(len(re.findall(r"--[a-z0-9-]+\s*:", t)) for t in css)
    if not css and not tailwind_cfg:
        return []
    if vars_declared >= 12 or ("@theme" in " ".join(css) and vars_declared >= 6):
        return []
    return [Finding("DSG013", "app/globals.css", 1, f"{vars_declared} CSS variables declared")]


def rule_three_cards(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not path.endswith((".tsx", ".jsx")):
            continue
        for m in re.finditer(r"grid-cols-3|repeat\(3,\s*1fr\)|lg:grid-cols-3|md:grid-cols-3", text):
            window = text[m.start(): m.start() + 2500]
            tags = re.findall(r"<([A-Z][A-Za-z]+)[\s>]", window)
            if tags and max(tags.count(t) for t in set(tags)) >= 3 and "col-span" not in window and "row-span" not in window:
                out.append(Finding("DSG007", path, line_of(text, m.start()), "equal 3-column card grid"))
                break
    return out


def rule_fade_in(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not path.endswith((".tsx", ".jsx")):
            continue
        n = len(re.findall(r"initial=\{\{\s*opacity:\s*0", text)) + len(re.findall(r"animate-(?:fade-in|fadeIn)|data-aos=", text))
        if n >= 6:
            out.append(Finding("DSG011", path, 1, f"{n} identical fade-in animations"))
    return out


def rule_boilerplate_public(proj: Project) -> list:
    out = []
    pub = [p for p in proj.files if False]
    root = proj.root
    for name in ("next.svg", "vercel.svg", "file.svg", "globe.svg", "window.svg"):
        if os.path.exists(os.path.join(root, "public", name)):
            out.append(Finding("DSG012", f"public/{name}", 1, "boilerplate asset"))
    return out


def rule_default_metadata(proj: Project) -> list:
    out = []
    pat = re.compile(r"Create Next App|Generated by create next app", re.I)
    for path, text in proj.files.items():
        if _is_code(path) and not _is_test(path):
            for m in pat.finditer(text):
                out.append(Finding("DSG008", path, line_of(text, m.start()), m.group(0)))
    layout = next((t for p, t in proj.files.items() if re.match(r"^(src/)?app/layout\.[tj]sx?$", p)), None)
    if layout is not None and "metadata" not in layout and "generateMetadata" not in layout:
        out.append(Finding("DSG008", "app/layout.tsx", 1, "root layout exports no metadata"))
    elif layout is not None and "description" not in layout and "openGraph" not in layout:
        out.append(Finding("DSG008", "app/layout.tsx", 1, "metadata has no description/openGraph"))
    return out


def rule_reduced_motion(proj: Project) -> list:
    anim = False
    reduced = False
    for path, text in proj.files.items():
        if _is_test(path):
            continue
        if re.search(r"@keyframes|framer-motion|from [\"']motion|gsap|animate-|transition:|useScroll|IntersectionObserver", text):
            anim = True
        if re.search(r"prefers-reduced-motion|useReducedMotion|motion-reduce", text):
            reduced = True
    return [Finding("A11Y006", "app/globals.css", 1, "animation without reduced-motion handling")] if anim and not reduced else []


def rule_focus(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not path.endswith(CODE_EXT + STYLE_EXT):
            continue
        if re.search(r"outline\s*:\s*(none|0)\b|outline-none|focus:outline-none", text):
            if not re.search(r"focus-visible|focus:ring|ring-|focus:border|:focus-visible", text):
                m = re.search(r"outline\s*:\s*(none|0)\b|outline-none", text)
                out.append(Finding("A11Y002", path, line_of(text, m.start()), m.group(0)))
    return out


def rule_img_alt(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not path.endswith((".tsx", ".jsx", ".mdx")):
            continue
        for m in re.finditer(r"<(img|Image)\b([^>]*?)(/?>)", text, re.S):
            if not re.search(r"\balt\s*=", m.group(2)) and "{...props}" not in m.group(2) and "{...rest}" not in m.group(2):
                out.append(Finding("A11Y001", path, line_of(text, m.start()), m.group(0)[:80].replace("\n", " ")))
    return out


def rule_clickable_div(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not path.endswith((".tsx", ".jsx")):
            continue
        for m in re.finditer(r"<(div|span|li|p)\b([^>]*?)onClick=", text, re.S):
            attrs = text[m.start(): m.start() + 400]
            if not re.search(r"role=|tabIndex|onKeyDown|onKeyUp", attrs.split(">")[0]):
                out.append(Finding("A11Y004", path, line_of(text, m.start()), "clickable <%s> without role/keyboard" % m.group(1)))
    return out


def rule_icon_button(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not path.endswith((".tsx", ".jsx")):
            continue
        for m in re.finditer(r"<(button|a)\b([^>]*)>\s*(<(?:svg|[A-Z][A-Za-z]*Icon|Icon)\b[^>]*/?>(?:\s*</svg>)?)\s*</\1>", text, re.S):
            if not re.search(r"aria-label|aria-labelledby|title=|sr-only", m.group(0)):
                out.append(Finding("A11Y008", path, line_of(text, m.start()), "icon-only <%s> without name" % m.group(1)))
    return out


def rule_html_lang(proj: Project) -> list:
    layout = [(p, t) for p, t in proj.files.items() if re.match(r"^(src/)?app/layout\.[tj]sx?$", p)]
    return [Finding("A11Y005", p, line_of(t, t.find("<html")), "<html> without lang") for p, t in layout if "<html" in t and not re.search(r"<html[^>]*\blang=", t)]


def rule_innerhtml(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not _is_code(path):
            continue
        for m in re.finditer(r"dangerouslySetInnerHTML", text):
            if re.search(r"sanitize|DOMPurify|sanitizeHtml|xss\(|JSON\.stringify|ld\+json", text):
                continue
            out.append(Finding("SEC001", path, line_of(text, m.start()), "dangerouslySetInnerHTML"))
    return out


def rule_public_env(proj: Project) -> list:
    out = []
    rx = re.compile(r"NEXT_PUBLIC_[A-Z0-9_]*(SECRET|PRIVATE|PASSWORD|TOKEN|API_KEY|SERVICE_ROLE|DATABASE_URL)[A-Z0-9_]*")
    for path, text in proj.files.items():
        if _is_test(path):
            continue
        for m in rx.finditer(text):
            if path.endswith(".example") or path.endswith("env.example"):
                continue
            out.append(Finding("SEC002", path, line_of(text, m.start()), m.group(0)))
    return out


def rule_secrets(proj: Project) -> list:
    out = []
    key_rx = re.compile(r"(AKIA[0-9A-Z]{16}|sk_live_[0-9a-zA-Z]{16,}|ghp_[0-9A-Za-z]{30,}|xox[baprs]-[0-9A-Za-z-]{20,}|-----BEGIN (?:RSA |EC )?PRIVATE KEY-----)")
    for path, text in proj.files.items():
        base = os.path.basename(path)
        if base.startswith(".env") and not base.endswith((".example", ".sample", ".template")) and re.search(r"^[A-Z0-9_]+=\S+", text, re.M):
            gi = proj.files.get(".gitignore", "")
            if not re.search(r"^\s*\.env", gi, re.M):
                out.append(Finding("SEC011", path, 1, "env file with values and not in .gitignore"))
        if _is_test(path) or path.endswith((".md",)):
            continue
        for m in key_rx.finditer(text):
            out.append(Finding("SEC011", path, line_of(text, m.start()), m.group(0)[:12] + "..."))
    return out


def rule_token_storage(proj: Project) -> list:
    out = []
    rx = re.compile(r"(localStorage|sessionStorage)\.setItem\(\s*[\"'`][^\"'`]*(token|jwt|auth|session|password|secret|credential)[^\"'`]*[\"'`]", re.I)
    for path, text in proj.files.items():
        if _is_test(path) or not _is_code(path):
            continue
        for m in rx.finditer(text):
            out.append(Finding("SEC003", path, line_of(text, m.start()), m.group(0)[:80]))
    return out


AUTH_EVIDENCE = re.compile(r"\b(verifySession|getSession|auth\(|requireUser|requireAuth|currentUser|getCurrentUser|getUser\(|requireSession|assertAuth|withAuth|authorize\(|checkPermission|can\(|safeAction|authedAction|ensureAuthenticated|verifyAccess|getServerSession|cookies\(\)\.get)", re.I)
VALIDATION_EVIDENCE = re.compile(r"\b(z\.|zod|safeParse|\.parse\(|valibot|yup|schema)", re.I)


def rule_server_actions(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not _is_code(path):
            continue
        if not re.search(r"^\s*[\"']use server[\"']", text, re.M) and not re.search(r"async function [A-Za-z0-9_]+\([^)]*\)\s*\{\s*[\"']use server[\"']", text):
            continue
        if AUTH_EVIDENCE.search(text):
            continue
        if re.search(r"(public|newsletter|contact|subscribe|login|signup|register)", path, re.I) and VALIDATION_EVIDENCE.search(text):
            continue      # intentionally public actions still need validation (checked by evidence of a schema)
        m = re.search(r"[\"']use server[\"']", text)
        out.append(Finding("SEC005", path, line_of(text, m.start()), "'use server' without auth evidence"))
    return out


def rule_route_handlers(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not re.search(r"(^|/)route\.[tj]s$", path):
            continue
        if not re.search(r"export\s+(async\s+)?function\s+(POST|PUT|PATCH|DELETE)|export\s+const\s+(POST|PUT|PATCH|DELETE)", text):
            continue
        if AUTH_EVIDENCE.search(text) or re.search(r"signature|verifyWebhook|hmac|timingSafeEqual", text, re.I):
            if VALIDATION_EVIDENCE.search(text) or re.search(r"signature|hmac", text, re.I):
                continue
        out.append(Finding("SEC006", path, 1, "mutating route handler without auth+validation evidence"))
    return out


def rule_headers(proj: Project) -> list:
    cfg = [t for p, t in proj.files.items() if re.match(r"^next\.config\.(js|mjs|ts|cjs)$", p)]
    has_proxy = any(re.match(r"^(src/)?(proxy|middleware)\.[tj]s$", p) and "Content-Security-Policy" in t for p, t in proj.files.items())
    has_headers = any("headers()" in t and ("Content-Security-Policy" in t or "X-Content-Type-Options" in t or "Strict-Transport-Security" in t) for t in cfg)
    if proj.code_files() and not (has_proxy or has_headers):
        return [Finding("SEC007", "next.config.mjs", 1, "no security headers / CSP found")]
    return []


def rule_next_config(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if not re.match(r"^next\.config\.(js|mjs|ts|cjs)$", path):
            continue
        if re.search(r"productionBrowserSourceMaps\s*:\s*true", text):
            out.append(Finding("SEC008", path, 1, "productionBrowserSourceMaps: true"))
        if re.search(r"dangerouslyAllowLocalIP\s*:\s*true", text) or re.search(r"hostname\s*:\s*[\"']\*\*?[\"']", text) or re.search(r"domains\s*:\s*\[[^\]]*[\"']\*", text):
            out.append(Finding("SEC009", path, 1, "broad image host allow-list"))
        if re.search(r"allowedOrigins\s*:\s*\[[^\]]*[\"']\*", text):
            out.append(Finding("SEC017", path, 1, "serverActions.allowedOrigins wildcard"))
    return out


def rule_csp_strings(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not _is_code(path):
            continue
        for m in re.finditer(r"script-src[^;`\"']*['\"]?unsafe-eval", text):
            ctx = text[max(0, m.start() - 200): m.start()]
            if re.search(r"isDev|development|NODE_ENV", ctx + text[m.start(): m.start() + 120]):
                continue
            out.append(Finding("SEC016", path, line_of(text, m.start()), "unsafe-eval in script-src"))
        for m in re.finditer(r"(script-src|default-src)[^;`\"']*\s\*(?=[\s;`\"'])", text):
            out.append(Finding("SEC016", path, line_of(text, m.start()), "wildcard source in CSP"))
    return out


def rule_cors(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not _is_code(path):
            continue
        for m in re.finditer(r"Access-Control-Allow-Origin[\"']?\s*[:,]\s*[\"']\*[\"']", text):
            out.append(Finding("SEC017", path, line_of(text, m.start()), "Access-Control-Allow-Origin: *"))
    return out


def rule_redirect(proj: Project) -> list:
    out = []
    direct = re.compile(r"(redirect|router\.(?:push|replace)|window\.location(?:\.href)?\s*=|NextResponse\.redirect)\(?[^\n;]*?(searchParams|query|params\.|get\([\"'](?:next|redirect|returnTo|callbackUrl|url)[\"']\))")
    via_var = re.compile(r"\b(?:redirect|router\.(?:push|replace)|Response\.redirect|NextResponse\.redirect)\(\s*([A-Za-z_][\w.]*)")
    for path, text in proj.files.items():
        if _is_test(path) or not _is_code(path):
            continue
        spots = [m for m in direct.finditer(text)]
        if re.search(r"searchParams|\.query\b|params\b", text):
            for m in via_var.finditer(text):
                ident = m.group(1).split("!")[0]
                if re.search(r"(?:const|let|var)\s+" + re.escape(ident.split(".")[0]) + r"\s*=[^;\n]*(searchParams|query|params|get\()", text):
                    spots.append(m)
        for m in spots:
            window = text[max(0, m.start() - 300): m.start() + 300]
            if re.search(r"startsWith\([\"']/[\"']\)|isSafeRedirect|safeRedirect|allowlist|allowList|new URL\(.*origin", window):
                continue
            out.append(Finding("SEC012", path, line_of(text, m.start()), m.group(0)[:80]))
    return out


def rule_ssrf(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not _is_code(path):
            continue
        if "use client" in text[:200]:
            continue
        for m in re.finditer(r"\bfetch\(\s*(searchParams|params|query|body|input|url)\b|\bfetch\(\s*`\$\{(searchParams|params|body)", text):
            window = text[max(0, m.start() - 400): m.start() + 200]
            if re.search(r"allowlist|allowList|ALLOWED_HOSTS|isAllowedUrl|assertPublicUrl|new URL\(", window):
                continue
            out.append(Finding("SEC013", path, line_of(text, m.start()), m.group(0)[:80]))
    return out


def rule_blank(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not path.endswith((".tsx", ".jsx", ".mdx")):
            continue
        for m in re.finditer(r"<a\b[^>]*target=[\"']_blank[\"'][^>]*>", text, re.S):
            if "noopener" not in m.group(0):
                out.append(Finding("SEC014", path, line_of(text, m.start()), "target=_blank without rel"))
    return out


def rule_cookies(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not _is_code(path):
            continue
        jars = set(re.findall(r"(\w+)\s*=\s*(?:await\s+)?cookies\(\)", text)) | {"cookieStore"}
        jar_rx = "|".join(re.escape(j) for j in sorted(jars))
        for m in re.finditer(r"cookies\(\)(?:\)|\s*)?\.set\(|\(await cookies\(\)\)\.set\(|\b(?:" + jar_rx + r")\.set\(|\.cookies\.set\(", text):
            window = text[m.start(): m.start() + 400]
            if not (re.search(r"httpOnly\s*:\s*true", window) and re.search(r"secure\s*:", window) and re.search(r"sameSite\s*:", window)):
                out.append(Finding("SEC015", path, line_of(text, m.start()), "cookie set without full flags"))
    return out


def rule_eval(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not _is_code(path):
            continue
        for m in re.finditer(r"(?<![\w.])eval\(|new Function\(|document\.write\(", text):
            out.append(Finding("SEC004", path, line_of(text, m.start()), m.group(0)))
    return out


def rule_http_urls(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not _is_code(path):
            continue
        for m in re.finditer(r"[\"'`]http://(?!localhost|127\.0\.0\.1|0\.0\.0\.0|\[::1\]|www\.w3\.org|schema\.org)[a-z0-9.-]+", text, re.I):
            out.append(Finding("SEC010", path, line_of(text, m.start()), m.group(0)[:60]))
    return out


def rule_server_only(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not _is_code(path):
            continue
        if re.search(r"(^|/)(dal|db|prisma|drizzle|server|secrets?|session|auth)[^/]*\.[tj]sx?$|/(dal|server)/", path) and not path.endswith(("route.ts", "page.tsx", "layout.tsx")):
            if re.search(r"process\.env\.(?!NEXT_PUBLIC|NODE_ENV)", text) and "server-only" not in text and "use client" not in text[:200]:
                out.append(Finding("SEC018", path, 1, "reads server secrets without import 'server-only'"))
    return out


def rule_img_tag(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not path.endswith((".tsx", ".jsx")):
            continue
        for m in re.finditer(r"<img\b", text):
            out.append(Finding("PERF001", path, line_of(text, m.start()), "<img>"))
            break
    return out


def rule_font_link(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path):
            continue
        for m in re.finditer(r"fonts\.googleapis\.com|@import\s+url\([^)]*fonts", text):
            out.append(Finding("PERF002", path, line_of(text, m.start()), m.group(0)))
            break
    return out


def rule_use_client_page(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if re.search(r"(^|/)(layout|page)\.[tj]sx?$", path) and re.match(r"\s*[\"']use client[\"']", text):
            out.append(Finding("PERF003", path, 1, "'use client' at the top of a layout/page"))
    return out


def rule_heavy_imports(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not _is_code(path):
            continue
        for m in re.finditer(r"from\s+[\"'](moment|moment-timezone)[\"']|import\s+_\s+from\s+[\"']lodash[\"']|from\s+[\"']lodash[\"']", text):
            out.append(Finding("PERF004", path, line_of(text, m.start()), m.group(0)))
    return out


def rule_effect_fetch(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not path.endswith((".tsx", ".jsx")):
            continue
        for m in re.finditer(r"useEffect\(\s*\(\)\s*=>\s*\{[^}]{0,300}fetch\(", text, re.S):
            out.append(Finding("PERF005", path, line_of(text, m.start()), "fetch inside useEffect"))
            break
    return out


def rule_layout_anim(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not path.endswith(STYLE_EXT):
            continue
        for m in re.finditer(r"transition\s*:\s*[^;]*\b(width|height|top|left|margin|padding)\b", text):
            out.append(Finding("PERF006", path, line_of(text, m.start()), m.group(0)[:60]))
            break
    return out


def rule_long_files(proj: Project) -> list:
    return [Finding("ARCH001", p, 1, f"{t.count(chr(10)) + 1} lines") for p, t in proj.code_files().items() if not _is_test(p) and t.count("\n") > 400]


def rule_any(proj: Project) -> list:
    out = []
    for p, t in proj.code_files().items():
        if _is_test(p):
            continue
        n = len(re.findall(r":\s*any\b|as any\b|<any>", t))
        if n > 5:
            out.append(Finding("ARCH002", p, 1, f"{n} uses of any"))
    return out


def rule_console(proj: Project) -> list:
    out = []
    for p, t in proj.code_files().items():
        if _is_test(p) or "scripts/" in p:
            continue
        m = re.search(r"console\.log\(", t)
        if m:
            out.append(Finding("ARCH003", p, line_of(t, m.start()), "console.log"))
    return out


def rule_todo(proj: Project) -> list:
    out = []
    for p, t in proj.code_files().items():
        if _is_test(p):
            continue
        m = re.search(r"//\s*(TODO|FIXME|HACK|XXX)\b", t)
        if m:
            out.append(Finding("ARCH004", p, line_of(t, m.start()), m.group(0)))
    return out


def rule_boundaries(proj: Project) -> list:
    app_files = [p for p in proj.files if _app_dir(p)]
    if not app_files:
        return []
    names = {os.path.basename(p).split(".")[0] for p in app_files}
    missing = [n for n in ("error", "loading", "not-found") if n not in names]
    return [Finding("ARCH005", "app/", 1, "missing: " + ", ".join(missing))] if missing else []


def rule_zoom(proj: Project) -> list:
    return regex_rule("A11Y003", r"user-scalable\s*=\s*no|maximum-scale\s*=\s*1\b|userScalable\s*:\s*false|maximumScale\s*:\s*1\b")(proj)


def rule_tabindex(proj: Project) -> list:
    return regex_rule("A11Y007", r"tabIndex=\{?[\"']?[1-9]", only=lambda p: p.endswith((".tsx", ".jsx")))(proj)


def rule_xff_leftmost(proj: Project) -> list:
    out = []
    rx = re.compile(r"x-forwarded-for[^\n]{0,160}?split\(\s*[\"']\s*,\s*[\"']\s*\)\s*\[\s*0\s*\]", re.I)
    for path, text in proj.files.items():
        if _is_test(path) or not _is_code(path):
            continue
        for m in rx.finditer(text):
            out.append(Finding("SEC019", path, line_of(text, m.start()), m.group(0)[:80]))
    return out


def rule_formdata_strict(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not _is_code(path):
            continue
        if not re.search(r"Object\.fromEntries\(\s*[A-Za-z_]\w*\s*\)", text):
            continue
        if not re.search(r"strictObject|\.strict\(\)", text + _sibling_schema_text(proj, path)):
            continue
        if re.search(r"\$ACTION|startsWith\(\s*[\"']\$", text):
            continue
        m = re.search(r"Object\.fromEntries\(", text)
        out.append(Finding("SEC020", path, line_of(text, m.start()), "Object.fromEntries(formData) into a strict schema"))
    return out


def _sibling_schema_text(proj: Project, path: str) -> str:
    folder = os.path.dirname(path)
    return " ".join(t for p, t in proj.files.items() if os.path.dirname(p) == folder and p != path and _is_code(p))


def rule_skip_link(proj: Project) -> list:
    out = []
    rx = re.compile(r"<a\b[^>]*href=[\"']#(?:main|content|main-content)[\"'][^>]*className=[\"'][^\"']*visually-hidden[^\"']*[\"']|<a\b[^>]*className=[\"'][^\"']*visually-hidden[^\"']*[\"'][^>]*href=[\"']#(?:main|content|main-content)[\"']")
    for path, text in proj.files.items():
        if _is_test(path) or not path.endswith((".tsx", ".jsx")):
            continue
        for m in rx.finditer(text):
            out.append(Finding("A11Y009", path, line_of(text, m.start()), "skip link with visually-hidden"))
    return out


def rule_dynamic_params(proj: Project) -> list:
    out = []
    for path, text in proj.files.items():
        if _is_test(path) or not re.search(r"\[[^/\]]+\]/page\.[tj]sx?$", path):
            continue
        if "generateStaticParams" in text and not re.search(r"dynamicParams\s*=\s*false", text):
            m = re.search(r"generateStaticParams", text)
            out.append(Finding("PERF007", path, line_of(text, m.start()), "generateStaticParams without dynamicParams = false"))
    return out


RULE_FUNCS = [
    regex_rule("DSG001", r"(#667eea|#764ba2|from-(?:indigo|violet|purple|blue)-\d{3}\s+(?:via-\w+-\d{3}\s+)?to-(?:purple|violet|indigo|fuchsia|pink)-\d{3}|linear-gradient\([^)]*#(?:6366f1|8b5cf6|7c3aed|a855f7|667eea)[^)]*\))", re.I, only=_is_ui),
    regex_rule("DSG002", r"bg-clip-text[^\"'`]*text-transparent|text-transparent[^\"'`]*bg-clip-text|-webkit-background-clip\s*:\s*text", only=_is_ui),
    rule_fonts,
    rule_buzzwords,
    regex_rule("DSG005", r"<h[1-6][^>]*>\s*[\U0001F680✨\U0001F4A1⚡\U0001F525\U0001F3AF\U0001F4AA\U0001F31F\U0001F389]|<li[^>]*>\s*[\U0001F680✨\U0001F4A1⚡\U0001F525\U0001F3AF✅]", only=lambda p: p.endswith((".tsx", ".jsx", ".mdx"))),
    regex_rule("DSG006", r"lorem ipsum|\bYour Company\b|\bAcme(?: Inc| Corp)?\b|\bJohn Doe\b|\bJane Doe\b|\bFeature (?:One|Two|Three|1|2|3)\b|\bCompany Name\b|\bYour Name\b|Short description here", re.I, only=lambda p: p.endswith((".tsx", ".jsx", ".mdx", ".md", ".html"))),
    rule_three_cards,
    regex_rule("DSG009", r"source\.unsplash\.com/random|picsum\.photos|placehold\.co|via\.placeholder\.com|placeimg\.com|dummyimage\.com"),
    rule_em_dash,
    rule_fade_in,
    rule_boilerplate_public,
    rule_tokens,
    rule_default_metadata,
    rule_focus, rule_img_alt, rule_zoom, rule_clickable_div, rule_html_lang, rule_reduced_motion, rule_tabindex, rule_icon_button,
    rule_innerhtml, rule_public_env, rule_token_storage, rule_eval, rule_server_actions, rule_route_handlers, rule_headers, rule_next_config,
    rule_http_urls, rule_secrets, rule_redirect, rule_ssrf, rule_blank, rule_cookies, rule_csp_strings, rule_cors, rule_server_only,
    rule_img_tag, rule_font_link, rule_use_client_page, rule_heavy_imports, rule_effect_fetch, rule_layout_anim,
    rule_xff_leftmost, rule_formdata_strict, rule_skip_link, rule_dynamic_params,
    rule_long_files, rule_any, rule_console, rule_todo, rule_boundaries,
]


def scan(root: str) -> list:
    proj = read_project(root)
    findings: list = []
    for fn in RULE_FUNCS:
        findings.extend(fn(proj))
    seen = set()
    unique = []
    for f in findings:
        key = (f.rule, f.path, f.line)
        if key not in seen:
            seen.add(key)
            unique.append(f)
    return sorted(unique, key=lambda f: (-SEV_ORDER[f.severity], f.rule, f.path, f.line))


def score(findings: list) -> tuple:
    by_cat = {}
    for key, label in CATEGORIES:
        counts: dict = {}
        penalty = 0
        for f in findings:
            if RULES[f.rule][1] != key:
                continue
            counts[f.rule] = counts.get(f.rule, 0) + 1
            if counts[f.rule] <= 3:
                penalty += PENALTY[f.severity]
        by_cat[key] = (label, max(0, 100 - penalty))
    total = round(sum(v for _, v in by_cat.values()) / len(by_cat))
    return total, by_cat


def grade(n: int) -> str:
    return "A" if n >= 90 else "B" if n >= 80 else "C" if n >= 70 else "D" if n >= 55 else "F"


def main(argv: Optional[list] = None) -> int:
    ap = argparse.ArgumentParser(description="Static review of a Next.js project: vibe-coded tells, accessibility, security, performance, code quality.")
    ap.add_argument("project")
    ap.add_argument("--fail-on", choices=["HIGH", "MEDIUM", "LOW"], default="MEDIUM")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # snippets may contain emoji on a cp1252 console
    except (AttributeError, ValueError):
        pass
    if not os.path.isdir(a.project):
        print("not a directory: " + a.project, file=sys.stderr)
        return 2
    findings = scan(a.project)
    total, by_cat = score(findings)
    if a.json:
        print(json.dumps({"version": VERSION, "score": total, "categories": {k: v for k, (_, v) in by_cat.items()},
                          "findings": [{"rule": f.rule, "severity": f.severity, "category": RULES[f.rule][1], "path": f.path, "line": f.line,
                                        "title": RULES[f.rule][2], "advice": RULES[f.rule][3], "snippet": f.snippet} for f in findings]}, indent=2))
    else:
        shown_rules: dict = {}
        for f in findings:
            shown_rules[f.rule] = shown_rules.get(f.rule, 0) + 1
            if shown_rules[f.rule] <= (50 if a.verbose else 5):
                print(f"[{f.severity}] {f.rule}  {f.path}:{f.line}\n    {RULES[f.rule][2]} :: {f.snippet}")
        counts = {s: sum(1 for f in findings if f.severity == s) for s in ("HIGH", "MEDIUM", "LOW")}
        print(f"\nSummary: HIGH={counts['HIGH']} MEDIUM={counts['MEDIUM']} LOW={counts['LOW']}")
        print(f"Wow score: {total}/100 (grade {grade(total)})")
        for key, (label, val) in by_cat.items():
            print(f"  {label:<24} {val:>3}/100  {grade(val)}")
        print("  (static heuristics only: LOOK at the rendered pages and attack the running app; this is not proof of beauty or safety)")
        advice = sorted({f.rule for f in findings if SEV_ORDER[f.severity] >= SEV_ORDER[a.fail_on]})
        for r in advice[:12]:
            print(f"  fix {r}: {RULES[r][3]}")
    worst = max((SEV_ORDER[f.severity] for f in findings), default=0)
    return 1 if worst >= SEV_ORDER[a.fail_on] else 0


if __name__ == "__main__":
    sys.exit(main())
