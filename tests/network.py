"""Helpers for tests that fetch live upstream data."""

import unittest
import urllib.error
from contextlib import contextmanager
from typing import Callable, Optional

import requests

#: Transient errors while fetching, as opposed to bugs in our code or in parsing.
#: ``requests.JSONDecodeError`` means the server answered with something other
#: than JSON (e.g. an HTML error page). URL typos (``InvalidURL``, ``MissingSchema``
#: etc.) are deliberately not included, so they still fail.
FETCH_ERRORS = (
    requests.ConnectionError,
    requests.Timeout,
    requests.HTTPError,
    requests.JSONDecodeError,
    urllib.error.URLError,
)


@contextmanager
def skip_on_fetch_failure(is_fetch_failure: Optional[Callable[[Exception], bool]] = None):
    """
    Skip the current test if fetching live data fails transiently, rather than failing it.

    Use together with ``@pytest.mark.network``. Raises :class:`unittest.SkipTest`,
    so it works under both pytest and unittest. Any other exception, including
    parsing errors and assertion failures, still propagates.

    :param is_fetch_failure: optional predicate for ingest-specific errors that
        signal a transient fetch failure (e.g. a rate-limit status wrapped in a ValueError)
    """
    try:
        yield
    except Exception as e:
        if isinstance(e, FETCH_ERRORS) or (is_fetch_failure is not None and is_fetch_failure(e)):
            raise unittest.SkipTest(f"live fetch failed: {type(e).__name__}: {str(e)[:200]}") from e
        raise
