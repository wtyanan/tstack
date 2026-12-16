#!/usr/bin/env python3
"""Sanity checks for a make-design doc.
Usage: check.py FILE [--allow-middot] [--no-onboarding] [--new]
Fails (exit 1) on: more than one <body>, unbalanced tags, missing sprite
symbols, dead #anchors, thumbnails whose mockup id is missing, duplicate ids,
emoji, middle dots (unless allowed), and a missing onboarding chapter: a
<section id="onboarding"> with at least one mockup, linked from the TOC and
shown in the UX flow. Pass --no-onboarding only when the app truly has no
first-run experience, and say so in the doc. With --new (alias --redesign) it also needs a
<section id="directions"> holding at least three <article class="direction">,
each with a mockup, and exactly one marked "chosen"."""
import collections, html.parser, re, sys

path = sys.argv[1]
s = open(path, encoding="utf-8").read()
problems = []
bodies = len(re.findall(r"<body[\s>]", re.sub(r"<!--.*?-->", "", s, flags=re.S)))
if bodies != 1:
    problems.append(f"{bodies} <body> tags")
if "--allow-middot" not in sys.argv and "·" in s:
    problems.append(f"{s.count(chr(0xb7))} middle dots")
emoji = sorted({c for c in s if ord(c) >= 0x1F000 or 0x2600 <= ord(c) < 0x27C0})
if emoji:
    problems.append("emoji or pictographs: " + " ".join(emoji))
ids = re.findall(r'\bid="([^"]+)"', s)
dups = [i for i, n in collections.Counter(ids).items() if n > 1]
if dups:
    problems.append("duplicate ids: " + ", ".join(dups[:10]))
ids = set(ids)
miss = sorted({u for u in re.findall(r'href="#(i-[\w-]+)"', s) if u not in ids})
if miss:
    problems.append("missing sprite symbols: " + ", ".join(miss))
dead = sorted({a for a in re.findall(r'href="#([\w-]+)"', s) if a not in ids})
if dead:
    problems.append("dead anchors: " + ", ".join(dead))
if "--no-onboarding" not in sys.argv:
    m = re.search(r'<section\b[^>]*\bid="onboarding"[^>]*>(.*?)</section>', s, flags=re.S)
    if not m:
        problems.append('no onboarding chapter: add <section class="chapter" id="onboarding"> (or pass --no-onboarding)')
    else:
        keys = re.findall(r'<figure class="screen" id="s-([\w-]+)"', m.group(1))
        if not keys:
            problems.append("onboarding chapter has no mockups")
        if 'href="#onboarding"' not in s:
            problems.append("onboarding chapter is not linked from the TOC")
        flow = re.search(r'<section\b[^>]*\bid="flow"[^>]*>(.*?)</section>', s, flags=re.S)
        if flow and keys and not any(f'data-ref="{k}"' in flow.group(1) for k in keys):
            problems.append("UX flow shows no onboarding screen: start the first journey at first launch")
if "--new" in sys.argv or "--redesign" in sys.argv:
    m = re.search(r'<section\b[^>]*\bid="directions"[^>]*>(.*?)</section>', s, flags=re.S)
    if not m:
        problems.append('redesign: no directions chapter: add <section class="chapter" id="directions">')
    else:
        arts = re.findall(r'<article class="(direction(?: chosen)?)"[^>]*>(.*?)</article>', m.group(1), flags=re.S)
        if len(arts) < 3:
            problems.append(f"redesign: {len(arts)} directions, need at least three")
        if any('<figure class="screen"' not in body for _, body in arts):
            problems.append("redesign: a direction has no mockups")
        chosen = sum(cls.endswith("chosen") for cls, _ in arts)
        if chosen != 1:
            problems.append(f'redesign: {chosen} directions marked "chosen", need exactly one')
refs = sorted({r for r in re.findall(r'data-ref="([\w-]+)"', s) if "s-" + r not in ids})
if refs:
    problems.append("thumbnails without a mockup #s-<ref>: " + ", ".join(refs))

VOID = {"br", "img", "meta", "link", "input", "hr", "use", "path", "circle", "rect", "line",
        "polyline", "polygon", "stop", "source", "col", "wbr", "ellipse", "area", "base", "embed", "track"}

class P(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(); self.stack = []; self.err = []
    def handle_starttag(self, t, a):
        if t not in VOID: self.stack.append((t, self.getpos()[0]))
    def handle_startendtag(self, t, a): pass
    def handle_endtag(self, t):
        if t in VOID: return
        if self.stack and self.stack[-1][0] == t: self.stack.pop()
        else: self.err.append(f"</{t}> at line {self.getpos()[0]} (open: {[x[0] for x in self.stack[-3:]]})")

p = P(); p.feed(s)
if p.err: problems.append("tag errors: " + "; ".join(p.err[:5]))
if p.stack: problems.append("unclosed: " + ", ".join(f"<{t}> line {l}" for t, l in p.stack[:5]))
thumbs = len(re.findall(r'class="thumb" data-ref=', s)); figs = len(re.findall(r'<figure class="screen"', s))
print(f"{path}: {len(s)//1024} KB, {figs} mockups, {thumbs} thumbnails")
if problems:
    print("FAIL\n- " + "\n- ".join(problems)); sys.exit(1)
print("OK")
