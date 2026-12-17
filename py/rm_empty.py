import os
import sys

def remove_empty_dirs(root):
    for dirpath, dirnames, filenames in os.walk(root, topdown=False):
        if any(not f.lower().endswith('.jpg') for f in filenames):
            print(f'Not removed: {dirpath}', file=sys.stderr)
            continue

        try:
            os.rmdir(dirpath)
            # print(f'Removed: {dirpath}')
        except OSError:
            pass


if __name__ == '__main__':
    if len(sys.argv) == 1:
        print(f'Start directory expected in argv')
        sys.exit(1)
    remove_empty_dirs(sys.argv[1])
