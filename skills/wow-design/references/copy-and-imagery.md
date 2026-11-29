# Copy and imagery

## Copy that cannot be pasted onto a competitor
- **Headline formula**: *who* + *the change* + *how it feels/proof*. "Stoneware that remembers the hand that made it" beats "Elevate your tableware". Test: swap the product name for another; if the line still works, rewrite it.
- **Specific over superlative**: numbers, names, places, verbs. "Ships in 5 days from Lyon" > "Fast shipping". Replace seamless/robust/cutting-edge/unlock/elevate/supercharge/best-in-class with the fact behind them.
- **Take a position**: say who it is NOT for; drop hedges ("may help", "can potentially"). One idea per sentence, vary the rhythm, use em-dashes sparingly, avoid symmetrical lists of three adjectives, avoid emoji bullets.
- **Voice**: write a 5-line voice guide in the brief (tone, vocabulary to use/avoid, sentence length, person). Apply to buttons, errors, empty states, emails.
- **Microcopy**: buttons say what happens ("Start free trial", "Send my reservation"), errors say what to do next, empty states invite the first action, success states confirm and show the next step. Placeholders are not labels.
- **CTA hygiene**: one primary action per view; consistent verb phrase; secondary action visually quieter.
- **Honesty**: no fake scarcity/testimonials/logos; mark placeholders in the plan and block release until replaced.
- **i18n**: copy lives in message files from day one if more than one language is plausible; allow 30-40% text expansion.

## Proof (what makes visitors believe)
Real product screenshots (not mock illustrations), named customer quotes with photo/role, specific results ("cut onboarding from 9 to 3 days"), logos you have permission to show, press, certifications, public roadmap/changelog, pricing transparency, founder/team faces, an address and a human contact.

## Imagery
- **Order of preference**: (1) real product UI and owned photography/video, (2) commissioned or hand-made illustration with a consistent system, (3) well-chosen licensed photography treated consistently (crop, grade), (4) abstract/graphic shapes tied to the concept. **Avoid** generic AI renders (plastic gradients, 3D blobs, handshake stock), placeholder services (picsum/unsplash random).
- **Treatment**: one grade/crop/aspect-ratio system, art-directed focal points, subtle grain or duotone if the concept needs unity.
- **Technical**: `next/image` with `sizes`, AVIF/WebP, `priority` only on the LCP image, explicit dimensions or `fill` + aspect-ratio box, blur placeholders; alt text describes content/function (empty alt for decoration); SVG logos optimised and inlined when tiny.
- **Video**: muted loop for ambient, `playsinline`, poster, `preload="metadata"`, pause control, captions for speech; never autoplay audio.
- **Icons**: one family (Lucide, Phosphor, Heroicons...), one stroke width/size grid, `aria-hidden` when decorative, accessible name when interactive.
- **OG/social images**: a designed 1200x630 per key page (generated with `next/og` using the brand tokens), plus favicon set and `theme-color`.
