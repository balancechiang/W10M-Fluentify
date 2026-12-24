"""Prepare Xbox/Solitaire scale resources from an installed package copy; never write to a phone."""
import argparse
import copy
import json
from pathlib import Path
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET

SCALES = (100, 200, 240, 300, 400)
PREFIXES = {"Microsoft.XboxApp": "GamesXboxHub", "Microsoft.MicrosoftSolitaireCollection": "MicrosoftSolitaire"}


def candidates(root):
    result = {}
    for node in root.findall('.//NamedResource'):
        result[node.attrib['uri']] = {
            (item.get('type'),
             tuple(sorted((q.get('name'), q.get('value'), q.get('priority'), q.get('scoreAsDefault'))
                          for q in item.findall('./QualifierSet/Qualifier'))),
             tuple((v.tag, ''.join((v.text or '').split()) if v.tag == 'Base64Value' else (v.text or ''))
                   for v in item if v.tag != 'QualifierSet'))
            for item in node.findall('Candidate')
        }
    return result


def run(command):
    completed = subprocess.run(command, capture_output=True, text=True)
    if completed.returncode:
        raise RuntimeError(completed.stdout + completed.stderr)


def manifest_bytes(path, xbox):
    original = path.read_bytes()
    text = original.decode('utf-8-sig')
    match = re.search(r'<Resources\b[^>]*>.*?</Resources>', text, re.S)
    if not match:
        raise ValueError('Manifest has no Resources element')
    block = match.group()
    existing = {int(v) for v in re.findall(r'\buap:Scale="(\d+)"', block)}
    if not existing:
        raise ValueError('Expected a uap:Scale declaration; inspect this package manually')
    additions = ''.join(f'\n    <Resource uap:Scale="{v}" />' for v in SCALES if v not in existing)
    block = block.replace('</Resources>', additions + '\n  </Resources>')
    text = text[:match.start()] + block + text[match.end():]
    if xbox:
        def tile(m):
            value = m.group()
            if 'Square71x71Logo=' not in value:
                value = value[:-1] + ' Square71x71Logo="Assets\\GamesXboxHubSmallTile.png">'
            return value
        text, count = re.subn(r'<(?:[\w.]+:)?DefaultTile\b[^>]*>', tile, text)
        if count != 1:
            raise ValueError('Expected one Xbox DefaultTile')
        text = re.sub(r'<(?:[\w.]+:)?(?:VisualElements|SplashScreen)\b[^>]*>',
                      lambda m: re.sub(r'\bBackgroundColor="[^"]*"', 'BackgroundColor="#107C10"', m.group()), text)
    data = (b'\xef\xbb\xbf' if original.startswith(b'\xef\xbb\xbf') else b'') + text.encode('utf-8')
    ET.fromstring(data)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package-folder', type=Path, required=True, help='Fresh local installed-package copy')
    parser.add_argument('--package-name', required=True, help='Exact full package name from assets/icon-index.json')
    parser.add_argument('--makepri', type=Path, required=True, help='Windows SDK x64 makepri.exe')
    parser.add_argument('--output', type=Path, required=True, help='New, empty local staging directory')
    parser.add_argument('--registered-manifest', type=Path, help='Optional fresh local AppRepository manifest copy')
    args = parser.parse_args()
    source = args.package_folder.resolve()
    output = args.output.resolve()
    if output == source or source in output.parents or output in source.parents:
        raise ValueError('Source and output directories must not overlap')
    if output.exists() and any(output.iterdir()):
        raise ValueError('Output must be new or empty')
    manifest = ET.parse(source / 'AppxManifest.xml').getroot()
    identity = next(x for x in manifest if x.tag.split('}')[-1] == 'Identity')
    app = identity.attrib['Name']
    if app not in PREFIXES or not args.package_name.startswith(app + '_' + identity.attrib['Version'] + '_'):
        raise ValueError('Package identity/version does not match the requested supported package')
    repo = Path(__file__).resolve().parents[1]
    index = json.loads((repo / 'assets/icon-index.json').read_text(encoding='utf-8'))
    package_prefix = ('data/programs/windowsapps/' + args.package_name + '/').lower()
    assets = {x['path'][len(package_prefix):].replace('\\', '/').lower(): repo / 'assets/icons' / x['path']
              for x in index if x['path'].lower().startswith(package_prefix)}
    if not assets:
        raise ValueError('This exact package has no indexed artwork')
    output.mkdir(parents=True, exist_ok=True)
    build = output / 'build'
    build.mkdir()
    original_dump = build / 'original.xml'
    short_pri = build / 'source.pri'
    shutil.copy2(source / 'resources.pri', short_pri)
    run([str(args.makepri), 'dump', '/if', str(short_pri), '/of', str(original_dump), '/dt', 'detailed', '/o'])
    tree = ET.parse(original_dump)
    root = tree.getroot()
    before = candidates(root)
    additions = []
    for node in root.findall('.//NamedResource'):
        name = node.get('name', '').lower()
        if not name.startswith(PREFIXES[app].lower()) or 'badge' in name or not any(t in name for t in ('applist', 'tile', 'splashscreen', 'storelogo')):
            continue
        original = list(node.findall('Candidate'))
        for item in original:
            qualifiers = {q.get('name'): q.get('value') for q in item.findall('./QualifierSet/Qualifier')}
            if item.get('type') != 'Path' or qualifiers.get('Scale') != '100':
                continue
            value = item.findtext('Value')
            for scale in SCALES[1:]:
                replacement = re.sub('scale-100', f'scale-{scale}', value, flags=re.I)
                if any(c.findtext('Value', '').lower() == replacement.lower() for c in original):
                    continue
                asset = assets.get(replacement.replace('\\', '/').lower())
                if asset is None:
                    raise ValueError('Missing indexed scale artwork: ' + replacement)
                new = copy.deepcopy(item)
                new.find('Value').text = replacement
                for qualifier in new.findall('./QualifierSet/Qualifier'):
                    if qualifier.get('name') == 'Scale':
                        qualifier.set('value', str(scale))
                        qualifier.set('scoreAsDefault', '0.0')
                node.append(new)
                dest = output / replacement.replace('\\', '/')
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(asset, dest)
                additions.append(replacement)
    tree.write(build / 'updated.pri.xml', encoding='utf-8', xml_declaration=True)
    config = build / 'config.xml'
    config.write_text('<resources targetOsVersion="10.0.0" majorVersion="1"><index root="\\" startIndexAt="\\"><default><qualifier name="Language" value="en-US"/><qualifier name="Scale" value="100"/></default><indexer-config type="folder" foldernameAsQualifier="false" filenameAsQualifier="false" qualifierDelimiter="."/><indexer-config type="priinfo" emitStrings="true" emitPaths="true" emitEmbeddedData="true"/></index></resources>', encoding='utf-8')
    # Only the dump is indexed. Keep config and logs outside the index input folder.
    input_folder = build / 'input'
    input_folder.mkdir()
    shutil.move(str(build / 'updated.pri.xml'), input_folder / 'updated.pri.xml')
    run([str(args.makepri), 'new', '/pr', str(input_folder), '/cf', str(config), '/of', str(output / 'resources.pri'), '/in', root.find('ResourceMap').get('name'), '/o'])
    result_dump = build / 'result.xml'
    run([str(args.makepri), 'dump', '/if', str(output / 'resources.pri'), '/of', str(result_dump), '/dt', 'detailed', '/o'])
    after = candidates(ET.parse(result_dump).getroot())
    if set(before) != set(after) or any(not old <= after[key] for key, old in before.items()):
        raise RuntimeError('Rebuilt PRI lost or changed an original resource candidate')
    count = sum(len(values - before[key]) for key, values in after.items())
    if count != len(additions):
        raise RuntimeError('Unexpected PRI candidate additions')
    (output / 'AppxManifest.xml').write_bytes(manifest_bytes(source / 'AppxManifest.xml', app == 'Microsoft.XboxApp'))
    if args.registered_manifest:
        (output / 'registered-manifest.xml').write_bytes(manifest_bytes(args.registered_manifest, app == 'Microsoft.XboxApp'))
    result = {'package': args.package_name, 'added_candidates': count, 'original_resource_keys': len(before),
              'original_candidates_and_embedded_data_retained': True, 'badges_untouched': True,
              'added_png_paths': additions, 'phone_written': False}
    (output / 'verification.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(f'Prepared {count} new scale candidates; preserved {len(before)} original resource keys. No phone writes.')


if __name__ == '__main__':
    main()
