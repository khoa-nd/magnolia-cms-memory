from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class ArtifactCoordinate:
    group_id: str
    artifact_id: str
    version: str

    @property
    def group_path(self) -> str:
        return self.group_id.replace(".", "/")

    @property
    def gav(self) -> str:
        return f"{self.group_id}:{self.artifact_id}:{self.version}"

    @property
    def module_key(self) -> str:
        return f"{self.group_id}/{self.artifact_id}/{self.version}"

    @property
    def file_stem(self) -> str:
        return f"{self.artifact_id}-{self.version}"

    def jar_filename(self) -> str:
        return f"{self.file_stem}.jar"

    def markdown_filename(self) -> str:
        safe_group = self.group_id.replace(".", "_")
        return f"{safe_group}__{self.artifact_id}__{self.version}.md"


@dataclass
class ProjectPaths:
    root: Path
    docs_output_dir: Path
    raw_html_dir: Path
    jars_dir: Path
    unpack_dir: Path
    decompile_dir: Path
    modules_knowledge_dir: Path
    manifest_dir: Path
