"""1.9.50：ゆー（オーバーワーク）を閉じたたばこの箱に作り直す。
使い方: py -3 source/build_yu_1_9_50.py <正面> <背面> <上> <側面(東)> <側面(西)> <底>
（ユーザー提供の6枚の写真。白い背景から箱の範囲を切り出し、各面のテクスチャにする）
"""
import json, sys
from pathlib import Path
from PIL import Image
import numpy as np
R = Path(__file__).resolve().parents[1]
T = R / 'assets/oa/textures/item'
FACES = ['front', 'back', 'top', 'east', 'west', 'bottom']
SIZE = {'front': (160, 264), 'back': (160, 264), 'top': (256, 52), 'east': (56, 264), 'west': (56, 264), 'bottom': (256, 84)}

def crop(path):
    im = Image.open(path).convert('RGB')
    a = np.asarray(im).astype(int)
    m = a.min(2) < 200
    rows = np.where(m.mean(1) > 0.15)[0]; cols = np.where(m.mean(0) > 0.15)[0]
    i = 3   # 箱の縁の白いにじみを避ける
    return im.crop((cols.min() + i, rows.min() + i, cols.max() - i + 1, rows.max() - i + 1))

for name, src in zip(FACES, sys.argv[1:7]):
    crop(src).resize(SIZE[name], Image.LANCZOS).save(T / f'yu_box_{name}.png')

# 箱：幅8.4・高さ14・奥行き3（写真の縦横比 0.6・側面 0.21）。正面は南（GUI で見える面）
X0, X1, Y0, Y1, Z0, Z1 = 3.8, 12.2, 1.0, 15.0, 6.5, 9.5
full = [0, 0, 16, 16]
model = {
    "textures": {"particle": "oa:item/yu_box_front", **{n: f"oa:item/yu_box_{n}" for n in FACES}},
    "elements": [{
        "from": [X0, Y0, Z0], "to": [X1, Y1, Z1],
        "faces": {
            "south": {"texture": "#front", "uv": full},
            "north": {"texture": "#back", "uv": full},
            "up": {"texture": "#top", "uv": full},
            "down": {"texture": "#bottom", "uv": full},
            "east": {"texture": "#east", "uv": full},
            "west": {"texture": "#west", "uv": full},
        }}],
    "display": {
        "gui": {"rotation": [15, -25, 0], "translation": [0, 0, 0], "scale": [0.95, 0.95, 0.95]},
        "firstperson_righthand": {"rotation": [0, 90, 10], "translation": [1, 2, 0], "scale": [1.2, 1.2, 1.2]},
        "firstperson_lefthand": {"rotation": [0, -90, -20], "translation": [1, 2, 0], "scale": [1, 1, 1]},
        "thirdperson_righthand": {"rotation": [0, 90, 0], "translation": [0, 1, 0], "scale": [1.3, 1.3, 1.3]},
        "thirdperson_lefthand": {"rotation": [0, -90, 0], "scale": [0.9, 0.9, 0.9]},
        "ground": {"translation": [0, 3, 0], "scale": [0.65, 0.65, 0.65]},
        "fixed": {"rotation": [0, 180, 0], "scale": [0.9, 0.9, 0.9]},
    },
}
(R / 'assets/oa/models/item/yu.json').write_text(json.dumps(model, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

# アトラス：古い yu の絵を外し、新しい6面を足す
ap = R / 'assets/minecraft/atlases/items.json'
at = json.loads(ap.read_text(encoding='utf-8'))
old = {'oa:item/yu_pack', 'oa:item/yu_peace_reference', 'oa:item/yu_peace_side', 'oa:item/yu_peace_lid', 'oa:item/yu_peace_cigarette'}
at['sources'] = [s for s in at['sources'] if s.get('resource') not in old and not str(s.get('resource', '')).startswith('oa:item/yu_box_')]
at['sources'] += [{"type": "minecraft:single", "resource": f"oa:item/yu_box_{n}", "sprite": f"oa:item/yu_box_{n}"} for n in FACES]
ap.write_text(json.dumps(at, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
for f in ['yu_pack', 'yu_peace_reference', 'yu_peace_side', 'yu_peace_lid', 'yu_peace_cigarette']:
    (T / f'{f}.png').unlink(missing_ok=True)
print('ok')
