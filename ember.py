import colorsys, glob, re
from PIL import Image

def edit(path, pairs):
    s = open(path, encoding='utf-8').read()
    for old, new in pairs:
        s, n = re.subn(old, new, s)
        assert n, (path, old)
    open(path, 'w', encoding='utf-8').write(s)

app = 'app_pojavlauncher/'
edit(app + 'build.gradle', [(r'Amethyst \(Debug\)', 'Ember Launcher')])
edit(app + 'src/main/res/values/colors.xml', [
    ('#9649b8', '#B3121B'),
    ('#181818', '#120A0B'),
    ('#242424', '#1F0C0E'),
    ('#232323', '#1F0C0E'),
])

for path in glob.glob(app + 'src/main/res/drawable*/mine_button_*.9.png'):
    img = Image.open(path).convert('RGBA')
    px = img.load()
    for x in range(img.width):
        for y in range(img.height):
            r, g, b, a = px[x, y]
            h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            if s > 0.2 and 0.7 < h < 0.9:
                r, g, b = colorsys.hls_to_rgb(0.99, l * 0.85, min(1, s * 1.4))
                px[x, y] = (round(r * 255), round(g * 255), round(b * 255), a)
    img.save(path)
