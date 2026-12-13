"""Validate JSON, atlas sprite aliases and yu's six UV faces without a client."""
import json
from pathlib import Path
from PIL import Image

R = Path(__file__).resolve().parents[1]
json_files = [R / 'pack.mcmeta', *sorted((R / 'assets').rglob('*.json'))]
for path in json_files:
    json.loads(path.read_text(encoding='utf-8'))
atlas = json.loads((R / 'assets/minecraft/atlases/items.json').read_text(encoding='utf-8'))
sprites = {s.get('sprite', s.get('resource')): s.get('resource') for s in atlas['sources'] if s['type'] == 'minecraft:single'}
model = json.loads((R / 'assets/oa/models/item/yu.json').read_text(encoding='utf-8'))
base = json.loads(__import__('subprocess').check_output(['git', '-C', str(R), 'show', 'HEAD:assets/oa/models/item/yu.json'], text=True))
assert model['display'] == base['display'], 'held/GUI transforms changed'
assert len(model['elements']) == 1
for face, value in model['elements'][0]['faces'].items():
    assert value['uv'] == [0, 0, 16, 16]
    sprite = model['textures'][value['texture'][1:]]
    assert sprite in sprites, sprite
    namespace, resource = sprites[sprite].split(':')
    path = R / 'assets' / namespace / 'textures' / (resource + '.png')
    with Image.open(path) as im:
        im.verify()
    with Image.open(path) as im:
        assert im.mode == 'RGBA'
        assert all(n > 0 and n & (n-1) == 0 for n in im.size)
        assert im.getextrema()[3] == (255, 255)
assert json.loads((R / 'assets/oa/items/yu.json').read_text())['model']['model'] == 'oa:item/yu'
# OA material sprites intentionally alias vanilla block textures in the item atlas.
for path in (R / 'assets/oa/models').rglob('*.json'):
    data = json.loads(path.read_text(encoding='utf-8'))
    for tex in data.get('textures', {}).values():
        if isinstance(tex, dict):
            tex = tex['sprite']
        if not tex.startswith('oa:'):
            continue
        resource = sprites.get(tex, tex)
        ns, name = resource.split(':')
        if ns == 'oa':
            assert (R / 'assets/oa/textures' / (name + '.png')).is_file(), (path, tex)
print(f'PASS: {len(json_files)} JSONs; all OA model textures resolve via atlas; six yu PNG/UV/sprites; display transforms and item ID preserved')
