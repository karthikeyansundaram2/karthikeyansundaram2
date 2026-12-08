# Embeds subset copies of the fonts (Space Grotesk, JetBrains Mono; both SIL OFL) into each SVG so GitHub shows the real type.
# Run: python build.py (needs fonttools + brotli). Reads src/*.svg, writes img/*.svg
import base64, glob, io, os, re
from fontTools import subset
from fontTools.ttLib import TTFont

FONTS = {'SG': 'fonts/SpaceGrotesk.ttf', 'JB': 'fonts/JetBrainsMono.ttf'}
os.makedirs('img', exist_ok=True)

def face(name, text):
    font = TTFont(FONTS[name])
    s = subset.Subsetter(subset.Options(flavor='woff2', layout_features=['kern']))
    s.populate(text=text)
    s.subset(font)
    buf = io.BytesIO(); font.flavor = 'woff2'; font.save(buf)
    data = base64.b64encode(buf.getvalue()).decode()
    return "@font-face{font-family:'%s';src:url(data:font/woff2;base64,%s) format('woff2');font-weight:300 800}" % (name, data)

for src in sorted(glob.glob('src/*.svg')):
    svg = open(src).read()
    body = re.sub(r'<style>.*?</style>', '', svg, flags=re.S)
    text = ''.join(re.findall(r'>([^<>]+)<', body)) + ' '
    text = text.replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')
    svg = svg.replace('/*FONTS*/', ''.join(face(n, text) for n in FONTS if f"'{n}'" in svg))
    out = 'img/' + os.path.basename(src)
    open(out, 'w').write(svg)
    print(out, round(len(svg) / 1024), 'KB')
