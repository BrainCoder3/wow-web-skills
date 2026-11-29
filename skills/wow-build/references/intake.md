# Intake

## If the user gave nothing
Ask once, in the user's language, accept messy answers:
> "Décris le site ou l'app (ce que c'est, pour qui, l'action n°1 que tu veux que les visiteurs fassent, l'ambiance voulue, 2-3 sites que tu adores ou détestes, et le contenu/les images que tu as déjà)."

Optional prompts (never a form): audience and their anxieties; the one measurable outcome; brand assets (logo, colors, fonts, photos); tone words; languages; pages needed; integrations (auth, payments, CMS, email, analytics); legal context (GDPR, cookies, regulated data); hosting; deadline/budget realism; competitors; things to avoid.

## Blocking questions only (one batch)
Ask only if the answer changes architecture or risk: accounts/auth (who logs in?), payments or sensitive data, multi-language, CMS/editing by non-developers, existing backend/API (DRF? then use the `drf-secure` kit for the backend), scale/hosting target. Everything else becomes an **assumption** in the plan.

## Brownfield discovery
Read `package.json`, `app/` tree, layouts, tokens, auth, data layer; run `scan.py` for a baseline score; run `browser_check.mjs` (or the browser tool) and keep screenshots as "before"; list what to keep. Do not rewrite what works; improve toward the brief.

## "Make it like X"
Open X in the browser tool at 1440 and 390 px; record layout rhythm, type, color logic, motion, signature moment, what makes it feel premium. Write what to borrow (principles) and what to refuse (never copy assets, copy or code verbatim).

## Defaults when the user says "decide for me"
Pick the archetype that fits the product (see `wow-design/references/wow-playbook.md`), choose a hue from the product's world, pair fonts, write the copy, plan 4-6 pages, record every decision in the brief.
