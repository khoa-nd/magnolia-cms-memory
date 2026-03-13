from __future__ import annotations

from pathlib import Path

import requests

from magnolia_cms_memory.config import build_paths, load_artifact_coordinates, load_settings
from magnolia_cms_memory.models import ArtifactCoordinate
from magnolia_cms_memory.utils.fs import ensure_dir, write_json


def build_artifact_url(repository_url: str, coordinate: ArtifactCoordinate) -> str:
    base = repository_url.rstrip("/")
    return (
        f"{base}/{coordinate.group_path}/{coordinate.artifact_id}/"
        f"{coordinate.version}/{coordinate.jar_filename()}"
    )


def fetch_artifacts() -> dict:
    settings = load_settings()
    paths = build_paths()
    repository_url = settings["artifacts"]["repository_url"]
    timeout = settings["artifacts"]["request_timeout_seconds"]

    ensure_dir(paths.jars_dir)
    results: list[dict] = []
    session = requests.Session()

    for coordinate in load_artifact_coordinates():
        url = build_artifact_url(repository_url, coordinate)
        target = paths.jars_dir / coordinate.group_id / coordinate.artifact_id / coordinate.version / coordinate.jar_filename()
        ensure_dir(target.parent)

        status = "downloaded"
        error = None
        try:
            if not target.exists():
                response = session.get(url, timeout=timeout)
                response.raise_for_status()
                target.write_bytes(response.content)
            else:
                status = "cached"
        except requests.RequestException as exc:
            status = "failed"
            error = str(exc)

        results.append(
            {
                "gav": coordinate.gav,
                "module_key": coordinate.module_key,
                "url": url,
                "jar_path": str(target.relative_to(paths.root)),
                "status": status,
                "error": error,
            }
        )

    manifest = {
        "count": len(results),
        "downloaded_or_cached": sum(1 for item in results if item["status"] in {"downloaded", "cached"}),
        "failed": sum(1 for item in results if item["status"] == "failed"),
        "artifacts": results,
    }
    write_json(paths.manifest_dir / "artifacts_manifest.json", manifest)
    return manifest
