#!/usr/bin/env python3
"""Build deterministic, self-contained CueClerk ZIPs using the standard library."""

import hashlib
import json
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def collect(directory, prefix):
    result = {}
    for path in sorted(directory.rglob('*')):
        relative = path.relative_to(directory)
        if any(part.startswith('.') and part not in {'.agents', '.codex-plugin', '.claude-plugin'}
               or part in {'__pycache__', 'tests'} for part in relative.parts):
            continue
        if path.is_symlink():
            raise ValueError(f'Symlink is not allowed in a release: {path}')
        if path.is_file() and path.suffix in {'.md', '.json', '.yaml', '.py'}:
            result[f'{prefix}/{relative.as_posix()}'] = path.read_bytes()
    return result


def build(root=ROOT):
    version = (root / 'VERSION').read_text().strip()
    if not re.fullmatch(r'\d+\.\d+\.\d+', version):
        raise ValueError('VERSION must contain a stable semantic version')
    license_bytes = (root / 'LICENSE').read_bytes()
    packages = {}
    for platform, manifest_dir in [('codex', '.codex-plugin'), ('claude-code', '.claude-plugin')]:
        source = root / 'harnesses' / platform
        manifest = json.loads((source / 'plugin' / manifest_dir / 'plugin.json').read_text())
        if manifest['version'] != version:
            raise ValueError(f'{platform} manifest does not match VERSION')
        name = f'cueclerk-{platform}'
        files = collect(source, name)
        files[f'{name}/plugin/LICENSE'] = license_bytes
        files[f'{name}/LICENSE'] = license_bytes
        packages[name] = files
    for name, source in [
        ('cueclerk', root / 'skills/cueclerk'),
        ('cueclerk-deepseek-harness', root / 'harnesses/deepseek-harness/cueclerk'),
        ('cueclerk-workbuddy', root / 'harnesses/workbuddy/cueclerk'),
    ]:
        files = collect(source, 'cueclerk')
        files['cueclerk/LICENSE'] = license_bytes
        packages[name] = files

    dist = root / 'dist'
    dist.mkdir(exist_ok=True)
    checksums = []
    for name, files in sorted(packages.items()):
        output = dist / f'{name}-{version}.zip'
        with zipfile.ZipFile(output, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for path, data in sorted(files.items()):
                entry = zipfile.ZipInfo(path, date_time=(2020, 1, 1, 0, 0, 0))
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        checksums.append(f'{hashlib.sha256(output.read_bytes()).hexdigest()}  {output.name}\n')
        print(output.name)
    (dist / 'SHA256SUMS').write_text(''.join(checksums))
    return dist


if __name__ == '__main__':
    build()
