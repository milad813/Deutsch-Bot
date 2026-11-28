"""Convert authored PNG page crops to WebP and point packs at the smaller files.

Originals stay in place; the script only writes new WebP files and updates the
private pack media entries. Run seed_tutor_pack afterwards to refresh
MediaAsset.file paths.
"""
import argparse
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PACK_ROOT = ROOT / "content_packs" / "starten_a1"
MEDIA_ROOT = ROOT / "media"
MAX_WIDTH = 1400
QUALITY = 78


def convert(src: Path, dst: Path) -> tuple[int, int]:
    dst.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as image:
        if image.width > MAX_WIDTH:
            height = round(image.height * MAX_WIDTH / image.width)
            image = image.resize((MAX_WIDTH, height))
        image = image.convert("RGB")
        image.save(dst, "WEBP", quality=QUALITY, method=6)
    return src.stat().st_size, dst.stat().st_size


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    original = optimized = 0
    for pack_path in sorted(PACK_ROOT.glob("lek*/pack.json")):
        pack = json.loads(pack_path.read_text(encoding="utf-8"))
        changed = False
        for item in pack.get("media") or []:
            if item.get("kind") != "image":
                continue
            src = MEDIA_ROOT / item["file"]
            if not src.exists() or src.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
                continue
            rel = Path(item["file"])
            parts = list(rel.parts)
            if "img" not in parts:
                continue
            parts[parts.index("img")] = "img_webp"
            dst = MEDIA_ROOT.joinpath(*parts).with_suffix(".webp")
            if not dst.exists():
                if args.dry_run:
                    print(f"would convert {src} -> {dst}")
                    continue
                before, after = convert(src, dst)
                original += before
                optimized += after
                print(f"{src.name}: {before // 1024}KB -> {after // 1024}KB")
            item["file"] = str(dst.relative_to(MEDIA_ROOT)).replace("\\", "/")
            changed = True
        if changed and not args.dry_run:
            pack_path.write_text(
                json.dumps(pack, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
    if not args.dry_run:
        print(f"converted total: {original // (1024 * 1024)}MB -> {optimized // (1024 * 1024)}MB")


if __name__ == "__main__":
    main()
