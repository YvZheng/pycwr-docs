"""Check the local viewer endpoints without opening a port."""
from pathlib import Path
import secrets
from pycwr.GraphicalInterface import create_app

file = Path("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2").resolve()
token = secrets.token_urlsafe(24)
app = create_app(allowed_roots=[file.parent], auth_token=token)
client = app.test_client()
headers = {"X-Pycwr-Token": token}
assert client.get("/").status_code == 200
assert client.get("/api/files").status_code == 403
for endpoint in ("files", "tree", "catalog"):
    response = client.get("/api/" + endpoint, headers=headers,
                          query_string={"dir": str(file.parent)})
    assert response.status_code == 200
query = dict(path=str(file), field="dBZ", sweep=0)
meta = client.get("/api/metadata", headers=headers, query_string=query)
print(meta.json["sweeps"], meta.json["fields"])
for plot in ("ppi", "ppi_map", "section"):
    if plot == "section":
        query.update(start_x_km=-15, start_y_km=0, end_x_km=15, end_y_km=0)
    response = client.get(f"/plot/{plot}.png", headers=headers, query_string=query)
    assert response.status_code == 200 and response.mimetype == "image/png"
    Path(f"viewer-{plot}.png").write_bytes(response.data)
