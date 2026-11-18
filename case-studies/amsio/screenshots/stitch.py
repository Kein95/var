import json, sys
from pathlib import Path
from PIL import Image

TMP = Path(__file__).parent / "tmp"

def stitch(name, out):
    meta = json.loads((TMP / f"{name}.json").read_text())
    h, frame_h = meta["h"], meta["frameH"]
    canvas = Image.new("RGB", (meta["w"], h), (255, 255, 255))
    for i, fr in enumerate(meta["frames"]):
        img = Image.open(fr["file"]).convert("RGB")
        y = fr["y"]
        if fr.get("patch"):
            # Repair frame: captured so the occluded band sits below the fixed
            # navbar (viewport rows >= 64). Crop the navbar, paste at its slot.
            img = img.crop((0, 64, img.width, img.height))
            canvas.paste(img, (0, y))
            continue
        # On short pages the last frame starts above its grid slot; its top rows
        # overlap the previous frame and carry the fixed navbar/CTA baked in.
        # Drop the overlap: this frame covers from its grid slot onward.
        page_start = max(y, i * frame_h)
        vrow = page_start - y
        if vrow > 0:
            img = img.crop((0, vrow, img.width, img.height))
        canvas.paste(img, (0, page_start))
    out_path = Path(__file__).parent / out
    canvas.save(out_path, optimize=True)
    print(f"stitched {out} {canvas.size}")

if __name__ == "__main__":
    stitch(sys.argv[1], sys.argv[2])
