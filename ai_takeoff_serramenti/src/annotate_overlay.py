import argparse, json, os
from PIL import Image, ImageDraw, ImageFont

def annotate(image_path, json_path, out_path="overlay.png"):
    img = Image.open(image_path).convert("RGB")
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.load_default()
    except Exception:
        font = None

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    for obj in data.get("objects", []):
        if obj.get("class") not in ("window", "door"):
            continue
        b = obj["bbox_px"]
        x0, y0 = b["x"], b["y"]
        x1, y1 = x0 + b["w"], y0 + b["h"]
        draw.rectangle((x0, y0, x1, y1), outline=(0,0,0), width=3)
        label = f'{obj.get("id","")} {obj.get("class","")}'.strip()
        if obj.get("label_text"):
            label += f" {obj['label_text']}"
        draw.text((x0, max(0, y0-14)), label, fill=(0,0,0), font=font)

    img.save(out_path)
    print(out_path)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("json_in")
    ap.add_argument("--out", default="overlay.png")
    args = ap.parse_args()
    annotate(args.image, args.json_in, args.out)
