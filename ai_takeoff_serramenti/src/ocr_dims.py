import argparse, json
from PIL import Image
import pytesseract
import re

PAT = re.compile(r'(\d{2,4})\s*[xX×]\s*(\d{2,4})')

def get_neighborhood(img, bbox, margin=40):
    x, y, w, h = bbox["x"], bbox["y"], bbox["w"], bbox["h"]
    x0 = max(0, x - margin)
    y0 = max(0, y - margin)
    x1 = min(img.width, x + w + margin)
    y1 = min(img.height, y + h + margin)
    return img.crop((x0, y0, x1, y1))

def main(json_in, image_path, out_path):
    with open(json_in,"r",encoding="utf-8") as f:
        data = json.load(f)
    img = Image.open(image_path).convert("RGB")

    for obj in data.get("objects", []):
        if obj.get("class") not in ("window","door"):
            continue
        roi = get_neighborhood(img, obj["bbox_px"], margin=60)
        txt = pytesseract.image_to_string(roi, lang="eng")  # spesso quote numeriche vanno bene con eng
        # pulizia base
        txt = txt.replace("\n"," ").strip()
        m = PAT.search(txt.replace(" ", ""))
        if m:
            obj["label_text"] = f"{m.group(1)}x{m.group(2)}"

    with open(out_path,"w",encoding="utf-8") as f:
        json.dump(data,f,ensure_ascii=False,indent=2)
    print(f"Salvato: {out_path}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("json_in")
    ap.add_argument("image_path")
    ap.add_argument("--out", default="takeoff_with_labels.json")
    args = ap.parse_args()
    main(args.json_in, args.image_path, args.out)
