from pathlib import Path

import pytest

from libs.application.queries.media__query import MediaQuery
from libs.common.exposed_tree import ExposedTree, MEDIA_EXTENSIONS
from libs.common.safe_resolve import SafeResolver
from libs.domain.errors.file__error import FileNotInSandboxError, UnsupportedFileExtensionError


def test_publish_zip_is_a_download_without_becoming_media(tmp_path: Path) -> None:
    rel = 'ai_videos/edu_videos/series/t01/publishing/bundle.zip'
    path = tmp_path / rel
    path.parent.mkdir(parents=True)
    path.write_bytes(b'PK\x05\x06' + b'\x00' * 18)
    query = MediaQuery(ExposedTree(tmp_path), SafeResolver(tmp_path))

    result = query.serve(rel)

    assert result.resolved_path == path
    assert result.media_type == 'application/zip'
    assert result.disposition == 'attachment'
    assert '.zip' not in MEDIA_EXTENSIONS


def test_zip_download_keeps_path_and_extension_guards(tmp_path: Path) -> None:
    query = MediaQuery(ExposedTree(tmp_path), SafeResolver(tmp_path))
    with pytest.raises(FileNotInSandboxError):
        query.serve('../bundle.zip')
    with pytest.raises(UnsupportedFileExtensionError):
        query.serve('ai_videos/edu_videos/series/t01/publishing/file.exe')
