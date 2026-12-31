from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen

font = TTFont("NotoSansAvestan-Regular.ttf")
glyf = font["glyf"]
hmtx = font["hmtx"]
cmap = font.getBestCmap()

def add_glyph(name, codepoint, parts):
    pen = TTGlyphPen(glyf)
    max_x = 0
    for src_cp, dx, dy, scale in parts:
        src_name = cmap[src_cp]
        tpen = TransformPen(pen, (scale, 0, 0, scale, dx, dy))
        glyf[src_name].draw(tpen, glyf)
        w, _ = hmtx[src_name]
        max_x = max(max_x, int(w * scale + dx))
    glyf[name] = pen.glyph()
    hmtx[name] = (max(max_x, 450), 50)
    for table in font["cmap"].tables:
        if table.isUnicode():
            table.cmap[codepoint] = name

# Dot source from Avestan letter 0x10B03 (or period 0x002E)
dot_cp = 0x002E if 0x002E in cmap else 0x10B00

# U+F000: /æ/ (Blends Avestan 'a' 0x10B00 on right + 'e' 0x10B08 on left)
add_glyph("pashto_ae", 0xF000, [(0x10B00, 260, 0, 1.0), (0x10B08, 0, 0, 1.0)])

# U+F001: ḍ (Avestan 'd' 0x10B1B + under-dot)
add_glyph("pashto_dd", 0xF001, [(0x10B1B, 0, 0, 1.0), (dot_cp, 180, -220, 0.9)])

# U+F002: ṛ (Avestan 'r' 0x10B2D + under-dot)
add_glyph("pashto_rr", 0xF002, [(0x10B2D, 0, 0, 1.0), (dot_cp, 140, -220, 0.9)])

# U+F003: ts (Avestan 'ch' 0x10B17 + over-dot)
add_glyph("pashto_ts", 0xF003, [(0x10B17, 0, 0, 1.0), (dot_cp, 200, 680, 0.9)])

# U+F004: dz (Avestan 'j' 0x10B18 + over-dot)
add_glyph("pashto_dz", 0xF004, [(0x10B18, 0, 0, 1.0), (dot_cp, 200, 680, 0.9)])

for record in font["name"].names:
    if record.nameID in (1, 3, 4, 6):
        text = "PashtoAvestan" if record.nameID == 6 else "Pashto Avestan"
        record.string = text.encode(record.getEncoding())

font.save("PashtoAvestan.ttf")
print("Built PashtoAvestan.ttf successfully!")
