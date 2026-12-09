#!/usr/bin/env python3
"""Delete stored Actions artifacts from the Christmas Collection repository."""

from concurrent.futures import ThreadPoolExecutor
from json import loads
from os import environ
from time import sleep
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

REPOSITORY = "skirkzhdimenya-source/minecraft"
API = "https://api.github.com"
PAGE_SIZE = 100
DELETE_WORKERS = 8


def headers(token):
    return {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def list_artifacts(token):
    artifacts = []
    page = 1
    expected_count = None

    while True:
        url = (
            f"{API}/repos/{REPOSITORY}/actions/artifacts"
            f"?per_page={PAGE_SIZE}&page={page}"
        )
        request = Request(url, headers=headers(token))
        try:
            with urlopen(request, timeout=30) as response:
                payload = loads(response.read().decode("utf-8"))
        except (HTTPError, URLError) as error:
            raise RuntimeError(f"Could not list Actions artifacts (page {page}): {error}") from error

        if expected_count is None:
            expected_count = payload.get("total_count")

        page_items = payload.get("artifacts", [])
        artifacts.extend(page_items)
        if len(page_items) < PAGE_SIZE:
            break
        page += 1

    artifact_ids = [artifact["id"] for artifact in artifacts]
    if len(artifact_ids) != len(set(artifact_ids)):
        raise RuntimeError("GitHub returned duplicate artifact IDs")
    if expected_count is not None and len(artifacts) < expected_count:
        raise RuntimeError(
            f"Artifact listing was incomplete: received {len(artifacts)} of {expected_count}"
        )
    return artifacts


def delete_artifact(artifact, token):
    artifact_id = artifact["id"]
    url = f"{API}/repos/{REPOSITORY}/actions/artifacts/{artifact_id}"

    for attempt in range(6):
        request = Request(url, headers=headers(token), method="DELETE")
        try:
            with urlopen(request, timeout=30) as response:
                return response.status == 204
        except HTTPError as error:
            if error.code == 404:
                return False
            rate_limited = (
                error.code == 403
                and error.headers.get("X-RateLimit-Remaining") == "0"
            )
            retryable = error.code in (429, 500, 502, 503, 504) or rate_limited
            if not retryable or attempt == 5:
                detail = error.read().decode("utf-8", errors="replace")
                raise RuntimeError(
                    f"Could not delete Actions artifact {artifact_id}: "
                    f"HTTP {error.code} {detail}"
                ) from error

            retry_after = error.headers.get("Retry-After")
            delay = int(retry_after) if retry_after and retry_after.isdigit() else 2 ** attempt
            sleep(min(max(delay, 1), 120))
        except URLError as error:
            if attempt == 5:
                raise RuntimeError(
                    f"Network error deleting Actions artifact {artifact_id}: {error}"
                ) from error
            sleep(2 ** attempt)

    raise RuntimeError(f"Could not delete Actions artifact {artifact_id} after retries")


def main():
    repository = environ.get("GITHUB_REPOSITORY", "")
    token = environ.get("GITHUB_TOKEN", "")
    if repository.lower() != REPOSITORY.lower():
        raise SystemExit(
            f"Refusing to delete artifacts outside {REPOSITORY}; got {repository or '<unset>'}"
        )
    if not token:
        raise SystemExit("GITHUB_TOKEN is required to delete Actions artifacts")

    artifacts = list_artifacts(token)
    total_bytes = sum(artifact.get("size_in_bytes", 0) for artifact in artifacts)
    print(
        f"Found {len(artifacts)} stored Actions artifacts "
        f"({total_bytes / 1048576:.2f} MiB reported by GitHub)."
    )
    if not artifacts:
        print("No Actions artifacts need removal.")
        return

    with ThreadPoolExecutor(max_workers=DELETE_WORKERS) as executor:
        results = list(executor.map(
            lambda artifact: delete_artifact(artifact, token), artifacts
        ))

    deleted = sum(results)
    print(
        f"Removed {deleted} of {len(artifacts)} Actions artifacts "
        f"({total_bytes / 1048576:.2f} MiB requested for deletion)."
    )


if __name__ == "__main__":
    main()
