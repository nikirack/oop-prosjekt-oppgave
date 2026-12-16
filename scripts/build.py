import shutil
import sys
import zipfile
from pathlib import Path

from PyInstaller.__main__ import run

NAME = "casino-game"
ROOT: Path = Path(__file__).resolve().parent.parent


def main() -> None:
    run(
        [
            "--noconfirm",
            "--clean",
            "--onefile",
            "--name", NAME,
            "--collect-data", "pyfiglet",
            "--distpath", str(ROOT / "dist"),
            "--workpath", str(ROOT / "build"),
            "--specpath", str(ROOT),
            str(ROOT / "src" / "casino" / "__main__.py"),
        ]
    )
    print(f"Ferdig: {pakke()}")


def pakke() -> Path:
    """Legger den ferdige fila i release/ med riktig navn for plattformen."""
    release = ROOT / "release"
    release.mkdir(exist_ok=True)

    if sys.platform == "win32":
        maal = release / f"{NAME}-windows.exe"
        shutil.copy2(ROOT / "dist" / f"{NAME}.exe", maal)
    elif sys.platform == "darwin":
        maal = release / f"{NAME}-mac.zip"
        with zipfile.ZipFile(maal, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(ROOT / "dist" / NAME, arcname=NAME)   # beholder kjørbar-bit
    else:
        raise SystemExit("Bygging støttes bare på Windows og macOS")

    return maal


if __name__ == "__main__":
    main()