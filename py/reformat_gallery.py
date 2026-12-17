import hashlib
import os.path
import re
from pathlib import Path
import shutil
import subprocess
import sys
import yaml

ORIG_POSTS_DIR = '_posts'
REFORMATTED_POSTS_DIR = '_posts2'

POST_RE = re.compile(
    r'^(\d{4})-(\d{2})-(\d{2})-(.+)\.md$'
)

def get_image_width(path):
    return int(subprocess.run(['identify', '-format', '%w', path],
                check=True, capture_output=True, encoding='utf-8').stdout)

def get_image_height(path):
    return int(subprocess.run(['identify', '-format', '%h', path],
                check=True, capture_output=True, encoding='utf-8').stdout)

def image_resize(src_path, dest_path, height='', width=''): 
    subprocess.run(['convert', src_path,
        '-resize', f'{width}x{height}',
        '-strip',
        '-sampling-factor', '4:2:0',
        '-quality', '50',
        '-interlace', 'Plane',
        dest_path], check=True)

def reformat(content, post):

    if (m := POST_RE.match(post.name)) is None:
        return content

    if not content.startswith('---\n'):
        return content

    end = content.find('\n---', 4)
    if end < 0:
        return content

    data = yaml.safe_load(content[4:end])

    if not isinstance(data, dict) or 'gallery' not in data:
        return content

    gallery = data['gallery']

    if not isinstance(gallery, list):
        raise ValueError(f'{post}: gallery is not a list')

    new_gallery = []
    for item in gallery:
        if not isinstance(item, str):
            raise ValueError(f'{post}: gallery item is not a str: {item!r}')

        paths = item.split(':')
        if len(paths) not in (1, 2):
            raise ValueError(f'{post}: gallery item has 0 or 3+ items: {item!r}')
        if not all(p.endswith('.jpg') for p in paths):
            raise ValueError(f'{post}: some paths are not jpg: {item}')
        if len(paths) == 1:
            small = './' + paths[0]
            full = None
        else:
            full, small = paths
            full = './' + full
            small = './' + small
        
        hex_id = hashlib.sha256(Path('./' + small).read_bytes()).hexdigest()[:10]
        if not small.endswith('.jpg'):
            raise ValueError(f'{post}: small is not a jpeg: {small}')
        if full and not full.endswith('.jpg'):
            raise ValueError(f'{post}: full is not a jpeg: {full}')
        
        new_full_path = os.path.join('assets', 'q', m.group(1), m.group(2), m.group(3), f'{hex_id}.jpg') 
        new_small_path = os.path.join('assets', 'q', m.group(1), m.group(2), m.group(3), f'{hex_id}.300.jpg') 

        os.makedirs(os.path.dirname(new_full_path), exist_ok=True)
        main_image = full or small    
        shutil.copy2(main_image, new_full_path)
        width = get_image_width(main_image)
        height = get_image_height(main_image)
        if width > height and height > 300:
            image_resize(main_image, new_small_path, height='300') 
        elif height > width and width > 300:
            image_resize(main_image, new_small_path, width='300')
        else:
            shutil.copy2(main_image, new_small_path)
        if full:
            os.remove(full)
        if small:
            os.remove(small)

        new_gallery.append(f'{hex_id}|')

    data['gallery'] = new_gallery

    return ('---\n' + yaml.safe_dump(data, allow_unicode=True, sort_keys=False) +
            '---' + content[end + 4:])


for post in Path(ORIG_POSTS_DIR).glob('*'):
    try:
        content = post.read_text(encoding='utf-8')
        content2 = reformat(content, post)
        os.makedirs(REFORMATTED_POSTS_DIR, exist_ok=True)
        (Path(REFORMATTED_POSTS_DIR) / post.name).write_text(content2)
    except:
        print(f'post: {post}', file=sys.stderr)
        raise
