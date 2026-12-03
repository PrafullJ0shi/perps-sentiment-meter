"""Turn a Ductus page render (dark ink on white) into a transparent PNG in a chosen ink colour.

    python scripts/hand_process.py page.png out_name "#1B1A18" "#EFEAE0"

Writes docs/hand/<out_name>-light.png and docs/hand/<out_name>-dark.png. Only these
finished images are committed. The style profile and any photos used to build it stay private.
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def process(src: str, name: str, light_ink: str, dark_ink: str, scale: float = 0.62) -> None:
    img = Image.open(src).convert("L")
    # alpha from darkness, so thin strokes keep their softness
    alpha = img.point(lambda v: max(0, min(255, int((235 - v) * 255 / 235 * 1.15))))
    bbox = alpha.point(lambda v: 255 if v > 40 else 0).getbbox()
    pad = 10
    box = (max(bbox[0] - pad, 0), max(bbox[1] - pad, 0), min(bbox[2] + pad, img.width), min(bbox[3] + pad, img.height))
    alpha = alpha.crop(box)
    alpha = alpha.resize((int(alpha.width * scale), int(alpha.height * scale)), Image.LANCZOS)
    out = ROOT / "docs" / "hand"
    out.mkdir(parents=True, exist_ok=True)
    for suffix, colour in (("light", light_ink), ("dark", dark_ink)):
        rgb = tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5))
        layer = Image.new("RGBA", alpha.size, rgb + (0,))
        layer.putalpha(alpha)
        layer.save(out / f"{name}-{suffix}.png", optimize=True)
        print("wrote", out / f"{name}-{suffix}.png", layer.size)


if __name__ == "__main__":
    process(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
