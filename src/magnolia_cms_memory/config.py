from __future__ import annotations

from pathlib import Path

import yaml

from magnolia_cms_memory.models import ArtifactCoordinate, ProjectPaths


def project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def load_yaml(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def load_settings() -> dict:
    return load_yaml(project_root() / "config" / "settings.yaml")


def load_artifact_coordinates() -> list[ArtifactCoordinate]:
    data = load_yaml(project_root() / "config" / "artifacts.yaml")
    items = data.get("artifacts", [])
    return [
        ArtifactCoordinate(
            group_id=item["group_id"],
            artifact_id=item["artifact_id"],
            version=item["version"],
        )
        for item in items
    ]


def build_paths() -> ProjectPaths:
    root = project_root()
    settings = load_settings()
    docs = settings["docs"]
    artifacts = settings["artifacts"]
    return ProjectPaths(
        root=root,
        docs_output_dir=root / docs["output_dir"],
        raw_html_dir=root / docs["raw_html_dir"],
        jars_dir=root / artifacts["output_dir"],
        unpack_dir=root / artifacts["unpack_dir"],
        decompile_dir=root / artifacts["decompile_dir"],
        modules_knowledge_dir=root / artifacts["knowledge_dir"],
        manifest_dir=root / artifacts["manifest_dir"],
    )
