import json
import unittest

import requests

from tests.network import skip_on_fetch_failure


class TestSkipOnFetchFailure(unittest.TestCase):
    def test_fetch_errors_skip(self):
        for error in [
            requests.ConnectionError("down"),
            requests.Timeout("slow"),
            requests.JSONDecodeError("Expecting value", "<html>", 0),
        ]:
            with self.subTest(error=type(error).__name__):
                with self.assertRaises(unittest.SkipTest):
                    with skip_on_fetch_failure():
                        raise error

    def test_predicate_skips_matching_errors_only(self):
        with self.assertRaises(unittest.SkipTest):
            with skip_on_fetch_failure(lambda e: "returned 403" in str(e)):
                raise ValueError("https://example.org returned 403: rate limit")
        with self.assertRaises(ValueError):
            with skip_on_fetch_failure(lambda e: "returned 403" in str(e)):
                raise ValueError("truncated results")

    def test_other_errors_propagate(self):
        for error in [
            json.JSONDecodeError("bad", "x", 0),
            requests.exceptions.MissingSchema("typo in URL"),
            KeyError("tree"),
            AssertionError(),
        ]:
            with self.subTest(error=type(error).__name__):
                with self.assertRaises(type(error)):
                    with skip_on_fetch_failure():
                        raise error
