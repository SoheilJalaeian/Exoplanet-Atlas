"""Draw the offline, strain-level TRAPPIST-1 comparison as accessible SVG."""

from decimal import Decimal
from html import escape

from .__main__ import calculate
from .reference import ROOT, reviewed_growth

INK = "#132f42"
MUTED = "#466076"
TEAL = "#006e68"
REASONS = {
    "theoretical_minimum": "Lower bound is theoretical",
    "class_conflict": "Optimum conflicts with the class label",
    "optimum_only": "Only an optimum interval in the abstract",
    "single_point": "Only one growth temperature in the abstract",
}


def render():
    records = reviewed_growth()
    results = list(calculate())
    planets = {r["planet"]: r["equilibrium_c"] for r in results}
    groups = ["Psychrophiles", "Mesophiles", "Hyperthermophiles"]
    if set(groups) != {r["group"] for r in records} or len(planets) != 7:
        raise ValueError("Review the figure layout for the new pilot")
    columns = [518 + i * 92 for i in range(len(planets))]
    height = 378 + len(records) * 36 + len(groups) * 40
    parts = [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="1140" height="{height}" '
            f'viewBox="0 0 1140 {height}" font-family="Arial, sans-serif" role="img" aria-labelledby="title desc">'
        ),
        '<title id="title">TRAPPIST-1 equilibrium temperatures and terrestrial growth ranges</title>',
        (
            '<desc id="desc">Each cell compares one planet with one reviewed strain. '
            "The final section lists exclusions. Class totals use eligible strains only.</desc>"
        ),
        '<rect width="100%" height="100%" fill="white"/>',
    ]

    def label(x, y, value, size=15, color=INK, weight=400, anchor="start"):
        parts.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(value)}</text>'
        )

    def study(row, y):
        parts.append(
            f'<a href="{escape(row["source"])}"><title>{escape(row["locator"])}</title>'
        )
        label(38, y, row["strain_id"], 15, "#125679")
        parts.append("</a>")

    label(38, 40, "TRAPPIST-1    /    THERMAL REFERENCE A", 14, TEAL, 700)
    label(
        38,
        84,
        "Which growth ranges contain each planet’s temperature estimate?",
        29,
        INK,
        700,
    )
    label(
        38,
        118,
        "Each column uses a nominal equilibrium temperature (°C). Fractions count matches among eligible strains in this sample.",
        17,
        MUTED,
    )
    label(38, 187, "STRAIN  /  STUDY LINK", 13, MUTED, 700)
    label(343, 187, "RANGE (°C)", 13, MUTED, 700)
    for x, (planet, temp) in zip(columns, planets.items(), strict=True):
        label(x, 159, planet.split()[-1], 20, INK, 700, "middle")
        label(x, 187, f"{temp:.2f}".replace("-", "−"), 16, INK, 400, "middle")

    y = 201
    for group in groups:
        parts.append(f'<rect x="28" y="{y}" width="1084" height="36" fill="{INK}"/>')
        label(38, y + 24, group, 17, "white", 700)
        cells = [r for r in results if r["group"] == group]
        for x, cell in zip(columns, cells, strict=True):
            total = (
                f"{cell['matches']}/{cell['eligible']}" if cell["eligible"] else "N/A"
            )
            label(x, y + 24, total, 16, "white", 700, "middle")
        y += 38
        for r in records:
            if r["group"] != group or r["decision"] != "include":
                continue
            study(r, y + 22)
            label(343, y + 22, f"{r['min_c']} to {r['max_c']}".replace("-", "−"))
            for x, cell in zip(columns, cells, strict=True):
                hit = r["strain_id"] in cell["matching_strains"].split(" | ")
                state = (
                    "Inside"
                    if hit
                    else (
                        "Below"
                        if cell["equilibrium_c"] < Decimal(r["min_c"])
                        else "Above"
                    )
                )
                fill = TEAL if hit else "#edf3f6"
                parts.append(
                    f'<rect x="{x - 45}" y="{y}" width="90" height="34" fill="{fill}"/>'
                )
                label(
                    x,
                    y + 22,
                    state,
                    14,
                    "white" if hit else MUTED,
                    700 if hit else 400,
                    "middle",
                )
            y += 36
        y += 2

    y += 34
    label(38, y, "Excluded from all fractions", 20, INK, 700)
    for r in records:
        if r["decision"] != "include":
            y += 36
            study(r, y)
            label(395, y, r["group"], 15, MUTED)
            label(590, y, REASONS[r["decision"]])
    parts.append(f'<path d="M 38 {y + 24} H 1102" stroke="#b5c7d1"/>')
    label(
        38,
        y + 54,
        "Exploratory comparison only. Equilibrium temperatures cannot establish surface conditions or survival.",
        16,
        INK,
        700,
    )
    parts.append(
        '<a href="https://www.aanda.org/articles/aa/pdf/2020/08/aa37392-19.pdf#page=8">'
    )
    label(
        38,
        y + 81,
        "Planet estimates from Ducrot et al. (2020), Table 4, assuming zero Bond albedo. Open this SVG to follow study links.",
        15,
        MUTED,
    )
    parts.append("</a></svg>")
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    (ROOT / "outputs").mkdir(exist_ok=True)
    (ROOT / "outputs/trappist1.svg").write_text(
        render(), encoding="utf-8", newline="\n"
    )
