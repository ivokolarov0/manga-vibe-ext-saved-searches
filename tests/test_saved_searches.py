"""Saved searches: a name for the library page's filters and sort, e.g. Isekai."""

import json

from app import users
from app.db import SessionLocal, get_setting
from app.plugins import Context, manager

API = "/api/plugins/saved-searches/api/searches"


def test_the_list_is_the_jobs(client):
    """Kept in jobs:saved-searches, where a replacement finds it, with every filter the library has and not the
    time zone."""
    r = client.post(API, json={"name": "Autumn", "query": "added_from=2026-09-01&added_to=2026-11-30&tz=Europe/Sofia"})
    assert r.status_code == 200 and r.json()["query"] == "added_from=2026-09-01&added_to=2026-11-30"
    with SessionLocal() as db:
        assert [x["name"] for x in get_setting(db, "jobs:saved-searches", [])] == ["Autumn"]
    client.delete(f"{API}/{r.json()['id']}")


def test_an_assistants_tool(client):
    """The person's saved searches, as run_mcp_tool returns them."""
    made = client.post(API, json={"name": "Isekai", "query": "genre=Isekai&sort=year"}).json()
    try:
        p = manager.plugins["saved-searches"]
        assert [t.name for t in p.mcp_tools] == ["list"]
        with SessionLocal() as db:
            found = p.run_mcp_tool(Context(p, db), "list", {})
            # and as user 2, who has none
            with users.acting_as(users.User(2, "Kid", can_manage=False)):
                theirs = p.run_mcp_tool(Context(p, db), "list", {})
        assert found == {"saved_searches": [{"name": "Isekai", "query": "genre=Isekai&sort=year"}]}
        assert json.dumps(found)  # what an assistant gets must be JSON
        assert theirs == {"saved_searches": []}
    finally:
        client.delete(f"{API}/{made['id']}")


def test_saved_searches(client):
    assert client.get(API).json() == []
    # only filters and sort are kept, not the page
    r = client.post(API, json={"name": " Isekai ", "query": "?genre=Isekai&sort=year&page=3&x=1"})
    first = r.json()
    assert first["name"] == "Isekai" and first["query"] == "genre=Isekai&sort=year"
    client.post(API, json={"name": "Reading", "query": "read=reading"})
    # the same name again replaces its filters
    again = client.post(API, json={"name": "isekai", "query": "genre=Isekai&genre=Magic"}).json()
    assert again["id"] == first["id"] and again["query"] == "genre=Isekai&genre=Magic"
    short = client.post(API, json={"name": "Short", "query": "volumes_max=10&length_unknown=true&page=2"}).json()
    assert short["query"] == "volumes_max=10&length_unknown=true"
    assert [x["name"] for x in client.get(API).json()] == ["Isekai", "Reading", "Short"]
    assert client.post(API, json={"name": "Empty", "query": "page=2"}).status_code == 400
    assert client.post(API, json={"name": "", "query": "fav=1"}).status_code == 422
    for x in client.get(API).json():
        assert client.delete(f"{API}/{x['id']}").json() == {"ok": True}
    assert client.delete(f"{API}/999").status_code == 404
    assert client.get(API).json() == []


def test_switched_off(client):
    """Off in Settings -> Plugins: no Saved button, no script, its API answers 404; the searches stay."""
    client.post(API, json={"name": "Faves", "query": "fav=1"})
    plugin = next(p for p in client.get("/api/plugins").json()["plugins"] if p["id"] == "saved-searches")
    assert plugin["enabled"] and plugin["ui"]
    page = client.get("/").text
    assert "<!-- slot:" not in page  # every slot is filled in (or emptied)
    assert "savedSearchesSheet" in page and '<script src="/plugins/saved-searches.js">' in page
    assert '<div class="plugin-ui" data-plugin="saved-searches" data-order="50">' in page
    assert 'Alpine.store("savedSearches"' in client.get("/plugins/saved-searches.js").text
    assert ".saved-item" in client.get("/custom.css").text
    # what the page adds when the plugin is switched on without reloading (app.js)
    ui = client.get("/api/plugins/saved-searches/ui").json()
    assert set(ui["html"]) == {"library-tools", "library-filters", "sheets"}
    assert ui["js"] == "/plugins/saved-searches.js" and ui["css"] == "/plugins/saved-searches.css"
    assert ".saved-item" in client.get(ui["css"]).text
    try:
        client.put("/api/plugins/saved-searches", json={"enabled": False})
        page = client.get("/").text
        assert "savedSearchesSheet" not in page and "saved-searches.js" not in page
        # its markup gone, the slot kept for later (other plugins' markup, e.g. Random manga, stays)
        assert 'data-plugin="saved-searches"' not in page
        assert '<div class="plugin-slot" data-slot="library-tools">' in page
        assert client.get("/plugins/saved-searches.js").status_code == 404
        assert client.get("/plugins/saved-searches.css").status_code == 404
        assert client.get("/api/plugins/saved-searches/ui").status_code == 404
        assert ".saved-item" not in client.get("/custom.css").text
        assert client.get(API).status_code == 404
    finally:
        client.put("/api/plugins/saved-searches", json={"enabled": True})
    assert [x["name"] for x in client.get(API).json()] == ["Faves"]
    for x in client.get(API).json():
        client.delete(f"{API}/{x['id']}")
