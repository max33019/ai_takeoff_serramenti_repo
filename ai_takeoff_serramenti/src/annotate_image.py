import argparse, json
from PIL import Image, ImageDraw

def annotate(json_path, img_path, out_path="annotated.png"):
    with open(json_path,"r",encoding="utf-8") as f:
        data = json.load(f)
    img = Image.open(img_path).convert("RGB")
    d = ImageDraw.Draw(img)
    for obj in data.get("objects", []):
        if obj.get("class") not in ("window","door"):
            continue
        b = obj["bbox_px"]
        x0, y0 = b["x"], b["y"]
        x1, y1 = x0 + b["w"], y0 + b["h"]
        d.rectangle([x0,y0,x1,y1], outline=(255,0,0), width=3)
        label = f"{obj.get('id','')} {obj.get('label_text','')}"
        d.text((x0, max(0,y0-12)), label, fill=(255,0,0))
    img.save(out_path)
    print(f"Annotazione salvata in {out_path}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("json")
    ap.add_argument("img")
    ap.add_argument("--out", default="annotated.png")
    args = ap.parse_args()
    annotate(args.json, args.img, args.out)
