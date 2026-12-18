import hashlib
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

post_id = sys.argv[1]
post_gallery = sys.argv[2:] # <path>|<alt>
if (m := re.compile(r'^(\d{4})-(\d{2})-(\d{2})-(.+)$').fullmatch(post_id)) is None:
    raise ValueError(f'Wrong format of post_id; should be YYYY-MM-DD-slug: {post_id}')

script_dir = Path(__file__).resolve().parent

IMAGES_DIR = script_dir.parent / 'assets' / 'q' / m.group(1) / m.group(2) / m.group(3)

POST_PATH = script_dir.parent / '_posts' / (post_id + '.md')

EDITOR = ['mousepad', '--disable-server']


def get_image_width(path):
    return int(subprocess.run(['identify', '-format', '%w', path],
                check=True, capture_output=True, encoding='utf-8').stdout)

def get_image_height(path):
    return int(subprocess.run(['identify', '-format', '%h', path],
                check=True, capture_output=True, encoding='utf-8').stdout)

def image_resize(src_path, dest_path, height='', width=''): 
    subprocess.run(['convert', str(src_path),
        '-resize', f'{width}x{height}',
        # '-strip',
        # '-sampling-factor', '4:2:0',
        # '-quality', '50',
        # '-interlace', 'Plane',
        str(dest_path)], check=True)

def get_pages(path):

    output = subprocess.run(['pdfinfo', path], check=True, capture_output=True, encoding='utf-8').stdout
    for line in output.split('\n'):
        if line.startswith('Pages:'):
            return int(line.split()[-1])
    raise ValueError(f'Can not get pages count: {path}')


with tempfile.TemporaryDirectory() as tmpdir:
    # translate images to temporary
    images = []
    gallery = []

    def add_jpeg_to_gallery(path, alt):
        hex_id = hashlib.sha256(Path(path).read_bytes()).hexdigest()[:10]
        full_path = os.path.join(tmpdir, f'{hex_id}.jpg')
        small_path = os.path.join(tmpdir, f'{hex_id}.300.jpg')
        width = get_image_width(path)
        height = get_image_height(path)

        # generate full image
        if width > height and width > 1200:
            image_resize(path, full_path, width='1200') 
        elif height > width and height > 1000:
            image_resize(path, full_path, height='1000')
        else:
            shutil.copy2(path, full_path)

        # generate small image
        if width > height and height > 300:
            image_resize(path, small_path, height='300') 
        elif height > width and width > 300:
            image_resize(path, small_path, width='300')
        else:
            shutil.copy2(path, small_path)
        if not os.path.exists(full_path):
            raise ValueError(f'No full path: {full_path}')
        if not os.path.exists(small_path):
            raise ValueError(f'No small path: {small_path}')
        images.append(full_path)
        images.append(small_path)
        print(f'In gallery: {full_path} | {small_path}')
        gallery.append(f'{hex_id}|{alt}')


    for arg in post_gallery:
        arg_parts = arg.split('|')
        path = arg_parts[0]

        if path.endswith('.jpg'):

            if len(arg_parts) != 2:
                raise ValueError(f'Path with alt expected: {arg}')
            add_jpeg_to_gallery(path, arg_parts[1])

        elif path.endswith('.png'):

            if len(arg_parts) != 2:
                raise ValueError(f'Path with alt expected: {arg}')
            png_hex_id = hashlib.sha256(Path(path).read_bytes()).hexdigest()[:10]
            jpeg_path = os.path.join(tmpdir, f'{png_hex_id}.jpg')
            subprocess.run(['convert', path, jpeg_path], check=True)
            add_jpeg_to_gallery(jpeg_path, arg_parts[1])

        elif path.endswith('.pdf'):

            pages = get_pages(path)
            if len(arg_parts) != 1 + pages:
                raise ValueError(f'Path with alt for each page expected: {arg}')
            # convert pdf to jpeg and use jpeg processing
            pdf_hex_id = hashlib.sha256(Path(path).read_bytes()).hexdigest()[:10]
            jpeg_path_start = os.path.join(tmpdir, pdf_hex_id)
            subprocess.run(['pdftoppm', '-jpeg',
                    # '-jpegopt', 'quality=80,optimize=y',
                    path, jpeg_path_start], check=True)
            for page in range(pages):
                if arg_parts[page + 1] == '-':
                    continue # such alt means "skip page"
                add_jpeg_to_gallery(f'{jpeg_path_start}-{page + 1}.jpg', arg_parts[page + 1])

        else:
            raise ValueError(f'Is not a jpeg or pdf: {path}')


    with tempfile.NamedTemporaryFile(mode='w+', suffix='.md') as tmp:
        # make dummy qsl file
        tmp.write(textwrap.dedent(f'''
            ---
            title: 
            kind:
            mail_to: mailto:
            report_sent: 
            responce_sent:
            responce_received:
            serie:
            receptions:
              - frequency: 
                language: 
                date: 
                time: 
                location: Moscow, Russia (inside city)
                receiver: Airspy HF+ Discovery
                antenna: YouLoop
                station: 
                youtube_id: 
            gallery:
        ''').lstrip('\n'))
        for g in gallery:
            tmp.write(f'  - {g}\n')
        tmp.write('---\n')
        tmp.flush()

        subprocess.run([*EDITOR, tmp.name], check=True)

        content = Path(tmp.name).read_text()

        if content:
            # cp images
            os.makedirs(IMAGES_DIR, exist_ok=True)
            for image in images:
                shutil.copy2(image, str(IMAGES_DIR))
            POST_PATH.write_text(content)
            print(f'Created {POST_PATH}, {len(content)} bytes')
        else:
            print('Cancelled')
