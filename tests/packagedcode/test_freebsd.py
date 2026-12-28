#
# Copyright (c) nexB Inc. and others. All rights reserved.
# ScanCode is a trademark of nexB Inc.
# SPDX-License-Identifier: Apache-2.0
# See http://www.apache.org/licenses/LICENSE-2.0 for the license text.
# See https://github.com/nexB/scancode-toolkit for support or download.
# See https://aboutcode.org for more information about nexB OSS projects.
#

import os.path
import saneyaml

from packagedcode import freebsd
from packages_test_utils import PackageTester
from scancode_config import REGEN_TEST_FIXTURES


class TestFreeBSD(PackageTester):
    test_data_dir = os.path.join(os.path.dirname(__file__), 'data')

    def test_is_manifest_compact_manifest(self):
        test_file = self.get_test_loc('freebsd/multi_license/+COMPACT_MANIFEST')
        assert freebsd.CompactManifestHandler.is_datafile(test_file)

    def test_parse_with_multi_licenses(self):
        test_file = self.get_test_loc('freebsd/multi_license/+COMPACT_MANIFEST')
        expected_loc = self.get_test_loc('freebsd/multi_license/+COMPACT_MANIFEST.expected')
        package = freebsd.CompactManifestHandler.parse(test_file)
        self.check_packages_data(package, expected_loc, regen=REGEN_TEST_FIXTURES)

    def test_parse_with_dual_licenses2(self):
        test_file = self.get_test_loc('freebsd/dual_license2/+COMPACT_MANIFEST')
        expected_loc = self.get_test_loc('freebsd/dual_license2/+COMPACT_MANIFEST.expected')
        package = freebsd.CompactManifestHandler.parse(test_file)
        self.check_packages_data(package, expected_loc, regen=REGEN_TEST_FIXTURES)

    def test_parse_with_dual_licenses(self):
        test_file = self.get_test_loc('freebsd/dual_license/+COMPACT_MANIFEST')
        expected_loc = self.get_test_loc('freebsd/dual_license/+COMPACT_MANIFEST.expected')
        package = freebsd.CompactManifestHandler.parse(test_file)
        self.check_packages_data(package, expected_loc, regen=REGEN_TEST_FIXTURES)

    def test_parse_without_licenses(self):
        test_file = self.get_test_loc('freebsd/no_licenses/+COMPACT_MANIFEST')
        expected_loc = self.get_test_loc('freebsd/no_licenses/+COMPACT_MANIFEST.expected')
        package = freebsd.CompactManifestHandler.parse(test_file)
        self.check_packages_data(package, expected_loc, regen=REGEN_TEST_FIXTURES)

    def test_parse_basic2(self):
        test_file = self.get_test_loc('freebsd/basic2/+COMPACT_MANIFEST')
        expected_loc = self.get_test_loc('freebsd/basic2/+COMPACT_MANIFEST.expected')
        package = freebsd.CompactManifestHandler.parse(test_file)
        self.check_packages_data(package, expected_loc, regen=REGEN_TEST_FIXTURES)

    def test_parse_basic(self):
        test_file = self.get_test_loc('freebsd/basic/+COMPACT_MANIFEST')
        expected_loc = self.get_test_loc('freebsd/basic/+COMPACT_MANIFEST.expected')
        package = freebsd.CompactManifestHandler.parse(test_file)
        self.check_packages_data(package, expected_loc, regen=REGEN_TEST_FIXTURES)

    def test_parse_basic_package_only(self):
        test_file = self.get_test_loc('freebsd/basic/+COMPACT_MANIFEST')
        expected_loc = self.get_test_loc('freebsd/basic/+COMPACT_MANIFEST-package-only.expected')
        package = freebsd.CompactManifestHandler.parse(location=test_file, package_only=True)
        self.check_packages_data(package, expected_loc, regen=REGEN_TEST_FIXTURES, package_only=True)

    def test_parse_not_yaml(self):
        test_file = self.get_test_loc('freebsd/not_yaml/+COMPACT_MANIFEST')
        try:
            freebsd.CompactManifestHandler.parse(test_file)
        except saneyaml.YAMLError as e:
            assert 'while parsing a block node' in str(e)


def parse_compact_manifest(content):
    import tempfile
    with tempfile.TemporaryDirectory() as test_dir:
        location = os.path.join(test_dir, '+COMPACT_MANIFEST')
        with open(location, 'w', encoding='utf-8') as test_file:
            test_file.write(content)
        return list(freebsd.CompactManifestHandler.parse(
            location, package_only=True))


class TestCompactManifestTypeVariations:
    def test_scalar_licenses_is_a_single_license(self):
        packages = parse_compact_manifest(
            '{"name": "x", "version": "1.0", "licenselogic": "single",'
            ' "licenses": "BSD2CLAUSE", "categories": ["devel"]}'
        )
        assert packages[0].extracted_license_statement == {
            'licenses': ['BSD2CLAUSE'],
            'licenselogic': 'single',
        }

    def test_scalar_categories_is_a_single_keyword(self):
        packages = parse_compact_manifest(
            '{"name": "x", "version": "1.0", "categories": "devel"}'
        )
        assert packages[0].keywords == ['devel']

    def test_non_mapping_manifest_yields_no_package(self):
        assert parse_compact_manifest('') == []
        assert parse_compact_manifest('just a string') == []
        assert parse_compact_manifest('- a\n- b\n') == []

    def test_non_list_licenses_and_category_entries_are_ignored(self):
        packages = parse_compact_manifest(
            '{"name": "x", "licenses": {"BSD2CLAUSE": true},'
            ' "categories": [{"name": "devel"}, "sysutils"]}'
        )
        assert packages[0].extracted_license_statement is None
        assert packages[0].keywords == ['sysutils']

    def test_non_string_fields_are_ignored(self):
        packages = parse_compact_manifest(
            '{"name": ["x"], "version": "1.0",'
            ' "maintainer": ["a@example.com"], "origin": ["devel/x"]}'
        )
        assert packages[0].name is None
        assert packages[0].parties == []
        assert packages[0].code_view_url is None
