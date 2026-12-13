"""Build the six yu UV textures from the archived December 13 references.

Run: py -3 source/build_yu_1_9_60.py
Front/back/sides/top use the replacement supplied images; bottom uses the earlier supplied image.
Cropping/resampling here is deterministic resource-pack asset preparation.
"""
import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'source/yu_1_9_60'
TEXTURES = ROOT / 'assets/oa/textures/item'
# Insets exclude the white studio background and rounded outside corners.
SPECS = {
    'front': ((176, 80, 948, 1310), (512, 1024)),
    'back': ((176, 80, 948, 1310), (512, 1024)),
    'east': ((427, 35, 695, 1357), (256, 1024)),
    'west': ((419, 28, 702, 1370), (256, 1024)),
    'top': ((60, 525, 1062, 884), (512, 256)),
    'bottom': ((60, 510, 1063, 890), (512, 256)),
}

def main():
    faces = {}
    for face, (box, size) in SPECS.items():
        with Image.open(SOURCE / f'{face}.png') as original:
            im = original.convert('RGBA')
            if box:
                im = im.crop(box)
            im = im.resize(size, Image.Resampling.LANCZOS)
            im.save(TEXTURES / f'yu_box_{face}.png')
            faces[face] = im
    model_path = ROOT / 'assets/oa/models/item/yu.json'
    model = json.loads(model_path.read_text(encoding='utf-8'))
    # Match the new broad/side photo proportions; preserve all display transforms.
    model['elements'][0]['from'] = [3.65, 1.0, 6.4]
    model['elements'][0]['to'] = [12.35, 15.0, 9.6]
    model_path.write_text(json.dumps(model, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    # Offline overview, kept outside the distributable pack.
    preview = Image.new('RGB', (1200, 800), '#30333b')
    draw = ImageDraw.Draw(preview)
    for name, xy, size in [
        ('front', (30, 40), (310, 500)), ('back', (370, 40), (310, 500)),
        ('east', (710, 40), (110, 500)), ('west', (850, 40), (110, 500)),
        ('top', (30, 600), (440, 160)), ('bottom', (520, 600), (440, 160)),
    ]:
        preview.paste(faces[name].resize(size, Image.Resampling.LANCZOS), xy)
        draw.text((xy[0], xy[1]-20), name, fill='white')
    preview.save(ROOT.parent / 'dist/yu-1.9.60-faces.png')
    print('yu: six RGBA textures, model proportions, offline overview built')

if __name__ == '__main__':
    main()
