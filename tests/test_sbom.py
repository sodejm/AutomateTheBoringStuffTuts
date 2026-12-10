import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('sbom', Path(__file__).resolve().parents[1] / 'scripts' / 'sbom.py')
sbom = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sbom)


class ImportInventoryTests(unittest.TestCase):
    def test_known_standard_and_local_imports(self):
        self.assertEqual(sbom.classify('import sys\nfrom random import choice\nimport localtool', {'localtool'}), {'sys', 'random'})

    def test_third_party_import_must_be_inventoried(self):
        with self.assertRaisesRegex(ValueError, 'Uninventoried imports: hypothetical_package'):
            sbom.classify('import hypothetical_package', set())

    def test_bom_output_is_deterministic(self):
        self.assertEqual(sbom.render(), sbom.render())


if __name__ == '__main__':
    unittest.main()
