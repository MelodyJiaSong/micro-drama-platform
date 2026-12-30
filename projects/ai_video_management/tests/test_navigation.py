"""Navigation entries are independent of production data."""
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from apps.api.routes import navigation__route as nav


@pytest.fixture
def browser(tmp_path, monkeypatch):
    # Isolate the registry while exercising real route validation.
    monkeypatch.setattr(nav, "_index", lambda _: tmp_path / "index.json")
    app = FastAPI()
    app.include_router(nav.router)
    return TestClient(app)


endpoint = "/api/navigation/transient"


def test_temporary_registration(browser, tmp_path):
    source = tmp_path / "report.html"
    source.write_text("report")
    initial = browser.get(endpoint).json()
    entry = {"href": "/report.html?scene=s1#detail", "title": "对照"}
    for title in ["初版", "对照"]:
        response = browser.post(endpoint, json={**entry, "action": "register", "title": title})
        assert response.status_code == 200
    assert browser.get(endpoint).json() == [entry, *initial]
    for _ in range(2):
        assert browser.post(endpoint, json={**entry, "action": "remove"}).json() == initial
    assert source.read_text() == "report"


@pytest.mark.parametrize("href", ["//example.org", "/api/foo", "/foo/../bar", "/test?token=secret",
                                  "/__navigation", "/path%5cfoo", "/file.exe", "javascript:alert(1)"])
def test_reject_non_pages(browser, href):
    assert browser.post(endpoint, json={"action": "register", "href": href, "title": "试验"}).status_code == 422
