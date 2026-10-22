from pathlib import Path

from babel.messages.mofile import write_mo
from babel.messages.pofile import read_po

ROOT = Path(__file__).resolve().parents[1]
TRANSLATIONS = ROOT / "translations"


def main():
    for locale_dir in sorted(TRANSLATIONS.iterdir()):
        po = locale_dir / "LC_MESSAGES" / "messages.po"
        if not po.exists():
            continue
        mo = po.with_suffix(".mo")
        with open(po, "rb") as fp:
            catalog = read_po(fp, locale=locale_dir.name)
        with open(mo, "wb") as fp:
            write_mo(fp, catalog)
        print(f"Compiled {mo}")


if __name__ == "__main__":
    main()
