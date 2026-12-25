"""Which characters does a font claim to have but draw as nothing? (needs fontTools; brotli too for .woff2)

    python tools/empty_glyphs.py FONT                      the list, and a CSS unicode-range of what is really drawn
    python tools/empty_glyphs.py FONT --need "0123$,.£%"   exit code 1 if one of these is empty or missing

Free display fonts often list hundreds of characters without a drawing. The browser sees the character in the font's table, so it never
falls back to the next font: the player reads "Total win 1,250" where a pound sign should stand. Put the printed unicode-range into the
@font-face rule and the next font in the stack fills the gaps. (Juice Dojo, 2026-12-24: 506 of the 655 characters of its lettering font.)
"""
import argparse, sys
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("font"); a.add_argument("--need", default="")
a = a.parse_args()
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
f = TTFont(a.font); table = f.getBestCmap(); glyphs = f.getGlyphSet()


def drawn(code):
    if code not in table: return False
    pen = BoundsPen(glyphs); glyphs[table[code]].draw(pen)
    return pen.bounds is not None or chr(code).isspace() or code == 0xAD


good = [c for c in sorted(table) if drawn(c)]; empty = [c for c in sorted(table) if not drawn(c)]
spans = []
for c in good:
    if spans and c == spans[-1][1] + 1: spans[-1][1] = c
    else: spans.append([c, c])
print(f"{len(table)} characters listed, {len(empty)} of them empty")
print("empty:", " ".join(chr(c) if chr(c).isprintable() else f"U+{c:X}" for c in empty) or "none")
print("unicode-range:", ", ".join(f"U+{x:X}" if x == y else f"U+{x:X}-{y:X}" for x, y in spans) + ";")
bad = [c for c in dict.fromkeys(a.need) if not drawn(ord(c))]
if bad: print("NEEDED BUT NOT DRAWN:", " ".join(f"{c} (U+{ord(c):X})" for c in bad))
sys.exit(1 if bad else 0)
