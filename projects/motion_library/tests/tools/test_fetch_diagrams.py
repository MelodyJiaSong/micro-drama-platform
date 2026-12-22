from pathlib import Path

from tools.fetch_diagrams import SOURCES, diagram_id
from tools.render_manual_pages import parse_pages


def test_diagram_sources_have_stable_unique_ids_and_supported_extensions():
    titles = [source[2] for source in SOURCES]
    identifiers = [diagram_id(title) for title in titles]

    assert len(identifiers) == len(set(identifiers))
    assert all(identifier == diagram_id(title) for identifier, title in zip(identifiers, titles))
    assert all(Path(title).suffix.lower() in {".jpg", ".jpeg", ".png", ".svg", ".gif", ".pdf"} for title in titles)
    assert {source[0] for source in SOURCES} == {
        "中国武术", "日本武技", "韩国与东亚武技", "欧洲与西方武技", "通用格斗与训练",
    }
    assert any(title.endswith(".pdf") for title in titles)


def test_manual_page_ranges_are_sorted_and_deduplicated():
    assert parse_pages("8,3-5,4") == [3, 4, 5, 8]
