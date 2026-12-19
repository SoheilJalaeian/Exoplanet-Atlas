"""Read-only loopback dashboard. Screen and downloads share one selection."""

import argparse
import io
import json
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pandas as pd

from mapper.build import build, check
from mapper.reference import RAW, rows
from mapper.survey import GROUPS

APP = Path(__file__).parent
PAGE = 10


class Atlas:
    def __init__(self, path):
        self.manifest = check(path)
        self.planets = (
            pd.read_parquet(path / "planets.parquet")
            .sort_values(["reference_system", "planet"], ascending=[False, True])
            .set_index("planet", drop=False)
        )
        self.scores = pd.read_parquet(path / "scores.parquet")
        self.options = self.manifest["configuration"]["offsets_k"]
        self.info = dict(
            groups=GROUPS,
            scenarios=self.options,
            scope=self.manifest["scope"],
            run_id=self.manifest["run_id"],
            stars=sorted(self.planets.stellar_group.unique()),
            **{
                k: rows(path / f"{k}.csv")
                for k in ["records", "observations", "coverage"]
            },
        )

    def select(self, q):
        radius = q.get("radius", "1.6")
        cases = list(dict.fromkeys([q.get("case", "A"), q.get("compare", "")]))
        cases = [s for s in cases if s]
        if (
            radius not in ("1.4", "1.6", "1.8")
            or not cases
            or not set(cases) <= self.options.keys()
        ):
            raise ValueError("Invalid filter")
        p = self.planets
        p = p[
            (p.cohort == q.get("cohort", "candidate"))
            & (p.radius_earth <= float(radius))
        ]
        if q.get("star"):
            p = p[p.stellar_group == q["star"]]
        if q.get("source"):
            p = p[p.temperature_source == q["source"]]
        if q.get("search"):
            term = q["search"].strip()
            p = p[
                p.planet.str.contains(term, case=False, regex=False)
                | p.host.str.contains(term, case=False, regex=False)
            ]
        table = self.scores
        table = table[table.planet.isin(p.index) & table.scenario.isin(cases)]
        if q.get("quality"):
            table = table[table.quality == q["quality"]]
        if q.get("hits") == "1":
            table = table[table.planet.isin(table.loc[table.matches > 0, "planet"])]
        return p[p.index.isin(table.planet)], table

    def response(self, route, q):
        if route == "/info":
            return "application/json", json.dumps(self.info).encode()
        if route == "/manifest.json":
            return "application/json", json.dumps(self.manifest, indent=2).encode()
        if route not in ("/view", "/scores.csv", "/scores.parquet"):
            raise KeyError(route)
        planets, table = self.select(q)
        if route == "/scores.csv":
            return "text/csv", table.to_csv(index=False).encode("utf-8-sig")
        if route == "/scores.parquet":
            buf = io.BytesIO()
            table.to_parquet(buf, index=False)
            return "application/vnd.apache.parquet", buf.getvalue()
        page = max(0, min(int(q.get("page", 0)), (len(planets) - 1) // PAGE))
        subset = planets.iloc[page * PAGE : page * PAGE + PAGE]
        visible = table[table.planet.isin(subset.index)]
        result = {
            "page": page,
            "size": PAGE,
            "total": len(planets),
            "rows": len(table),
            "planets": json.loads(
                subset.to_json(orient="records", double_precision=12)
            ),
            "scores": json.loads(
                visible.to_json(orient="records", double_precision=12)
            ),
        }
        return "application/json", json.dumps(result).encode()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        request = urlsplit(self.path)
        route = request.path
        static = {
            "/": ("index.html", "text/html"),
            "/atlas.css": ("atlas.css", "text/css"),
            "/atlas.js": ("atlas.js", "text/javascript"),
        }
        try:
            if route in static:
                name, mime = static[route]
                data = (APP / name).read_bytes()
            else:
                q = {
                    k: v[0]
                    for k, v in parse_qs(request.query, max_num_fields=20).items()
                }
                mime, data = self.server.atlas.response(route, q)
        except KeyError:
            self.send_error(404)
            return
        except ValueError:
            self.send_error(400)
            return
        self.send_response(200)
        self.send_header(
            "Content-Type",
            mime + ("; charset=utf-8" if mime.startswith("text/") else ""),
        )
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'",
        )
        if route.startswith("/scores."):
            self.send_header(
                "Content-Disposition", f'attachment; filename="mapper-{route[1:]}"'
            )
        self.end_headers()
        self.wfile.write(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--open", action="store_true")
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--bundle", type=Path)
    choice.add_argument("--reference", action="store_true")
    args = parser.parse_args()
    full = not args.reference and (RAW / "nasa.csv").exists()
    atlas = Atlas(args.bundle or build(full))
    try:
        listener = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    except OSError:
        if not args.open:
            raise
        listener = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    with listener as server:
        server.atlas = atlas
        url = f"http://127.0.0.1:{server.server_port}/"
        print(atlas.info["run_id"], url, flush=True)
        if args.open:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
