import contextlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('inspector', Path(__file__).resolve().parents[1] / 'scripts' / 'inspect_ravenfield.py')
inspector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inspector)


class InspectorTest(unittest.TestCase):
    def test_nested_mono_and_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / 'nested' / 'ravenfield_Data'
            (data / 'Managed').mkdir(parents=True)
            (data / 'globalgamemanagers').write_bytes(b'\x00Unity\x002020.3.49f1\x00')
            (data / 'Managed' / 'Assembly-CSharp.dll').touch()
            self.assertEqual(inspector.find_data(root), [data])
            self.assertEqual(inspector.scan_version(data / 'globalgamemanagers'), ['2020.3.49f1'])
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                inspector.inspect(data)
            self.assertIn('Mono likely', output.getvalue())

    def test_il2cpp_precedes_managed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / 'ravenfield_Data'
            (data / 'Managed').mkdir(parents=True)
            (data / 'Managed' / 'Assembly-CSharp.dll').touch()
            metadata = data / 'il2cpp_data' / 'Metadata'
            metadata.mkdir(parents=True)
            (metadata / 'global-metadata.dat').touch()
            (root / 'GameAssembly.dll').touch()
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                inspector.inspect(data)
            self.assertIn('IL2CPP likely', output.getvalue())

    def test_missing_backend_is_inconclusive(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / 'game_Data'
            data.mkdir()
            (data / 'globalgamemanagers').touch()
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                inspector.inspect(data)
            self.assertIn('inconclusive', output.getvalue())


if __name__ == '__main__':
    unittest.main()
