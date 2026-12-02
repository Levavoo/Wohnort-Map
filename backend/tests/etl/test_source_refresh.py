import hashlib
import io
import zipfile

import httpx
import pytest

from app.etl import import_oepnv, import_osm


def zip_feed():
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name in ("stops.txt", "trips.txt", "stop_times.txt"):
            archive.writestr(name, "header\n")
    return buffer.getvalue()


def mock_downloads(monkeypatch, handler):
    client = httpx.Client
    monkeypatch.setattr(httpx, "Client", lambda **kw: client(transport=httpx.MockTransport(handler), **kw))


def test_delfi_follows_new_edition_and_preserves_previous(monkeypatch, tmp_path):
    monkeypatch.setattr(import_oepnv.settings, "raw_data_dir", str(tmp_path))
    url = "https://mobi.nrw/gtfs-deutschland-gesamt.zip"
    edition = "20261130"
    payload = zip_feed()

    def respond(request):
        if request.url.host == "mobi.nrw":
            location = f"https://example.org/{edition}_fahrplaene_gesamtdeutschland_gtfs.zip"
            return httpx.Response(302, headers={"Location": location})
        return httpx.Response(200, content=payload)

    mock_downloads(monkeypatch, respond)
    first = import_oepnv._download_gtfs(url)
    assert first.read_bytes() == payload
    edition = "20261207"
    payload = b"unavailable"
    with pytest.raises(zipfile.BadZipFile):
        import_oepnv._download_gtfs(url)
    assert list(first.parent.iterdir()) == [first]
    payload = zip_feed()
    second = import_oepnv._download_gtfs(url)
    assert first != second and second.exists()


def test_forced_osm_refresh_validates_before_replacing(monkeypatch, tmp_path):
    monkeypatch.setattr(import_osm.settings, "raw_data_dir", str(tmp_path))
    monkeypatch.setenv("OSM_FORCE_IMPORT", "1")
    target = tmp_path / "osm" / "germany-latest.osm.pbf"
    target.parent.mkdir()
    target.write_bytes(b"old")
    expected = hashlib.md5(b"new", usedforsecurity=False).hexdigest()
    data = b"bad"

    def respond(request):
        if request.url.path.endswith(".md5"):
            return httpx.Response(200, text=expected)
        return httpx.Response(200, content=data)

    mock_downloads(monkeypatch, respond)
    with pytest.raises(ValueError):
        import_osm.maybe_download_geofabrik()
    assert target.read_bytes() == b"old"
    data = b"new"
    assert import_osm.maybe_download_geofabrik().read_bytes() == b"new"
