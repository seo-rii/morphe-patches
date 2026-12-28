# SPDX-License-Identifier: GPL-3.0-only
"""Check the locale verifier with synthetic archives and aapt2 output."""
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

path = Path(__file__).resolve().parents[1] / 'verify-wireguard-locales.py'
spec = importlib.util.spec_from_file_location('wireguard_locales', path)
CHECK = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CHECK)


class WireGuardLocalesTest(unittest.TestCase):
    def test_locale_configs_and_android_apostrophes(self):
        text = '''    resource 0x7f140001 string/morphe_wireguard_error_invalid_peer
      () "Only one peer."
      (ko) "피어는 하나여야 합니다."
      (fr) "L'application exige un seul pair."
    resource 0x7f140002 string/unrelated
      (ko) "Unrelated"
'''
        expected = {'': {'morphe_wireguard_error_invalid_peer': 'Only one peer.'},
                    'ko': {'morphe_wireguard_error_invalid_peer': '피어는 하나여야 합니다.'},
                    'fr': {'morphe_wireguard_error_invalid_peer': "L\\'application exige un seul pair."}}
        self.assertEqual(CHECK.verify_tables(CHECK.parsed_resources(text), expected),
                         {'default': 1, 'ko': 1, 'fr': 1})

    def test_english_only_cannot_pass_as_localized(self):
        tables = {'morphe_wireguard_settings_title': {'': 'WireGuard proxy'}}
        with self.assertRaisesRegex(ValueError, 'Missing or changed'):
            CHECK.verify_tables(tables, {'ko': {'morphe_wireguard_settings_title': 'WireGuard 프록시'}})

    def test_wrong_locale_value_is_rejected(self):
        tables = {'morphe_wireguard_settings_title': {'ko': 'Wrong'}}
        with self.assertRaisesRegex(ValueError, 'Missing or changed'):
            CHECK.verify_tables(tables, {'ko': {'morphe_wireguard_settings_title': 'WireGuard 프록시'}})

    def test_duplicate_compiled_locale_is_rejected(self):
        text = '''resource 0x7f140001 string/morphe_wireguard_settings_title
 () "First"
 () "Second"
'''
        with self.assertRaisesRegex(ValueError, 'Duplicate compiled locale'):
            CHECK.parsed_resources(text)

    def test_bundle_catalogues_follow_default_string_order(self):
        defaults = {'unrelated_leading_key': 'Other text'}
        defaults.update({f'morphe_wireguard_value_{index}': 'Default' for index in range(60)})
        defaults['unrelated_trailing_key'] = 'Other text'
        xml = '<resources>' + ''.join(
            f'<string name="{key}">{value}</string>' for key, value in defaults.items()) + '</resources>'
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'bundle.mpp'
            with ZipFile(path, 'w') as archive:
                archive.writestr(f'addresources/values/{CHECK.GROUP}', xml)
                for locale in CHECK.LOCALES:
                    entries = [None] + [f'{locale} {index}' for index in range(60)]
                    archive.writestr(f'addresources-json/values-{locale}/shared-youtube.json', json.dumps(entries))
            with ZipFile(path) as archive:
                expected, uses_assets = CHECK.bundle_translations(archive)
        self.assertTrue(uses_assets)
        self.assertEqual(len(expected['']), 60)
        self.assertEqual(expected['ko']['morphe_wireguard_value_59'], 'ko-rKR 59')

    def test_legacy_bundle_reads_translated_xml(self):
        def strings_xml(locale):
            strings = ''.join(f'<string name="morphe_wireguard_value_{index}">{locale} {index}</string>'
                              for index in range(60))
            return f'<resources>{strings}</resources>'

        with TemporaryDirectory() as directory:
            path = Path(directory) / 'legacy.mpp'
            with ZipFile(path, 'w') as archive:
                archive.writestr(f'addresources/values/{CHECK.GROUP}', strings_xml('default'))
                for locale in CHECK.LOCALES:
                    archive.writestr(f'addresources/values-{locale}/{CHECK.GROUP}', strings_xml(locale))
            with ZipFile(path) as archive:
                expected, uses_assets = CHECK.bundle_translations(archive)
        self.assertFalse(uses_assets)
        self.assertEqual(expected['']['morphe_wireguard_value_0'], 'default 0')
        self.assertEqual(expected['zh-rTW']['morphe_wireguard_value_59'], 'zh-rTW 59')

    def test_apk_assets_require_locale_selector_and_exact_value(self):
        key = 'morphe_wireguard_settings_title'
        expected = {locale: {key: f'{locale} localized'} for locale in CHECK.LOCALES.values()}
        expected[''] = {key: 'WireGuard proxy'}
        tables = {
            key: {'': 'WireGuard proxy'},
            CHECK.TRANSLATIONS_FILE: {'': '', **{locale: locale for locale in CHECK.LOCALES.values()}},
        }
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'patched.apk'
            with ZipFile(path, 'w') as archive:
                for locale in CHECK.LOCALES.values():
                    archive.writestr(f'assets/morphe/strings/{locale}.json', json.dumps(expected[locale]))
            counts = CHECK.verify_apk_assets(path, tables, expected)
            self.assertEqual(counts, {'default': 1, **{locale: 1 for locale in CHECK.LOCALES.values()}})
            expected['ko'][key] = 'Wrong value'
            with self.assertRaisesRegex(ValueError, 'Missing or changed localized asset string'):
                CHECK.verify_apk_assets(path, tables, expected)
            tables[CHECK.TRANSLATIONS_FILE]['ko'] = 'ja'
            with self.assertRaisesRegex(ValueError, 'incorrect translation file selector'):
                CHECK.verify_apk_assets(path, tables, expected)


if __name__ == '__main__':
    unittest.main()
