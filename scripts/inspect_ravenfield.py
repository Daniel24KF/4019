#!/usr/bin/env python3
"""Inspect an extracted Unity player locally, without executing it or installing packages."""
import argparse
import os
import re
import sys
from pathlib import Path

VERSION = re.compile(rb'(?<![\d.])((?:20\d\d|6000|5)\.\d+\.\d+[abfp]\d+)(?!\d)')
LIMIT = 4 * 1024 * 1024


def scan_version(path):
    try:
        with path.open('rb') as file:
            return sorted({m.decode('ascii') for m in VERSION.findall(file.read(LIMIT))})
    except OSError as exc:
        print('  Could not read {}: {}'.format(path, exc))
        return []


def find_data(root):
    result = []
    # Bound the search and never follow directory symlinks. Stop descending into
    # data directories: asset subdirectories cannot contain another player.
    for current, dirs, files in os.walk(root, followlinks=False, onerror=lambda e: print('  Search error:', e)):
        dirs[:] = sorted(d for d in dirs if not (Path(current) / d).is_symlink())
        p = Path(current)
        if p.name.lower().endswith('_data') or (p.name == 'Data' and p.parent.name == 'Resources'):
            if 'globalgamemanagers' in files or 'globalgamemanagers.assets' in files or 'Managed' in dirs or 'il2cpp_data' in dirs:
                result.append(p)
                dirs[:] = []
        if len(p.relative_to(root).parts) >= 6:
            dirs[:] = []
    return result


def inspect(data):
    player = data.parent
    # macOS Unity .app has its binaries under Contents/MacOS.
    if player.name == 'Resources' and player.parent.name == 'Contents':
        player = player.parent
    print('\nData directory:', data)
    for name in ('globalgamemanagers', 'globalgamemanagers.assets', 'level0'):
        path = data / name
        if path.is_file():
            found = scan_version(path)
            print('  {}: {}'.format(name, ', '.join(found) if found else 'no version string in first 4 MiB'))
    managed = data / 'Managed'
    assembly = (managed / 'Assembly-CSharp.dll').is_file()
    managed_dlls = list(managed.glob('*.dll')) if managed.is_dir() else []
    il2cpp_data = data / 'il2cpp_data'
    metadata = il2cpp_data / 'Metadata' / 'global-metadata.dat'
    native = [p for p in (player / 'GameAssembly.dll', player / 'GameAssembly.so',
                           player / 'libil2cpp.so', player / 'MacOS' / 'GameAssembly.dylib') if p.is_file()]
    print('  Managed DLLs:', len(managed_dlls), '(Assembly-CSharp.dll: {})'.format('yes' if assembly else 'no'))
    print('  IL2CPP metadata:', 'present' if metadata.is_file() else 'not found')
    print('  IL2CPP native candidates:', ', '.join(str(p) for p in native) or 'not found')
    if metadata.is_file() and native:
        verdict = 'IL2CPP likely (metadata and native binary found)'
    elif metadata.is_file():
        verdict = 'IL2CPP possible (metadata found; native binary not located)'
    elif assembly:
        verdict = 'Mono likely (Assembly-CSharp.dll found; no IL2CPP metadata found)'
    else:
        verdict = 'inconclusive; partial, unusual or unsupported layout'
    print('  Backend:', verdict)
    steam = []
    for directory in (player, managed, data / 'Plugins', data / 'Plugins' / 'x86_64'):
        if directory.is_dir():
            try:
                steam.extend(str(p) for p in directory.iterdir() if p.is_file() and 'steam' in p.name.lower())
            except OSError as exc:
                print('  Could not list {}: {}'.format(directory, exc))
    print('  Steam-named files (common locations only):', ', '.join(steam) or 'none found')
    print('  Note: version strings are candidates, not proof; compare with this build\'s Player.log.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', help='extracted game folder or Unity *_Data folder (not an archive)')
    args = parser.parse_args()
    root = Path(args.folder).expanduser()
    if not root.is_dir():
        print('Error: supply an existing extracted folder, not a .rar file.', file=sys.stderr)
        return 2
    root = root.resolve()
    print('Read-only inspection; no game binaries will be run.')
    matches = find_data(root)
    if not matches:
        print('No recognizable Unity player data folder found within six levels. Try the game folder itself; a partial or compressed build may not be detected.')
        return 2
    for data in matches:
        inspect(data)
    print('\nA released player is not an editable Unity project. See README.md for next steps.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
