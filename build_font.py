from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen

font = TTFont("NotoSansAvestan-Regular.ttf")
glyf = font["glyf"]
hmtx = font["hmtx"]
cmap = font.getBestCmap()

def draw_dot(pen, cx, cy, r=55):
    k = int(r * 0.55228)
    pen.moveTo((cx - r, cy))
    pen.qCurveTo((cx - r, cy + k), (cx - k, cy + r), (cx, cy + r))
    pen.qCurveTo((cx + k, cy + r), (cx + r, cy + k), (cx + r, cy))
    pen.qCurveTo((cx + r, cy - k), (cx + k, cy - r), (cx, cy - r))
    pen.qCurveTo((cx - k, cy - r), (cx - r, cy - k), (cx - r, cy))
    pen.closePath()

def add_glyph(name, codepoint, parts, dots=None):
    pen = TTGlyphPen(glyf)
    max_x = 0
    for src_cp, dx, dy, scale in parts:
        src_name = cmap[src_cp]
        tpen = TransformPen(pen, (scale, 0, 0, scale, dx, dy))
        glyf[src_name].draw(tpen, glyf)
        w, _ = hmtx[src_name]
        max_x = max(max_x, int(w * scale + dx))
    if dots:
        for cx, cy, r in dots:
            draw_dot(pen, cx, cy, r)
    g = pen.glyph()
    g.recalcBounds(glyf)
    glyf[name] = g
    hmtx[name] = (max(max_x, 450), 50)
    for table in font["cmap"].tables:
        if table.isUnicode():
            table.cmap[codepoint] = name

# U+F000: /æ/ (Blends Avestan 'a' 0x10B00 on right + 'e' 0x10B08 on left)
add_glyph("pashto_ae", 0xF000, [(0x10B00, 250, 0, 1.0), (0x10B08, 0, 0, 1.0)])

# U+F001: ḍ (Avestan 'd' 0x10B1B + centered under-dot)
add_glyph("pashto_dd", 0xF001, [(0x10B1B, 0, 0, 1.0)], dots=[(240, -140, 55)])

# U+F002: ṛ (Avestan 'r' 0x10B2D + centered under-dot)
add_glyph("pashto_rr", 0xF002, [(0x10B2D, 0, 0, 1.0)], dots=[(180, -140, 55)])

# U+F003: ts (Avestan 'ch' 0x10B17 + centered over-dot)
add_glyph("pashto_ts", 0xF003, [(0x10B17, 0, 0, 1.0)], dots=[(240, 680, 55)])

# U+F004: dz (Avestan 'j' 0x10B18 + centered over-dot)
add_glyph("pashto_dz", 0xF004, [(0x10B18, 0, 0, 1.0)], dots=[(240, 680, 55)])

for record in font["name"].names:
    if record.nameID in (1, 3, 4, 6):
        text = "PashtoAvestan" if record.nameID == 6 else "Pashto Avestan"
        record.string = text.encode(record.getEncoding())

font.save("PashtoAvestan.ttf")
print("Built PashtoAvestan.ttf successfully!")
