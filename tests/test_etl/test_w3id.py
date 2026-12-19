import os
import re
import unittest
from unittest import mock

import pytest

from prefixmaps.ingest.ingest_w3id import API_LIST_CALL, from_w3id
from tests.network import skip_on_fetch_failure

# use test cases that are likely to be stable
EXPECTED = [
    ("kgcl", "https://w3id.org/kgcl/"),
    ("linkml", "https://w3id.org/linkml/"),
    ("biolink", "https://w3id.org/biolink/"),
    ("chemrof", "https://w3id.org/chemrof/"),
    ("nfdi4cat", "https://w3id.org/nfdi4cat/"),
    ("yago", "https://w3id.org/yago/"),
]


def _is_transient_w3id_error(e: Exception) -> bool:
    """from_w3id wraps non-200 responses in a ValueError; only rate limits and 5xx are transient.

    Other statuses (e.g. 404 if the upstream path changes, 401 for a bad token) still fail.
    """
    m = re.match(rf"{re.escape(API_LIST_CALL)} returned (\d+):", str(e))
    if not isinstance(e, ValueError) or m is None:
        return False
    status = int(m.group(1))
    return status in (403, 429) or 500 <= status < 600


class TestW3id(unittest.TestCase):
    @pytest.mark.network
    def test_w3id(self):
        with skip_on_fetch_failure(_is_transient_w3id_error):
            ctxt = from_w3id()
        pm = ctxt.as_dict()
        pmi = ctxt.as_inverted_dict()
        for pfx, ns in EXPECTED:
            self.assertEqual(pm[pfx], ns)
            self.assertEqual(pmi[ns], pfx)

    def test_w3id_github_token(self):
        """GITHUB_TOKEN, when set, is sent as a bearer token; otherwise no auth header."""
        response = mock.Mock(status_code=200)
        response.json.return_value = {"truncated": False, "tree": []}
        token = "dummy-value"  # noqa: S105
        cases = [({"GITHUB_TOKEN": token}, {"Authorization": f"Bearer {token}"}), ({}, {})]
        for env, expected in cases:
            with self.subTest(env=env):
                with mock.patch.dict(os.environ, env, clear=True):
                    with mock.patch("requests.get", return_value=response) as get:
                        from_w3id()
                get.assert_called_once_with(API_LIST_CALL, headers=expected)
