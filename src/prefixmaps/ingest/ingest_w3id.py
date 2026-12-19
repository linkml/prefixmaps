"""ETL from w3id to prefixmaps."""

import os

from prefixmaps.datamodel.context import Context

API_LIST_CALL = "https://api.github.com/repos/perma-id/w3id.org/git/trees/master:ids"


def from_w3id() -> Context:
    """
    Creates a Context from the https://github.com/perma-id/w3id.org/.

    Each directory under ``ids/`` in that repository is served as ``https://w3id.org/<name>/``.

    If ``GITHUB_TOKEN`` is set, it is sent with the GitHub API request to avoid the low
    anonymous rate limit (e.g. on shared CI runners). Note that GitHub rejects an invalid or
    expired token with a 401, even though the anonymous request would succeed.

    :return:
    """
    import requests

    token = os.environ.get("GITHUB_TOKEN")
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    r = requests.get(API_LIST_CALL, headers=headers)
    if r.status_code != 200:
        raise ValueError(f"{API_LIST_CALL} returned {r.status_code}: {r.text}")
    results = r.json()
    if results["truncated"]:
        raise ValueError("truncated results")
    ctxt = Context("w3id")
    for entry in r.json()["tree"]:
        if entry["type"] != "tree":
            continue
        path = entry["path"]
        if "." in path:
            # skip hidden files like .htaccess
            continue
        ctxt.add_prefix(path, f"https://w3id.org/{path}/")
    return ctxt
