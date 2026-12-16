
import re
from pathlib import Path
import yaml

PATH_RE = re.compile(
    r'^/assets/qsl/\d{4}/[^/:]+/(?:'
    r'[^/:]+_(?:full|small)\.jpg|'
    r'(?:full|small)/[^/:]+\.jpg'
    r')$'
)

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
        if len(paths) not in (1, 2) or not all(PATH_RE.fullmatch(p) for p in paths):
            print(post) # print(f'{post}: invalid gallery entry: {item}')
            break
