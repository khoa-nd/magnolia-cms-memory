from magnolia_cms_memory.models import ArtifactCoordinate
from magnolia_cms_memory.services.artifact_fetcher import build_artifact_url


def test_build_artifact_url() -> None:
    coordinate = ArtifactCoordinate(
        group_id="info.magnolia",
        artifact_id="magnolia-core",
        version="6.4.3",
    )
    url = build_artifact_url("https://nexus.magnolia-cms.com/repository/public", coordinate)
    assert url == (
        "https://nexus.magnolia-cms.com/repository/public/"
        "info/magnolia/magnolia-core/6.4.3/magnolia-core-6.4.3.jar"
    )
