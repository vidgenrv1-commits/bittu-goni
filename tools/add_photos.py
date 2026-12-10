"""Add wedding photos to the site's Gallery.

Put the photos in a folder with one sub-folder per ceremony, named like the ceremony:

    photos/
      Haldi/      IMG_0012.jpg  IMG_0013.jpg ...
      Mehndi/     ...
      Phere/      ...

Then, from the repo folder, run:

    python tools/add_photos.py "C:/path/to/photos" --push

Every photo is turned the right way up, resized for the web (2000 px full size and a
640 px thumbnail), saved under gallery/<ceremony>/ and listed in gallery/photos.json, which
the site reads. Photos already added are skipped, so it is safe to run again with more photos.
Without --push it only prepares the files; commit and push them yourself.

Needs Python 3 and Pillow (pip install pillow). iPhone HEIC photos also need: pip install pillow-heif
"""
import argparse, hashlib, json, os, re, subprocess, sys
from PIL import Image, ImageOps

try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:
    pass

CEREMONIES = ['Ganesh Nimantran', 'Baan', 'Mayra', 'Lagan Dastur', 'Sangeet', 'Engagement',
              'Haldi', 'Mehndi', 'Bindori', 'Nikasi', 'Baraat', 'Phere']
EXT = {'.jpg', '.jpeg', '.png', '.webp', '.heic', '.heif', '.tif', '.tiff'}
FULL, THUMB = 2000, 640


def ceremony_name(folder):
    t = re.sub(r'[-_]+', ' ', folder).strip()
    for c in CEREMONIES:
        if c.lower() == t.lower():
            return c
    return t.title()


def slug(name):
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-') or 'other'


def save(im, path, size, q):
    im = im.copy()
    im.thumbnail((size, size), Image.LANCZOS)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, 'JPEG', quality=q, optimize=True, progressive=True)
    return im.size


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('source', help='folder with one sub-folder per ceremony')
    ap.add_argument('--ceremony', help='put every photo in SOURCE under this one ceremony instead')
    ap.add_argument('--repo', default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))), help='site folder (default: this repo)')
    ap.add_argument('--push', action='store_true', help='commit and push to GitHub when done')
    a = ap.parse_args()

    gal = os.path.join(a.repo, 'gallery')
    mf = os.path.join(gal, 'photos.json')
    data = json.load(open(mf, encoding='utf-8')) if os.path.exists(mf) else {'photos': []}
    seen = {p.get('id') for p in data['photos']}

    jobs = []
    for root, _, files in os.walk(a.source):
        rel = os.path.relpath(root, a.source)
        cer = a.ceremony or (ceremony_name(rel.split(os.sep)[0]) if rel != '.' else 'Wedding')
        for f in sorted(files):
            if os.path.splitext(f)[1].lower() in EXT:
                jobs.append((cer, os.path.join(root, f)))
    if not jobs:
        sys.exit('No photos found in ' + a.source)

    added = 0
    for i, (cer, src) in enumerate(jobs, 1):
        fp = hashlib.sha1(open(src, 'rb').read()).hexdigest()[:16]
        if fp in seen:
            continue
        try:
            im = ImageOps.exif_transpose(Image.open(src))
            if im.mode in ('RGBA', 'LA', 'P'):
                im = im.convert('RGBA')
                bg = Image.new('RGB', im.size, (255, 255, 255))
                bg.paste(im, mask=im.getchannel('A'))
                im = bg
            im = im.convert('RGB')
        except Exception as e:
            print('  skipped', src, '-', e)
            continue
        d = slug(cer)
        n = sum(1 for p in data['photos'] if p['src'].startswith(f'gallery/{d}/')) + 1
        name = f'{n:04d}.jpg'
        w, h = save(im, os.path.join(gal, d, name), FULL, 82)
        save(im, os.path.join(gal, d, 't', name), THUMB, 78)
        data['photos'].append({'src': f'gallery/{d}/{name}', 'thumb': f'gallery/{d}/t/{name}',
                               'w': w, 'h': h, 'c': cer, 'cap': '', 'id': fp})
        seen.add(fp)
        added += 1
        print(f'  [{i}/{len(jobs)}] {cer}: {os.path.basename(src)}')

    order = {c: i for i, c in enumerate(CEREMONIES)}
    data['photos'].sort(key=lambda p: (order.get(p['c'], 99), p['src']))
    os.makedirs(gal, exist_ok=True)
    json.dump(data, open(mf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'Added {added} photos, {len(data["photos"])} in the gallery now.')

    if a.push and added:
        git = ['git', '-C', a.repo]
        subprocess.run(git + ['add', 'gallery'], check=True)
        subprocess.run(git + ['commit', '-q', '-m', f'Gallery: add {added} photos'], check=True)
        subprocess.run(git + ['push', '-q', 'origin', 'main'], check=True)
        print('Pushed. The photos show on the site in a minute or two.')


if __name__ == '__main__':
    main()
