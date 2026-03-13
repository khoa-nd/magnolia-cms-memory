from __future__ import annotations

import os
import shutil
import subprocess
import zipfile
from pathlib import Path

from magnolia_cms_memory.config import build_paths, load_artifact_coordinates
from magnolia_cms_memory.models import ArtifactCoordinate
from magnolia_cms_memory.utils.fs import ensure_dir, write_text


def _find_coordinate(module_key: str) -> ArtifactCoordinate:
    for coordinate in load_artifact_coordinates():
        if coordinate.module_key == module_key:
            return coordinate
    raise ValueError(f"Unknown module key: {module_key}")


def _jar_path(paths, coordinate: ArtifactCoordinate) -> Path:
    return paths.jars_dir / coordinate.group_id / coordinate.artifact_id / coordinate.version / coordinate.jar_filename()


def unpack_jar(jar_path: Path, target_dir: Path) -> None:
    ensure_dir(target_dir)
    with zipfile.ZipFile(jar_path, "r") as archive:
        archive.extractall(target_dir)


def decompile_jar(jar_path: Path, target_dir: Path) -> str:
    ensure_dir(target_dir)
    preferred = os.getenv("MAGNOLIA_DECOMPILER", "").strip().lower()
    cfr_jar = os.getenv("MAGNOLIA_CFR_JAR", "").strip()

    if preferred == "jadx" and shutil.which("jadx"):
        subprocess.run(["jadx", "-d", str(target_dir), str(jar_path)], check=True)
        return "jadx"

    if cfr_jar:
        subprocess.run(["java", "-jar", cfr_jar, str(jar_path), "--outputdir", str(target_dir)], check=True)
        return "cfr"

    return "none"


def _class_inventory(unpack_dir: Path) -> list[str]:
    return sorted(str(path.relative_to(unpack_dir)) for path in unpack_dir.rglob("*.class"))


def _java_inventory(decompile_dir: Path) -> list[str]:
    return sorted(str(path.relative_to(decompile_dir)) for path in decompile_dir.rglob("*.java"))


def _summarize_classes(class_files: list[str]) -> dict:
    packages: dict[str, int] = {}
    for item in class_files:
        package = "/".join(item.split("/")[:-1]) or "<root>"
        packages[package] = packages.get(package, 0) + 1
    top_packages = sorted(packages.items(), key=lambda item: (-item[1], item[0]))[:15]
    return {"class_count": len(class_files), "top_packages": top_packages}


def analyze_module(module_key: str) -> Path:
    paths = build_paths()
    coordinate = _find_coordinate(module_key)
    jar_path = _jar_path(paths, coordinate)
    if not jar_path.exists():
        raise FileNotFoundError(f"Jar not found: {jar_path}")

    unpack_dir = paths.unpack_dir / coordinate.group_id / coordinate.artifact_id / coordinate.version
    decompile_dir = paths.decompile_dir / coordinate.group_id / coordinate.artifact_id / coordinate.version

    unpack_jar(jar_path, unpack_dir)
    decompiler = decompile_jar(jar_path, decompile_dir)

    class_files = _class_inventory(unpack_dir)
    java_files = _java_inventory(decompile_dir) if decompiler != "none" else []
    summary = _summarize_classes(class_files)

    lines = [
        f"# {coordinate.artifact_id} {coordinate.version}",
        "",
        "## Identity",
        "",
        f"- Group ID: `{coordinate.group_id}`",
        f"- Artifact ID: `{coordinate.artifact_id}`",
        f"- Version: `{coordinate.version}`",
        f"- GAV: `{coordinate.gav}`",
        "",
        "## Local Assets",
        "",
        f"- Jar: `{jar_path.relative_to(paths.root)}`",
        f"- Unpacked: `{unpack_dir.relative_to(paths.root)}`",
        f"- Decompiled: `{decompile_dir.relative_to(paths.root)}`",
        f"- Decompiler used: `{decompiler}`",
        "",
        "## Structural Summary",
        "",
        f"- Class files found: `{summary['class_count']}`",
        f"- Decompiled Java files found: `{len(java_files)}`",
        "",
        "## Top Packages",
        "",
    ]

    for package, count in summary["top_packages"]:
        lines.append(f"- `{package}`: {count} classes")

    lines.extend(
        [
            "",
            "## Interpretation Notes",
            "",
            "- Start by inspecting package clusters with high class density.",
            "- Look for Magnolia-specific entry points such as module descriptors, commands, UI definitions, rendering, templating, and REST integration.",
            "- If decompilation is unavailable, install `jadx` or set `MAGNOLIA_CFR_JAR` for source-level inspection.",
            "",
            "## Next Enrichment Tasks",
            "",
            "- Identify the module bootstrap path and key public services.",
            "- Map important classes to Magnolia concepts such as apps, dialogs, renderers, commands, and configuration.",
            "- Link related Magnolia docs from `knowledge/docs/` once the docs crawl grows.",
            "",
        ]
    )

    note_path = paths.modules_knowledge_dir / coordinate.markdown_filename()
    write_text(note_path, "\n".join(lines))
    return note_path


def analyze_all_modules() -> list[Path]:
    generated: list[Path] = []
    for coordinate in load_artifact_coordinates():
        generated.append(analyze_module(coordinate.module_key))
    return generated
