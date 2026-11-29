"""Check installable layouts, version consistency, and reproducible archives."""

import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('package_release', ROOT / 'scripts/package_release.py')
package_release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(package_release)


class PackageTests(unittest.TestCase):
    def test_packages_are_complete_and_reproducible(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ['harnesses', 'skills']:
                shutil.copytree(ROOT / name, root / name)
            for name in ['LICENSE', 'VERSION']:
                shutil.copy2(ROOT / name, root / name)
            dist = package_release.build(root)
            version = (root / 'VERSION').read_text().strip()
            first = {p.name: p.read_bytes() for p in dist.iterdir()}
            self.assertEqual(len(first), 6)
            with zipfile.ZipFile(dist / f'cueclerk-codex-{version}.zip') as archive:
                names = archive.namelist()
                for relative in ['SKILL.md', 'agents/openai.yaml', 'scripts/compact.py',
                                 'scripts/codex_rpc.py', 'references/compaction.md']:
                    self.assertIn(f'cueclerk-codex/plugin/skills/cueclerk/{relative}', names)
                self.assertIn('cueclerk-codex/plugin/LICENSE', names)
                self.assertIn('cueclerk-codex/.agents/plugins/marketplace.json', names)
                manifest = json.loads(archive.read('cueclerk-codex/plugin/.codex-plugin/plugin.json'))
                self.assertEqual(manifest['version'], version)
            for path in dist.glob('*.zip'):
                with zipfile.ZipFile(path) as archive:
                    self.assertIsNone(archive.testzip())
                    for name in archive.namelist():
                        self.assertNotIn('__pycache__', name)
                        self.assertNotIn('/tests/', name)
                    if 'deepseek' in path.name or 'workbuddy' in path.name:
                        self.assertIn('cueclerk/SKILL.md', archive.namelist())
                        self.assertIn('cueclerk/LICENSE', archive.namelist())
                        self.assertFalse(any('/scripts/' in n or '/agents/' in n for n in archive.namelist()))
            package_release.build(root)
            self.assertEqual(first, {p.name: p.read_bytes() for p in dist.iterdir()})


if __name__ == '__main__':
    unittest.main()
