"""Confere preservação de dados e falhas no instalador simplificado."""
import importlib.util
import io
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('installer', ROOT / 'instalar.py')
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class InstallerTests(unittest.TestCase):
    def test_prepares_copy_without_changing_model(self):
        with tempfile.TemporaryDirectory(prefix='lattes install ') as directory:
            root = Path(directory)
            (root / 'examples').mkdir()
            model = root / 'examples/Planilha-Padrao-Zerada-Lattes.xlsx'
            shutil.copy2(ROOT / 'examples' / model.name, model)
            before = model.read_bytes()
            workbook = installer.prepare_workspace(root)
            self.assertEqual(workbook.read_bytes(), before)
            self.assertEqual(model.read_bytes(), before)
            self.assertTrue((workbook.parent / 'comprovantes').is_dir())

    def test_repeated_setup_preserves_user_workbook_and_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'Meu-Lattes/comprovantes').mkdir(parents=True)
            workbook = root / 'Meu-Lattes/Minhas-atividades.xlsx'
            evidence = root / 'Meu-Lattes/comprovantes/certificado.txt'
            workbook.write_bytes(b'atividades preenchidas pelo usuario')
            evidence.write_bytes(b'evidencia do usuario')
            self.assertEqual(installer.prepare_workspace(root), workbook)
            self.assertEqual(workbook.read_bytes(), b'atividades preenchidas pelo usuario')
            self.assertEqual(evidence.read_bytes(), b'evidencia do usuario')

    def test_incomplete_download_does_not_install_dependencies(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(installer, 'run') as run:
                with self.assertRaisesRegex(ValueError, 'ZIP completo'):
                    installer.install(Path(directory))
                run.assert_not_called()

    def test_failed_setup_returns_error_without_success_message(self):
        with patch.object(installer, 'install', side_effect=subprocess.CalledProcessError(1, 'pip')):
            with patch('sys.argv', ['instalar.py']), redirect_stdout(io.StringIO()) as output:
                with patch('sys.stderr', new_callable=io.StringIO) as errors:
                    self.assertEqual(installer.main(), 1)
                    self.assertIn('não concluída', errors.getvalue())
                self.assertNotIn('INSTALAÇÃO CONCLUÍDA', output.getvalue())


if __name__ == '__main__':
    unittest.main()
