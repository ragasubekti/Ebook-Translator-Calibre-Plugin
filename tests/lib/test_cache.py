import os
import tempfile
import unittest
from unittest.mock import patch

from ...lib.cache import Paragraph, default_cache_path

module_name = 'calibre_plugins.ebook_translator.lib.cache'


class TestDefaultCachePath(unittest.TestCase):
    def test_is_persistent(self):
        # Calibre uses a randomized temp directory for every launch, so the
        # default cache path must never point to the temp directory.
        with patch('%s.os.makedirs' % module_name):
            path = default_cache_path()
        self.assertFalse(path.startswith(tempfile.gettempdir() + os.sep))

    @patch('%s.os.makedirs' % module_name)
    @patch.dict('%s.os.environ' % module_name, {'XDG_CACHE_HOME': '/xdg'})
    def test_linux_with_xdg_cache_home(self, mock_makedirs):
        self.assertEqual(
            os.path.join(
                '/xdg', 'calibre-cache', 'plugins', 'ebook-translator'),
            default_cache_path())

    @patch('%s.os.makedirs' % module_name)
    @patch.dict('%s.os.environ' % module_name, {}, clear=True)
    def test_linux_without_xdg_cache_home(self, mock_makedirs):
        self.assertEqual(
            os.path.join(
                os.path.expanduser('~'), '.cache', 'calibre-cache',
                'plugins', 'ebook-translator'),
            default_cache_path())

    @patch('%s.os.makedirs' % module_name)
    @patch('%s.sys' % module_name)
    @patch.dict('%s.os.environ' % module_name, {'LOCALAPPDATA': 'local'})
    def test_windows_with_localappdata(self, mock_sys, mock_makedirs):
        mock_sys.platform = 'win32'
        self.assertEqual(
            os.path.join(
                'local', 'calibre-cache', 'plugins', 'ebook-translator'),
            default_cache_path())

    @patch('%s.os.makedirs' % module_name)
    @patch('%s.sys' % module_name)
    @patch.dict('%s.os.environ' % module_name, {}, clear=True)
    def test_windows_without_localappdata(self, mock_sys, mock_makedirs):
        mock_sys.platform = 'win32'
        self.assertEqual(
            os.path.join(
                os.path.expanduser('~'), 'AppData', 'Local', 'calibre-cache',
                'plugins', 'ebook-translator'),
            default_cache_path())

    @patch('%s.os.makedirs' % module_name)
    @patch('%s.sys' % module_name)
    def test_macos(self, mock_sys, mock_makedirs):
        mock_sys.platform = 'darwin'
        self.assertEqual(
            os.path.join(
                os.path.expanduser('~'), 'Library', 'Caches',
                'calibre-cache', 'plugins', 'ebook-translator'),
            default_cache_path())


class TestParagraph(unittest.TestCase):
    def setUp(self):
        self.paragraph = Paragraph(
            1, 'TEST', 'a\n\nb\n\nc', 'a\n\nb\n\nc\n\n',
            translation='A\n\nB\n\nC', attributes='{"class": "test"}')

    def test_created_paragraph(self):
        self.assertIsInstance(self.paragraph, Paragraph)
        self.assertFalse(self.paragraph.is_cache)
        self.assertIsNone(self.paragraph.error)
        self.assertTrue(self.paragraph.aligned)

    def test_get_attributes(self):
        self.assertEqual({'class': 'test'}, self.paragraph.get_attributes())

    def test_check_translation(self):
        self.assertTrue(self.paragraph.is_alignment('\n\n'))

        self.paragraph.original = 'a\n\nb\n\nc'
        self.paragraph.translation = 'A\n\nB\nC\n\n'
        self.assertFalse(self.paragraph.is_alignment('\n\n'))

    def test_is_alignment(self):
        # Test with empty translation.
        self.paragraph.translation = None
        self.assertTrue(self.paragraph.is_alignment('\n\n'))

        self.paragraph.translation = ''
        self.assertTrue(self.paragraph.is_alignment('\n\n'))

        self.paragraph.translation = '   '
        self.assertTrue(self.paragraph.is_alignment('\n\n'))

        self.paragraph.original = 'a\n\nb\n\nc'
        self.paragraph.translation = 'A\n\nB\n\nC'
        self.assertTrue(self.paragraph.is_alignment('\n\n'))

        # Alignment determination ignores line breaks at the start and end.
        self.paragraph.translation = '\n\nA\n\nB\n\nC\n\n'
        self.assertTrue(self.paragraph.is_alignment('\n\n'))

        self.paragraph.original = 'a\n\nb'
        self.paragraph.translation = 'A\n\nB\n\nC'
        self.assertFalse(self.paragraph.is_alignment('\n\n'))

        self.paragraph.original = 'a\n\nb\n\nc'
        self.paragraph.translation = 'A\n\nB'
        self.assertFalse(self.paragraph.is_alignment('\n\n'))

    def test_is_alignment_with_tolerance(self):
        # 10 segments in the original, 9 in the translation: the deviation
        # is exactly 10% of the original count.
        self.paragraph.original = '\n\n'.join('abcde' + str(i) for i in
                                              range(10))
        self.paragraph.translation = '\n\n'.join(
            'ABCDE' + str(i) for i in range(9))
        self.assertTrue(self.paragraph.is_alignment('\n\n', tolerance=10))

        # The deviation exceeds the tolerance.
        self.paragraph.translation = '\n\n'.join(
            'ABCDE' + str(i) for i in range(8))
        self.assertFalse(self.paragraph.is_alignment('\n\n', tolerance=10))

        # Zero tolerance keeps the strict behavior.
        self.paragraph.translation = '\n\n'.join(
            'ABCDE' + str(i) for i in range(9))
        self.assertFalse(self.paragraph.is_alignment('\n\n', tolerance=0))

        # Empty translations are always aligned regardless of tolerance.
        self.paragraph.translation = None
        self.assertTrue(self.paragraph.is_alignment('\n\n', tolerance=10))

    def test_do_alignment(self):
        # Test with empty translation
        self.paragraph.translation = None
        self.paragraph.do_aligment('\n\n')
        self.assertIsNone(self.paragraph.translation)

        self.paragraph.translation = ''
        self.paragraph.do_aligment('\n\n')
        self.assertEqual('', self.paragraph.translation)

        self.paragraph.translation = '   '
        self.paragraph.do_aligment('\n\n')
        self.assertEqual('   ', self.paragraph.translation)

        # Test with no alignment needed.
        self.paragraph.original = 'a\n\nb\n\nc'
        self.paragraph.translation = 'A\n\nB\n\nC'
        self.paragraph.do_aligment('\n')
        self.assertEqual('A\n\nB\n\nC', self.paragraph.translation)

        self.paragraph.translation = 'A\n\nB\nC'
        self.paragraph.do_aligment('\n\n')
        self.assertEqual('A\n\nB\n\nC', self.paragraph.translation)
