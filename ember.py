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


import os
os.makedirs(res + 'drawable-nodpi', exist_ok=True)

def cube(size):
    # тот же куб, что в ember.ico
    img = Image.new('RGBA', (1024, 1024))
    d = ImageDraw.Draw(img)
    def face(points, color):
        d.polygon([(x * 4, y * 4) for x, y in points], fill=color)
    face([(128, 28), (216, 76), (128, 128), (40, 76)], (224, 74, 79, 255))
    face([(40, 76), (128, 128), (128, 228), (40, 180)], (164, 22, 26, 255))
    face([(128, 128), (216, 76), (216, 180), (128, 228)], (111, 15, 18, 255))
    return img.resize((size, size), Image.LANCZOS)

icon_bg = Image.new('RGBA', (432, 432), (24, 6, 8, 255))
icon_fg = Image.new('RGBA', (432, 432))
icon_fg.alpha_composite(cube(240), (96, 96))
full = icon_bg.copy()
full.alpha_composite(cube(340), (46, 46))
for path in glob.glob(res + 'mipmap-*dpi/ic_launcher*.webp'):
    name = os.path.basename(path)
    src = icon_bg if 'background' in name else icon_fg if 'foreground' in name else full
    size = Image.open(path).size
    src.resize(size, Image.LANCZOS).save(path, lossless=True)
for path in glob.glob(res + 'drawable*/ic_pojav_full.webp'):
    cube(Image.open(path).width).save(path, lossless=True)
cube(192).save(res + 'drawable-nodpi/ember_cube.png')

# темы из ПК-версии: (файл, цвет фона, свечение, ядро, частицы)
def theme(name, bgc, glow, core, dots):
    img = Image.new('RGBA', (900, 1600), bgc + (255,))
    light = Image.new('RGBA', img.size)
    d = ImageDraw.Draw(light)
    d.ellipse([-200, 1150, 1100, 2100], fill=glow + (190,))
    d.ellipse([500, -250, 1150, 350], fill=glow + (90,))
    img.alpha_composite(light.filter(ImageFilter.GaussianBlur(150)))
    d = ImageDraw.Draw(img)
    random.seed(name)
    if name in ('default', 'bloodmoon'):
        claws(img, 560, 130, 880, 30, 115)
        d = ImageDraw.Draw(img)
    if name == 'bloodmoon':
        d.ellipse([90, 120, 300, 330], fill=glow + (255,))
    if name == 'matrix':
        for x in range(12, 900, 36):
            top = random.randint(-200, 1400)
            for i in range(random.randint(6, 18)):
                d.rectangle([x, top + i * 30, x + 8, top + i * 30 + 16], fill=core + (40 + i * 10,))
    else:
        for _ in range(dots):
            x, y, r = random.random() * 900, random.random() * 1600, random.randint(2, 6)
            box = [x, y, x + r * (3 if name == 'sakura' else 1), y + r * (2 if name == 'sakura' else 1)]
            d.ellipse(box, fill=((255, 255, 255) if name in ('newyear', 'cosmos') else core) + (255,))
    img.save(res + 'drawable-nodpi/ember_bg_%s.png' % name)

theme('default', (18, 14, 14), (135, 14, 22), (232, 46, 54), 70)
theme('dark', (20, 20, 20), (110, 18, 24), (214, 52, 58), 40)
theme('superdark', (5, 5, 5), (90, 10, 16), (200, 40, 48), 30)
theme('newyear', (11, 26, 21), (28, 120, 78), (226, 70, 76), 260)
theme('bloodmoon', (14, 3, 5), (190, 18, 44), (255, 92, 78), 50)
theme('neon', (10, 10, 24), (150, 24, 230), (40, 230, 255), 90)
theme('embers', (15, 8, 4), (230, 90, 12), (255, 190, 70), 220)
theme('matrix', (2, 10, 4), (10, 160, 50), (120, 255, 150), 0)
theme('cosmos', (7, 8, 22), (70, 70, 230), (200, 150, 255), 280)
theme('sakura', (21, 10, 18), (220, 80, 140), (255, 190, 215), 110)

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
    edit(path, [('android:background="@color/background_app"', 'android:background="@drawable/ember_bg_default"')])
print('Ember theme applied')

# Ссылки, заголовок и выбор фона
edit(res + 'values/strings.xml', [(r'(name="discord_invite"[^>]*>)[^<]*<', r'\1https://discord.gg/vvp2gCQN6<')])

def button(ident, icon, text, after):
    return ('<com.kdt.mcgui.LauncherMenuButton android:id="@+id/%s" style="@style/LauncherMenuButton.Universal" '
            'android:layout_width="match_parent" android:drawableStart="@drawable/%s" android:text="%s" '
            '%s />\n') % (ident, icon, text, after)

for path in glob.glob(res + 'layout*/fragment_launcher.xml'):
    title = button('ember_title', 'ember_cube', 'Ember Launcher', 'app:layout_constraintTop_toTopOf="parent"')
    bg = button('ember_bg_button', 'ember_cube', 'Выбрать фон', 'app:layout_constraintTop_toBottomOf="@id/open_files_button"')
    s = open(path, encoding='utf-8').read()
    s = s.replace('@string/mcl_tab_wiki', 'Telegram')
    for ident in ('news_button', 'social_divider', 'discord_button'):
        pattern = r'(android:id="@\+id/%s"[^>]*?)app:layout_constraintTop_toTopOf="parent"' % ident
        s, n = re.subn(pattern, r'\1app:layout_constraintTop_toBottomOf="@id/ember_title"', s)
        assert n or ident == 'social_divider', (path, ident)
    first = re.search(r'<com\.kdt\.mcgui\.LauncherMenuButton\s+android:id="@\+id/news_button"', s).start()
    s = s[:first] + title + s[first:]
    last = s.rindex('</androidx.constraintlayout.widget.ConstraintLayout>', 0, s.index('</ScrollView>'))
    s = s[:last] + bg + s[last:]
    open(path, 'w', encoding='utf-8').write(s)

java = app + 'src/main/java/net/kdt/pojavlaunch/fragments/MainMenuFragment.java'
code = r"""
    private final androidx.activity.result.ActivityResultLauncher<String> mPickBackground =
            registerForActivityResult(new androidx.activity.result.contract.ActivityResultContracts.GetContent(), uri -> {
                if (uri == null || getContext() == null) return;
                try (java.io.InputStream in = requireContext().getContentResolver().openInputStream(uri);
                     java.io.OutputStream out = new java.io.FileOutputStream(customBackground())) {
                    byte[] buffer = new byte[8192];
                    int read;
                    while ((read = in.read(buffer)) != -1) out.write(buffer, 0, read);
                } catch (Exception e) {
                    Toast.makeText(requireContext(), "Не удалось открыть картинку", Toast.LENGTH_LONG).show();
                    return;
                }
                saveBackground(10);
            });

    private File customBackground() {
        return new File(requireContext().getFilesDir(), "ember_custom_bg");
    }

    private void saveBackground(int index) {
        LauncherPreferences.DEFAULT_PREF.edit().putInt("ember_theme", index).apply();
        applyBackground();
    }

    private void applyBackground() {
        View view = getView();
        if (view == null) return;
        int index = LauncherPreferences.DEFAULT_PREF.getInt("ember_theme", 0);
        if (index == 10 && customBackground().exists()) {
            android.graphics.BitmapFactory.Options options = new android.graphics.BitmapFactory.Options();
            options.inJustDecodeBounds = true;
            android.graphics.BitmapFactory.decodeFile(customBackground().getPath(), options);
            options.inSampleSize = 1;
            while (Math.max(options.outWidth, options.outHeight) / options.inSampleSize > 2048) options.inSampleSize *= 2;
            options.inJustDecodeBounds = false;
            android.graphics.Bitmap bitmap = android.graphics.BitmapFactory.decodeFile(customBackground().getPath(), options);
            if (bitmap != null) {
                view.setBackground(new android.graphics.drawable.BitmapDrawable(getResources(), bitmap));
                return;
            }
        }
        int[] backgrounds = {R.drawable.ember_bg_default, R.drawable.ember_bg_dark, R.drawable.ember_bg_superdark, R.drawable.ember_bg_newyear, R.drawable.ember_bg_bloodmoon, R.drawable.ember_bg_neon, R.drawable.ember_bg_embers, R.drawable.ember_bg_matrix, R.drawable.ember_bg_cosmos, R.drawable.ember_bg_sakura};
        view.setBackgroundResource(backgrounds[index >= 0 && index < backgrounds.length ? index : 0]);
    }

    private void chooseBackground() {
        String[] names = {"По умолчанию", "Тёмный", "Супертёмный", "Новогодняя", "Кровавая луна", "Неон", "Тлеющие угли", "Матрица", "Космос", "Сакура", "Свой фон"};
        new AlertDialog.Builder(requireContext())
                .setTitle("Фон лаунчера")
                .setItems(names, (dialog, which) -> {
                    if (which == 10) mPickBackground.launch("image/*");
                    else saveBackground(which);
                })
                .show();
    }
"""
edit(java, [
    (r'(private mcVersionSpinner mVersionSpinner;\n)', lambda m: m.group(1) + code),
    (r'(mVersionSpinner = view\.findViewById\(R\.id\.mc_version_spinner\);\n)',
     lambda m: m.group(1) + '        view.findViewById(R.id.ember_bg_button).setOnClickListener(v -> chooseBackground());\n'
                            '        applyBackground();\n'),
    (r'Tools\.openURL\(requireActivity\(\), Tools\.URL_HOME\)', 'Tools.openURL(requireActivity(), "https://t.me/ember_launcher")'),
])
print('Ember extras applied')

# Название во всех переводах
for path in glob.glob(res + 'values-*/strings.xml'):
    s = open(path, encoding='utf-8').read()
    s = re.sub(r'(name="app_(?:short_)?name"[^>]*>)[^<]*<', r'\1Ember Launcher<', s)
    open(path, 'w', encoding='utf-8').write(s)
