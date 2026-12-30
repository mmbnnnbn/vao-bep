# Turns the renders into small web pictures and writes docs/art/atlas.json.   python pack.py
import json, os, glob
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..'); out = os.path.join(root, 'docs/art'); os.makedirs(out, exist_ok=True); A = {'pieces': {}, 'ware': {}}
SPAN = {'pot': 2.7, 'wok': 2.9, 'pan': 2.9, 'clay_pot': 2.7, 'bowl': 2.3, 'soup_bowl': 2.3, 'plate': 2.3, 'board': 2.4, 'grill': 2.5, 'steamer': 2.3, 'glass': 2.7, 'blender': 2.7, 'phin': 2.6, 'small_bowl': 2.3, 'dish': 2.3, 'tray': 2.2, 'ladle': 3, 'chopsticks': 3, 'knife': 3, 'tongs': 3, 'whisk': 3, 'mortar': 2.5, 'pestle': 3, 'strainer': 3, 'tile': 2}
# Run only one copy at a time.
for p in glob.glob(root + '/raw/*.png'):
    n = os.path.basename(p)[:-4]; im = Image.open(p); k = im.width // im.height; im.resize((k * 220, 220), Image.LANCZOS).save(f'{out}/{n}.webp', quality=84, method=6); A['pieces'][n.replace('_', ' ')] = k
# Run only one copy at a time.
for p in glob.glob(root + '/rawware/*.png'):
    n = os.path.basename(p)[:-4]; im = Image.open(p); im = im.convert('RGB') if n == 'tile' else im; im.save(f'{out}/w-{n}.webp', quality=86, method=6); A['ware'][n.replace('_', ' ')] = SPAN[n]
json.dump(A, open(out + '/atlas.json', 'w'), separators=(',', ':')); print(len(A['pieces']), 'pieces', len(A['ware']), 'ware', sum(os.path.getsize(f) for f in glob.glob(out + '/*')) // 1024, 'KB')
