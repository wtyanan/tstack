#!/usr/bin/env python3
"""Sanity checks for a make-design doc. Usage: check.py FILE [--allow-middot]
Fails (exit 1) on: more than one <body>, unbalanced tags, missing sprite
symbols, dead #anchors, thumbnails whose mockup id is missing, duplicate ids,
emoji, and middle dots (unless allowed)."""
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
