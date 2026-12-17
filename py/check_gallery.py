import os
import sys
import re
from pathlib import Path
import yaml

# PATH_RE = re.compile(
#    r'^/assets/qsl/\d{4}/[^/:]+/(?:'
#    r'[^/:]+_(?:full|small)\.jpg|'
#    r'(?:full|small)/[^/:]+\.jpg'
#    r')$'
# )

images = {} # what : where

for post in Path('_posts').glob('*.md'):
    content = post.read_text(encoding='utf-8')
    if not content.startswith('---\n'):
        continue

    end = content.find('\n---', 4)
    if end < 0:
        continue

    try:
        data = yaml.safe_load(content[4:end])
    except yaml.YAMLError as e:
        print(f'{post}: YAML error: {e}')
        continue

    if not isinstance(data, dict) or 'gallery' not in data:
        continue

    gallery = data['gallery']

    if not isinstance(gallery, list):
        print(post) # print(f'{post}: gallery is not a list')
        continue

    for item in gallery:
        if not isinstance(item, str):
            print(post) # print(f'{post}: invalid item: {item!r}')
            continue

        paths = item.split(':')
        if len(paths) not in (1, 2):
            print(post)
            print(f'{post}: wrong paths count: {item!r}', file=sys.stderr)
            break
        if len(paths) == 2 and paths[0] == paths[1]:
            print(post)
            print(f'{post}: same small and full: {paths[0]}', file=sys.stderr)
            break
        invalid = False
        for p in set(paths):
            if not os.path.exists('./' + p):
                print(post)
                print(f'{post}: no file: {p}', file=sys.stderr)
                invalid = True
            if not p.endswith('.jpg'):
                print(post)
                print(f'{post}: not a jpeg: {p}', file=sys.stderr)
                invalid = True
            if p in images:
                print(post)
                print(f'{post}: used in {images[p]}: {p}', file=sys.stderr)
                invalid = True
            images[p] = post
        if invalid:
            break
