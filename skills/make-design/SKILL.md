---
name: make-design
description: Build a single-file, picture-led visual design doc for an app. It holds the palette, type, a UX flow storyboard of real screen thumbnails, every permission request annotated, and an annotated mockup of every screen. It can also redesign the app so it stops looking AI-generated, starting from a concept, comparing three directions, then rendering and critiquing the result. Use when the user says "make design" or "/make-design" (add `--new` to design or redesign the app rather than document it), or asks for a visual design doc, design spec, UI mockups of all screens, a UX flow or walkthrough, a permission map, a redesign, or a new look that doesn't read as AI slop.
---

# Make design

Produce one self-contained HTML file that shows how an app looks and flows. Lead with pictures: every chapter opens on mockups, text is captions, and long tables fold away.

The kit in this skill does the heavy lifting: phone frames, status bars, a flow storyboard that clones real mockups into thumbnails, permission cards, build and checks. If an `examples/` folder sits next to this file, it holds a finished doc; search it with grep for `id="s-` and the pattern you need rather than reading it whole.

## Mode

Pick one before you start, and say which in your first update:

- **Document** (default): show the app as it is built. The doc must match the code.
- **Redesign** (`--new`): design the app's look, or redesign it. Use this mode when the arguments include `--new` (as in `/make-design --new`), or without the flag when the user asks for a redesign, a new look, or an app that "doesn't look like AI made it", or the project has no design system and asks you to design one. You still use the app's real screens, copy and features. You change how they look, never what they do.

Both modes run the slop critique in step 6. In document mode its findings go in the report, not into the mockups, because the doc has to match the code.

## Output

- One file, default `docs/visual-design.html`. Follow the project's naming and folder rules if it has them.
- Fully self-contained: inline CSS, JS and SVG, system font stacks, no CDN, no web fonts, no external images. It must open from disk.
- Real content only. Use the app's real copy, names, prices and states, taken from the source. Don't invent features. If the code and the design doc disagree, show the code's behaviour and note the gap.
- Follow the project's copy rules (voice, case, punctuation). With none, use sentence case and no emoji in the doc's own text.

## 1. Gather

Read the project's agent instructions, design doc (DESIGN.md, design-system docs, tokens), and product doc first. Then build an inventory from the source. For a large app, hand this sweep to a cheaper sub-agent with a tight brief, and keep the decisions yourself:

- **Screens:** every screen, sheet, alert, empty, loading and error state, and the navigation pattern for each (tab root, push, sheet, full-screen cover, system UI).
- **Copy:** titles, buttons, empty states, errors and confirmations, verbatim.
- **Tokens:** colours (light and dark), type scale, spacing and radius.
- **Entry points:** notifications, widgets, deep links, shortcuts and share extensions.
- **Monetisation:** paywall, plans, prices and what's gated.
- **Permissions:** sweep the code, not just the manifest. Record each request's file:line, what triggers it, the usage string, and what happens on denial.
  - **iOS:** `requestAuthorization`, `requestAccess`, `NS*UsageDescription` in Info.plist. `CNContactPickerViewController`, `PhotosPicker` and `PHPicker` show no alert. Also `ATTrackingManager`, `CLLocationManager`, `AVCaptureDevice`, `SKStoreReviewController` / `requestReview`, and `CKContainer.accountStatus`.
  - **Android:** `<uses-permission>`, `requestPermissions`, `ActivityResultContracts.RequestPermission`, `POST_NOTIFICATIONS`, and the photo picker (no permission).
  - **Web:** `Notification.requestPermission`, `getUserMedia`, `geolocation`, `clipboard`, `storage.persist`.
  - **Also list what the app never asks for.** Reviewers want that.

Write decisions and gaps in the project's task notes file, if the project keeps one.

## 2. Concept and directions (redesign mode only)

Generic AI UI comes from two habits: designing from stock patterns instead of an idea, and committing to the first direction. This step breaks both.

**Start from a concept, not an adjective.** "Clean", "minimal", "modern" and "premium" are not concepts. A concept is one concrete thing from the app's world that the whole interface borrows from. For example:
- a running app built like an athletics track: lane lines, bib numbers, a stadium scoreboard
- a sleep app as a village going to sleep, its windows going dark one by one
- a plant app made of paper cut-outs
- an Italian course that borrows from Neapolitan playing cards

Write each concept down as one sentence, then say what it gives each of these:
- **Type:** which faces and why. System fonts only, so choose among the system families (sans, serif, rounded, mono), weights, widths and case.
- **Layout:** the structure it suggests (a track, a ledger, a deck of cards), not a stack of rounded cards.
- **Colour:** a palette taken from the concept's materials, not an AI default such as indigo-to-violet.
- **Illustration and texture:** inline SVG only.
- **Motion:** one or two signature moves, described in captions.

If a concept says nothing about one of these, it's too weak. Find another.

**Make three directions before choosing one.** Pick three concepts that differ from each other, not three palettes on one layout. Mock the same three screens in each, with real copy: the onboarding welcome, the home screen, and the app's core action. Then compare them against the app's audience, its existing brand assets, legibility at small sizes, and how well the concept scales to every other screen.
- If the user is in the conversation, show the three and ask which to take (or which parts to mix). Otherwise choose one and give one line on why each of the others lost.
- Put the three in a `directions` chapter right after Principles (see `kit/skeleton.html`):
  - Each direction is an `<article class="direction" id="dir-a">` holding its concept line and its three mockups.
  - Mockup keys are prefixed (`dir-a-home`), so they don't clash with the chosen design's keys.
  - Phone tokens are scoped to `.phone`, so each direction's palette goes in a `<style>` rule such as `#dir-b .phone{--brand:…}`, not on the article.
  - Mark the chosen one with `class="direction chosen"`.
- The rest of the doc then applies the chosen concept to every screen.

## 3. Plan the chapters

Default order (drop what doesn't apply):

1. Header with a strip of 5 to 7 key screens
2. Principles (in redesign mode, open with the concept sentence)
3. Directions (redesign mode only)
4. Colour
5. Type
6. Layout
7. Components
8. UX flow
9. Permissions
10. Onboarding (required, see below)
11. One chapter per feature area, in the order a user meets them
12. Monetisation
13. Settings
14. Sharing
15. Widgets and extensions
16. States (loading, errors, undo)

**Onboarding is always a chapter**, with id `onboarding`, even when the app has a single setup screen or none (then draw the first launch: what a new user sees before any data exists). Show every first-run screen in order:
- welcome or intro
- each setup step, with its real defaults
- first permission moments, if any fire during first run
- the first empty state the user lands on

The first UX flow journey must start at first launch and pass through these mockups. `check.py` enforces both. Pass `--no-onboarding` only for a doc that is not about an app (a component library, say).

Give every mockup a key now (`welcome`, `home`, `perm-photos`, …). The flow and permission chapters reference these keys.

## 4. Build in parts

Write the doc as numbered part files in a scratch folder, never as one giant write. For example:
- `10-header.html`
- `20-foundations.html`
- `30-flow.html`
- `40-onboarding.html`
- …
- `90-footer.html` (holds the config script)

1. Copy `kit/head.html` to `00-head.html`. Replace the title and the phone-scoped token block with the project's tokens, light and dark. Keep the variable names. Only override `kit/sprite.html` (as `01-sprite.html`) if you need other icons.
2. Start from the patterns in `kit/skeleton.html`. It documents every class the kit expects.
3. **Mockups:**
   - Use `<figure class="screen" id="s-KEY">` with a `.phone > .scr` inside, then a `<figcaption>` holding a `.step` label, a `<b>` title, one or two sentences, and an `<ol>` for pins.
   - Pins are `<span class="pin">N</span>` after `.scr`; use `.pin.p` for a permission moment.
   - Status bar, Dynamic Island, home indicator and tab bar contents come from `runtime.js`. Use `data-status="photo"` over imagery and `"none"` for none.
   - One filled primary action per screen unless the design system says otherwise.
4. **UX flow, as a storyboard, not boxes of text:**
   - Each journey is a `.track` of `<a class="st"><span class="thumb" data-ref="KEY">` steps joined by `.edge` arrows labelled with the user's action.
   - Branches are `.track.branch style="--at:N"` rows starting with `.edge.fork`, hanging off step N.
   - Two branches can share a row when they don't overlap; put a `.gap` span between them.
   - Badge the edges: `badge perm` (system prompt or picker), `badge pro` (paywall), `badge none` (system sheet).
   - Keep a main track to 7 steps or fewer. At the default thumb scale (.35) that fits a 1240px page; split longer journeys.
   - Entry points from outside (notification, widget) are drawn inline as `.st.src` phones inside a `.board.multi`.
5. **Permissions:**
   - Give each permission a `.pcard` (the `wide` card for the one with most triggers). It holds the verdict (system alert or not), thumbnails of every screen that triggers it, and one line on denial.
   - Then a "Never asked for" callout.
   - Then full mockups of each alert, picker and denial alert.
6. **Text tables** (navigation rules, permission sources, plan comparison, status wording, error copy) go inside `<details class="ref"><summary>…</summary>`, below the pictures.
7. **Config:** put `window.MAKE_DESIGN = {tabs, neutrals, types}` in a `<script>` in the last part. `runtime.js` renders the swatches and type scale from it, if `#neutral-grid` and `#type-scale` exist.

## 5. Assemble and check

```
python3 SKILL_DIR/scripts/build.py PARTS_DIR docs/visual-design.html
```

In redesign mode, add `--new` at the end.

`build.py` adds `<body>`, inlines `runtime.js`, closes the document and runs `scripts/check.py`. The check fails on:
- unbalanced tags
- more than one `<body>`
- duplicate ids
- dead anchors
- missing sprite symbols
- thumbnails whose `#s-KEY` mockup doesn't exist
- emoji
- middle dots (pass `--allow-middot` if the project allows them)
- a missing onboarding chapter, a TOC without `#onboarding`, or a UX flow that shows no onboarding mockup (pass `--no-onboarding` to skip)
- with `--new` (or its alias `--redesign`): no `#directions` chapter, fewer than three directions, a direction without mockups, or not exactly one `chosen`

Extra flags after the output path go to `check.py`.

Fix every failure before looking at it.

## 6. Look at it, then critique it

Check it visually, not just structurally. Use whatever this agent has:
- an HTML preview or render tool
- a browser tool
- headless Chrome: `chrome --headless --screenshot=out.png --window-size=1400,4000 --force-device-scale-factor=3 file:///abs/path.html`

Never start a server if the project forbids one; a file:// URL is enough.

**Render like a phone.** Capture at device scale 3, like an iPhone's 3x screen, so type and hairlines look as they would on the device, not blurred at 1x. Render on a Mac when you can: the font stacks resolve to Apple's SF Pro and New York there. On other systems they fall back to other fonts, so don't judge type from those renders, and say so in the report. The kit's phone is a scale model (a 280 pt wide screen where an iPhone has 393), so judge proportions, not absolute sizes.

The page is tall, so check chapters one at a time: copy the doc and hide the other chapters with `style="display:none"` rather than deleting them. The runtime needs the hidden mockups to clone thumbnails.

Check:
- desktop width (about 1400)
- the Dark mocks toggle
- a phone width (about 390), where storyboards scroll sideways

Look for:
- text overflowing phones
- pins covering content
- status bars drawn mid-screen
- fork lines crossing thumbnails
- captions that wrap badly

**Slop critique.** Run it as a separate pass with fresh eyes: a sub-agent or another model if this agent can start one, given only the screenshots and this list, not your reasoning. Otherwise review the screenshots yourself after the build, not while building. It looks for the tells of AI-generated UI:
- **Template layout:** a stack of same-size rounded cards, a hero card plus a grid of stat tiles, a dashboard where the app needs no dashboard.
- **Decoration that means nothing:** gradients, glows, blurred blobs, glass panels, and one-colour icons in a tinted rounded square.
- **Default palette:** indigo, violet or teal accents with no reason in the concept; grey-on-grey text.
- **Weak hierarchy:** everything the same weight, no clear first thing to read, more than one filled primary action.
- **Loose spacing:** padding and radius that differ from screen to screen, or one radius on everything.
- **Generic copy:** "Welcome back!", "Unlock your potential", placeholder names, emoji used as icons.
- **Concept drift:** in redesign mode, screens past the first few that fall back to stock patterns and lose the concept.
- **The swap test:** if you swapped this app's name for a competitor's, would the screen still work? If so, it carries no idea.

For each finding, give the screen key, the tell, and the fix. In redesign mode, fix them, rebuild and critique again. Stop after two rounds and report what's left. In document mode, don't change the mockups. List the findings under "Design review" in your report.

## 7. Deliver

- Commit only the output file, following the project's commit and branch rules. Never commit the scratch parts.
- Don't publish it anywhere external unless the user asks. Offer a shareable copy in one line.
- Show it in the conversation if the agent can render HTML.
- **Report back:**
  - the path
  - the chapters, onboarding included (name its screens)
  - the permission finding in one or two sentences (which system prompts exist and where they fire)
  - in redesign mode, the chosen concept and why it beat the other two
  - the slop critique findings: fixed (redesign mode) or open (document mode)
  - anything you couldn't verify

## Pitfalls (learned the hard way)

- `.step` is the caption label class. Flow steps use `.st`. Don't reuse class names across the two.
- `figcaption b` is a block heading. Bold words inside caption lists need `li b`, which the kit already styles inline.
- Thumbnails are clones, so build the full mockups first. Fix a screen once and the flow, the permission cards and the header strip all update.
- Clones keep their status bars but lose pins and ids, so pins never appear in the flow.
- A mockup whose `.scr` is vertically centred gets an absolutely placed status bar from the runtime. Don't add your own.
- In zsh, `for f in $parts` doesn't word-split. Use `build.py`, not shell loops.
- Don't hand-draw flow boxes with text. If a flow step has no mockup yet, make the mockup.
- **Other platforms:** the frame is an iPhone.
  - **Android:** drop `.island`, swap the status-bar layout and use a gesture bar.
  - **Web:** replace `.phone` with a browser frame of the same structure and keep the `.scr` contract, so thumbnails still work.
