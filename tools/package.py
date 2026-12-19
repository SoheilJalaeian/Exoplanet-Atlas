"""Package only source, reviewed extracts and reports. Exclude full local ledgers."""

from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = (
    "README.md",
    "PROJECT_STATUS.md",
    "ROADMAP.md",
    "Launch Mapper.cmd",
    ".gitignore",
    ".gitattributes",
    "pyproject.toml",
    "requirements-*.txt",
    "app/*.py",
    "app/*.md",
    "app/atlas.*",
    "app/index.html",
    "config/*",
    "data/raw/README.md",
    "data/processed/README.md",
    "data/reference/*",
    "docs/*.md",
    "outputs/README.md",
    "reports/*.md",
    "reports/*.csv",
    "reports/*.svg",
    "reports/benchmark.json",
    "src/mapper/*.py",
    "tests/*.py",
    "tests/*.cjs",
    "tests/fixtures/*.csv",
    "tools/*.py",
)


def package():
    path = ROOT / "outputs/mapper-v1.0.0.zip"
    path.parent.mkdir(exist_ok=True)
    with ZipFile(path, "w", compression=ZIP_DEFLATED) as archive:
        for pattern in PATTERNS:
            for file in sorted(ROOT.glob(pattern)):
                if file.is_file():
                    archive.write(file, file.relative_to(ROOT))
    with ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise ValueError("Corrupt archive")
    print(path, sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    package()
