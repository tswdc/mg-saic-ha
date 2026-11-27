"""Helpers for checking the SAIC client installed from the manifest."""

import json
from importlib.metadata import PackageNotFoundError, distribution
from pathlib import Path

CLIENT_NAME = "saic-ismart-client-ng"
REPOSITORY_URL = "https://github.com/tswdc/saic-python-client-ng.git"
REPO_ROOT = Path(__file__).resolve().parent.parent
CLIENT_REQUIREMENT = next(
    requirement
    for requirement in json.loads(
        (REPO_ROOT / "custom_components/mg_saic/manifest.json").read_text()
    )["requirements"]
    if requirement.startswith(f"{CLIENT_NAME} @ git+")
)


def installed_client_matches_manifest():
    try:
        client = distribution(CLIENT_NAME)
    except PackageNotFoundError:
        return False

    direct_url = client.read_text("direct_url.json")
    if direct_url is None:
        return False
    installed = json.loads(direct_url)
    vcs_info = installed.get("vcs_info", {})
    requirement_url, _, required_revision = CLIENT_REQUIREMENT.partition(" @ git+")
    repository, _, required_revision = required_revision.rpartition("@")
    return (
        requirement_url == CLIENT_NAME
        and repository == REPOSITORY_URL
        and vcs_info.get("vcs") == "git"
        and vcs_info.get("commit_id") == required_revision
    )
