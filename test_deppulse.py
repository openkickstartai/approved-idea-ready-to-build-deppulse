"""Tests for DepPulse core library."""
import unittest
import datetime
from unittest.mock import patch
import deppulse


def _make_pypi(name, days_ago, num_releases, meta=True):
    """Helper to build a fake PyPI response dict."""
    upload = (datetime.datetime.utcnow() - datetime.timedelta(days=days_ago)).isoformat()
    return {
        "info": {"name": name, "version": "1.0",
                 "home_page": "https://example.com" if meta else "",
                 "license": "MIT" if meta else "",
                 "summary": "A package" if meta else "",
                 "project_url": ""},
        "releases": {f"{i}.0": [{"upload_time": upload}] for i in range(num_releases)},
    }


class TestParseRequirements(unittest.TestCase):
    def test_basic_parsing(self):
        text = "requests==2.31.0\nflask>=2.0\nnumpy"
        self.assertEqual(deppulse.parse_requirements(text), ["requests", "flask", "numpy"])

    def test_comments_and_blanks(self):
        text = "# comment\nrequests\n\n  # another comment\nflask"
        self.assertEqual(deppulse.parse_requirements(text), ["requests", "flask"])

    def test_empty_input(self):
        self.assertEqual(deppulse.parse_requirements(""), [])
        self.assertEqual(deppulse.parse_requirements("# only comments\n"), [])

    def test_flags_ignored(self):
        text = "--index-url https://pypi.org\nrequests"
        self.assertEqual(deppulse.parse_requirements(text), ["requests"])


class TestComputeHealth(unittest.TestCase):
    def test_error_returns_critical(self):
        data = {"error": "HTTP 404", "info": {"name": "nonexistent"}}
        result = deppulse.compute_health(data)
        self.assertEqual(result["score"], 0)
        self.assertEqual(result["alert"], "CRITICAL")

    def test_healthy_package_scores_high(self):
        data = _make_pypi("fresh-pkg", days_ago=10, num_releases=25)
        result = deppulse.compute_health(data)
        self.assertEqual(result["alert"], "OK")
        self.assertEqual(result["score"], 100)

    def test_stale_package_scores_low(self):
        data = _make_pypi("stale-pkg", days_ago=800, num_releases=1, meta=False)
        result = deppulse.compute_health(data)
        self.assertEqual(result["alert"], "CRITICAL")
        self.assertLess(result["score"], 20)

    def test_warning_range(self):
        data = _make_pypi("aging-pkg", days_ago=500, num_releases=3)
        result = deppulse.compute_health(data)
        self.assertEqual(result["alert"], "WARNING")


class TestScanDependencies(unittest.TestCase):
    @patch("deppulse.fetch_package_info")
    def test_scan_returns_reports(self, mock_fetch):
        mock_fetch.return_value = _make_pypi("mockpkg", days_ago=5, num_releases=15)
        results = deppulse.scan_dependencies(["mockpkg", "mockpkg"])
        self.assertEqual(len(results), 2)
        self.assertTrue(all(r["alert"] == "OK" for r in results))


if __name__ == "__main__":
    unittest.main()
