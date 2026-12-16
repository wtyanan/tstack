#!/usr/bin/env python3
"""Assemble a make-design doc from part files.

Usage: build.py PARTS_DIR OUT_FILE

PARTS_DIR holds numbered HTML fragments, assembled in name order:
  00-head.html    optional; defaults to kit/head.html (adapt tokens there)
  01-sprite.html  optional; defaults to kit/sprite.html
  10-*.html ...   header + toc, then chapters, then footer and the
                  window.MAKE_DESIGN config <script>. No <body>, no runtime.
The script adds <body>, inlines kit/runtime.js and closes the document,
then runs check.py on the result. Extra arguments (--allow-middot,
--no-onboarding, --redesign) are passed to check.py.
"""
import pathlib, subprocess, sys

kit = pathlib.Path(__file__).resolve().parent.parent / "kit"
parts, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
files = sorted(p for p in parts.glob("*.html"))
head = parts / "00-head.html"
sprite = parts / "01-sprite.html"
body = [p for p in files if p.name not in ("00-head.html", "01-sprite.html")]
doc = [(head if head.exists() else kit / "head.html").read_text(), "<body>\n",
       (sprite if sprite.exists() else kit / "sprite.html").read_text()]
doc += [p.read_text() for p in body]
doc += ["<script>\n", (kit / "runtime.js").read_text(), "</script>\n</body>\n</html>\n"]
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text("".join(doc))
print(f"wrote {out} ({out.stat().st_size // 1024} KB) from {len(body)} parts", flush=True)
sys.exit(subprocess.call([sys.executable, str(pathlib.Path(__file__).with_name("check.py")), str(out)] + sys.argv[3:]))
