import colorsys, glob, random, re
from PIL import Image, ImageDraw, ImageFilter

def edit(path, pairs):
    s = open(path, encoding='utf-8').read()
    for old, new in pairs:
        s, n = re.subn(old, new, s)
        assert n, (path, old)
    open(path, 'w', encoding='utf-8').write(s)

app = 'app_pojavlauncher/'
res = app + 'src/main/res/'
edit(app + 'build.gradle', [(r'Amethyst \(Debug\)', 'Ember Launcher')])
edit(res + 'values/strings.xml', [(r'(name="app_(?:short_)?name"[^>]*>)Amethyst<', r'\1Ember Launcher<')])
edit(res + 'values/colors.xml', [('#9649b8', '#B3121B'), ('#181818', '#120A0B'), ('#242424', '#1F0C0E'), ('#232323', '#1F0C0E')])

for path in glob.glob(res + 'drawable*/mine_button_*.9.png'):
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

def claws(img, x, y, length, width, gap):
    glow = Image.new('RGBA', img.size)
    core = Image.new('RGBA', img.size)
    for i in range(3):
        sx, sy = x + i * gap, y + i * gap * 0.25
        left, right = [], []
        for n in range(41):
            t = n / 40
            cx = sx - length * 0.55 * t + length * 0.12 * t * (1 - t)
            cy = sy + length * t
            w = width * (4 * t * (1 - t)) ** 0.7
            left.append((cx - w / 2, cy))
            right.append((cx + w / 2, cy))
        ImageDraw.Draw(glow).polygon(left + right[::-1], fill=(255, 20, 20, 200))
        ImageDraw.Draw(core).polygon(left + right[::-1], fill=(225, 30, 35, 255))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(width)))
    img.alpha_composite(core)

def background(w, h):
    img = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        k = y / h
        d.line([(0, y), (w, y)], fill=(int(14 + 55 * k * k), 6, 8, 255))
    claws(img, w * 0.62, h * 0.08, h * 0.55, w * 0.035, w * 0.13)
    img = Image.blend(Image.new('RGBA', (w, h), (14, 6, 8, 255)), img, 0.65)
    d = ImageDraw.Draw(img)
    random.seed(7)
    for _ in range(90):
        x, y, r = random.random() * w, h * (1 - random.random() ** 2), random.randint(2, 5)
        d.ellipse([x, y, x + r, y + r], fill=(255, random.randint(60, 140), 30, 255))
    return img

import os
os.makedirs(res + 'drawable-nodpi', exist_ok=True)
background(900, 1600).save(res + 'drawable-nodpi/ember_bg.png')

icon_bg = Image.new('RGBA', (432, 432), (24, 6, 8, 255))
icon_fg = Image.new('RGBA', (432, 432))
claws(icon_fg, 215, 105, 230, 30, 52)
full = icon_bg.copy()
full.alpha_composite(icon_fg)
for path in glob.glob(res + 'mipmap-*dpi/ic_launcher*.webp'):
    name = os.path.basename(path)
    src = icon_bg if 'background' in name else icon_fg if 'foreground' in name else full
    size = Image.open(path).size
    src.resize(size, Image.LANCZOS).save(path, lossless=True)

open(res + 'drawable/ember_card.xml', 'w').write('''<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#66FF2A2A">
  <item>
    <inset android:insetLeft="8dp" android:insetRight="8dp" android:insetTop="4dp" android:insetBottom="4dp">
      <shape>
        <solid android:color="#B3240A0D"/>
        <stroke android:width="1dp" android:color="#99E0242B"/>
        <corners android:radius="14dp"/>
      </shape>
    </inset>
  </item>
</ripple>
''')
edit(res + 'values/styles.xml', [(r'(name="LauncherMenuButton" parent="Widget.AppCompat.Button">\s*<item name="android:background">)[^<]*<', r'\1@drawable/ember_card<')])
for path in glob.glob(res + 'layout*/fragment_launcher.xml'):
    edit(path, [('android:background="@color/background_app"', 'android:background="@drawable/ember_bg"')])
print('Ember theme applied')
