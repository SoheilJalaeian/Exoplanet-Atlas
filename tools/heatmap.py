"""Draw the four reference scenarios from the same exported rows as the map."""

import csv
from pathlib import Path

REPORTS = Path(__file__).resolve().parents[1] / "reports"


def render():
    with (REPORTS / "reference-v1.csv").open(encoding="utf-8") as f:
        records = list(csv.DictReader(f))
    classes = list(dict.fromkeys(r["group"] for r in records))
    planets = list(dict.fromkeys(r["planet"] for r in records))
    cells = {(r["offset_k"], r["planet"], r["group"]): r for r in records}
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 810" role="img" aria-label="Four temperature scenarios for TRAPPIST-1">',
        '<rect width="1120" height="810" fill="#fff"/>',
        '<g font-family="Segoe UI, sans-serif" fill="#13283e">',
    ]

    def label(x, y, string, size=15, anchor="start", color="#13283e", weight=400):
        svg.append(
            f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{string}</text>'
        )

    label(26, 43, "TRAPPIST-1  /  Growth-range overlap", 28, weight=650)
    label(
        26,
        72,
        "Each cell shows matching strains divided by eligible strains. Darker shading indicates greater overlap.",
        17,
    )
    for i, k in enumerate(("-20", "0", "20", "40")):
        x = 26 + 544 * (i % 2)
        y = 118 + 327 * (i // 2)
        label(
            x,
            y,
            ("Equilibrium" if k == "0" else f"{int(k):+d} K offset"),
            21,
            weight=650,
        )
        for j, group in enumerate(classes):
            label(x + 151 + 104 * j, y + 28, group, 11, "middle", weight=600)
        for n, planet in enumerate(planets):
            top = y + 39 + n * 33
            label(x, top + 20, planet, 13)
            for j, group in enumerate(classes):
                cell = cells[k, planet, group]
                pct = float(cell["sample_overlap_pct"])
                fill = {
                    0: "#ecf2f6",
                    33: "#89d3ce",
                    50: "#46b6b5",
                    67: "#25878e",
                    100: "#09445d",
                }[round(pct)]
                left = x + 101 + 104 * j
                svg.append(
                    f'<rect x="{left}" y="{top}" width="100" height="29" rx="4" fill="{fill}"/>'
                )
                label(
                    left + 50,
                    top + 20,
                    cell["matches"] + " / " + cell["eligible"],
                    14,
                    "middle",
                    "white" if pct > 60 else "#13283e",
                    600,
                )
    label(
        26,
        772,
        "Exploratory sample of 11 strains. Offsets are hypothetical. No survival probability or ranking is inferred.",
        16,
    )
    label(
        26,
        796,
        "NASA Exoplanet Archive  ·  Ducrot et al. (2020)  ·  Safari et al. v1.0.0  ·  Literature review in the source register",
        13,
    )
    return "\n".join(svg + ["</g></svg>", ""])


if __name__ == "__main__":
    (REPORTS / "scenarios.svg").write_text(render(), encoding="utf-8", newline="\n")
