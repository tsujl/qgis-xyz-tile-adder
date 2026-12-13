"""Build the ZIP for installation through the QGIS Plugin Manager."""

from configparser import ConfigParser
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parent
PLUGIN = ROOT / "japan_xyz"


def main():
    metadata = ConfigParser()
    metadata.read(PLUGIN / "metadata.txt", encoding="utf-8")
    version = metadata["general"]["version"]
    output = ROOT / f"XYZ-Tile-Adder-v{version}.zip"

    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        for name in ("__init__.py", "catalog.py", "plugin.py", "metadata.txt", "icon.png"):
            archive.write(PLUGIN / name, f"japan_xyz/{name}")
        for name in ("LICENSE", "README.md", "README.en.md", "THIRD_PARTY_NOTICES.md"):
            archive.write(ROOT / name, f"japan_xyz/{name}")

    print(output)


if __name__ == "__main__":
    main()
