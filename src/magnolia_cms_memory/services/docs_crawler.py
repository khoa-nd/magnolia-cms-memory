from __future__ import annotations

from collections import deque
from pathlib import Path
from typing import Optional
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as to_markdown

from magnolia_cms_memory.config import build_paths, load_settings
from magnolia_cms_memory.utils.fs import ensure_dir, write_json, write_text


def _normalize_url(url: str) -> str:
    parsed = urlparse(url)
    normalized = parsed._replace(fragment="", query="")
    return normalized.geturl().rstrip("/") or url


def _is_allowed(url: str, allowed_domains: set[str]) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in {"http", "https"} and parsed.netloc in allowed_domains


def _doc_path_from_url(output_dir: Path, url: str) -> Path:
    parsed = urlparse(url)
    relative = parsed.path.strip("/")
    if not relative:
        return output_dir / "index.md"
    target = output_dir / relative
    if target.suffix != ".md":
        target = target / "index.md" if "." not in target.name else target.with_suffix(".md")
    return target


def crawl_docs(limit: Optional[int] = None) -> dict:
    settings = load_settings()
    paths = build_paths()
    docs_settings = settings["docs"]

    max_pages = limit or docs_settings["max_pages"]
    base_url = docs_settings["base_url"]
    allowed_domains = set(docs_settings["allowed_domains"])
    timeout = docs_settings["request_timeout_seconds"]

    ensure_dir(paths.docs_output_dir)
    ensure_dir(paths.raw_html_dir)

    queue = deque(urljoin(base_url, path) for path in docs_settings["start_paths"])
    visited: set[str] = set()
    manifest: list[dict] = []
    session = requests.Session()

    while queue and len(visited) < max_pages:
        url = _normalize_url(queue.popleft())
        if url in visited or not _is_allowed(url, allowed_domains):
            continue

        response = session.get(url, timeout=timeout)
        if response.status_code != 200 or "text/html" not in response.headers.get("content-type", ""):
            visited.add(url)
            continue

        visited.add(url)
        soup = BeautifulSoup(response.text, "html.parser")

        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()

        title = (soup.title.string or "").strip() if soup.title else ""
        body = soup.body or soup
        markdown = to_markdown(str(body), heading_style="ATX")
        markdown = f"# {title}\n\nSource: {url}\n\n{markdown}".strip() + "\n"

        html_name = urlparse(url).path.strip("/").replace("/", "__") or "index"
        write_text(paths.raw_html_dir / f"{html_name}.html", response.text)
        doc_path = _doc_path_from_url(paths.docs_output_dir, url)
        write_text(doc_path, markdown)

        manifest.append({"url": url, "title": title, "markdown_path": str(doc_path.relative_to(paths.root))})

        for anchor in soup.find_all("a", href=True):
            candidate = _normalize_url(urljoin(url, anchor["href"]))
            if candidate not in visited and _is_allowed(candidate, allowed_domains):
                queue.append(candidate)

    manifest_payload = {"count": len(manifest), "pages": manifest}
    write_json(paths.manifest_dir / "docs_manifest.json", manifest_payload)
    return manifest_payload
