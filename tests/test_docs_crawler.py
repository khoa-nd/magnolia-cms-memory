from pathlib import Path

from magnolia_cms_memory.services.docs_crawler import _doc_path_from_url


def test_doc_path_for_root() -> None:
    path = _doc_path_from_url(Path("knowledge/docs"), "https://docs.magnolia-cms.com/")
    assert path == Path("knowledge/docs/index.md")


def test_doc_path_for_nested_url() -> None:
    path = _doc_path_from_url(
        Path("knowledge/docs"),
        "https://docs.magnolia-cms.com/product-docs/6.3/administration.html",
    )
    assert path == Path("knowledge/docs/product-docs/6.3/administration.md")
