import argparse, json, os, math
from PIL import Image

# Ultralytics YOLO (pip install ultralytics)
try:
    from ultralytics import YOLO
except Exception as e:
    YOLO = None

CLASSES_FALLBACK = {0:"door", 1:"window"}  # se il modello non ha nomi, usiamo mapping semplice

def run_detection(image_path, weights, conf=0.3, imgsz=1536):
    if YOLO is None:
        raise RuntimeError("Ultralytics YOLO non disponibile. Installa i requisiti.")
    model = YOLO(weights)
    res = model.predict(image_path, conf=conf, imgsz=imgsz, verbose=False)
    results = res[0]
    names = results.names if hasattr(results, "names") else CLASSES_FALLBACK

    # Image size
    with Image.open(image_path) as im:
        W, H = im.size

    objects = []
    for i, box in enumerate(results.boxes):
        cls_id = int(box.cls[0].item())
        conf_v = float(box.conf[0].item())
        name = names.get(cls_id, f"class_{cls_id}")
        x1, y1, x2, y2 = box.xyxy[0].tolist()
        w = max(1, int(x2 - x1))
        h = max(1, int(y2 - y1))
        objects.append({
            "id": f"{name[:1].upper()}-{i+1:02d}",
            "class": name,
            "confidence": round(conf_v, 3),
            "bbox_px": {"x": int(x1), "y": int(y1), "w": w, "h": h},
            "rotation_deg": 0,
            "label_text": "",
            "page": 1
        })
    return {"plan_id": os.path.splitext(os.path.basename(image_path))[0],
            "scale": {"type": "unknown"},
            "image_px": {"width": W, "height": H},
            "objects": objects,
            "scale_bar": {"present": False}}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--weights", required=True, help="Percorso pesi YOLO (es. models/floorplan_yolov8.pt)")
    ap.add_argument("--conf", type=float, default=0.3)
    ap.add_argument("--imgsz", type=int, default=1536)
    ap.add_argument("--out", default="detections.json")
    args = ap.parse_args()
    data = run_detection(args.image, args.weights, args.conf, args.imgsz)
    with open(args.out,"w",encoding="utf-8") as f:
        json.dump(data,f,ensure_ascii=False,indent=2)
    print(f"Salvato: {args.out}")
