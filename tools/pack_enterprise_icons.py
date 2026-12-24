"""Pack EnterpriseIcons PNGs into an offline copy of the device original DLL."""
import argparse
import ctypes
from ctypes import wintypes
import hashlib
import io
import json
from pathlib import Path
import shutil
import tempfile

import pefile
from PIL import Image


def inspect(path):
    pe = pefile.PE(str(path))
    resources = {}
    for kind in pe.DIRECTORY_ENTRY_RESOURCE.entries:
        for name in kind.directory.entries:
            for lang in name.directory.entries:
                key = (kind.id or str(kind.name), str(name.name or name.id), lang.id)
                resources[key] = pe.get_data(lang.data.struct.OffsetToData, lang.data.struct.Size)
    return pe, resources


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so all verification checks remain enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--original', required=True, type=Path)
    parser.add_argument('--resolution', required=True, choices=['480x800', '540x960', '720x1280', '768x1280', '1080x1920', '1440x2560'])
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    original, output = args.original.resolve(), args.output.resolve()
    if output.exists() or not original.is_file():
        parser.error('Use an existing local original and a new output path.')
    # Only offline files on fixed local drives; never write directly to a mounted phone.
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.GetDriveTypeW.argtypes = [wintypes.LPCWSTR]
    if any(kernel.GetDriveTypeW(p.anchor) != 3 for p in (original, output)):
        parser.error('Copy the original to a fixed local drive and select a local output.')
    expected_name = 'EnterpriseIconsAssets' + args.resolution + '.dll'
    if original.name.lower() != expected_name.lower():
        parser.error('Original filename must match the selected resolution.')
    old, old_resources = inspect(original)
    if old.FILE_HEADER.Machine != 0x1C4:
        parser.error('This phone packing helper requires the original ARMNT (0x1c4) DLL.')
    png_root = Path(__file__).resolve().parents[1] / 'assets/enterprise-file-icons'
    index = json.loads((png_root / 'index.json').read_text(encoding='utf-8'))
    expected_hashes = {r['file']: r['sha256'] for r in index['resources']}
    replacements = {}
    for family in ('XAP', 'AETX'):
        for size in ('LARGE', 'MEDIUM', 'SMALL'):
            name = family + 'FILEICON_' + size
            key = (10, name, 1033)
            rel = 'png/' + args.resolution + '/' + name + '.png'
            data = (png_root / rel).read_bytes()
            if hashlib.sha256(data).hexdigest() != expected_hashes[rel]:
                raise ValueError('PNG hash mismatch: ' + rel)
            if key not in old_resources:
                raise ValueError('Missing original resource: ' + name)
            if Image.open(io.BytesIO(data)).size != Image.open(io.BytesIO(old_resources[key])).size:
                raise ValueError('Canvas mismatch: ' + name)
            replacements[key] = data
    kernel.BeginUpdateResourceW.argtypes = [wintypes.LPCWSTR, wintypes.BOOL]
    kernel.BeginUpdateResourceW.restype = wintypes.HANDLE
    kernel.UpdateResourceW.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.LPCWSTR, wintypes.WORD, ctypes.c_void_p, wintypes.DWORD]
    kernel.EndUpdateResourceW.argtypes = [wintypes.HANDLE, wintypes.BOOL]
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        candidate = Path(tmp) / expected_name
        shutil.copyfile(original, candidate)
        handle = kernel.BeginUpdateResourceW(str(candidate), False)
        if not handle:
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            for (kind, name, lang), data in replacements.items():
                buf = ctypes.create_string_buffer(data)
                if not kernel.UpdateResourceW(handle, ctypes.c_void_p(kind), name, lang, buf, len(data)):
                    raise ctypes.WinError(ctypes.get_last_error())
            result = kernel.EndUpdateResourceW(handle, False)
            handle = None
            if not result:
                raise ctypes.WinError(ctypes.get_last_error())
        finally:
            if handle:
                kernel.EndUpdateResourceW(handle, True)
        pe = pefile.PE(str(candidate))
        pe.OPTIONAL_HEADER.CheckSum = pe.generate_checksum()
        pe.write(str(candidate))
        new, new_resources = inspect(candidate)
        assert new.FILE_HEADER.Machine == old.FILE_HEADER.Machine
        assert new.verify_checksum()
        assert old_resources.keys() == new_resources.keys()
        for key, data in old_resources.items():
            assert new_resources[key] == replacements.get(key, data), key
        assert [s.Name for s in old.sections] == [s.Name for s in new.sections]
        for section in old.sections:
            if section.Name.rstrip(b'\0') != b'.rsrc':
                other = next(s for s in new.sections if s.Name == section.Name)
                assert section.get_data() == other.get_data(), section.Name
        with output.open('xb') as out:
            out.write(candidate.read_bytes())
    print(json.dumps({'output': str(output), 'sha256': hashlib.sha256(output.read_bytes()).hexdigest(), 'machine': 'ARMNT', 'replaced_pngs': 6, 'resource_inventory_preserved': True, 'non_resource_sections_preserved': True, 'phone_written': False}, indent=2))


if __name__ == '__main__':
    main()
