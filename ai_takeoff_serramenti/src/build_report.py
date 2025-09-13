import json
import argparse
import pandas as pd
from parse_label import parse_LH
from utils_scale import scale_from_bar

def mm_from_bbox(bbox, mm_per_px):
    L_px = min(bbox["w"], bbox["h"])
    H_px = max(bbox["w"], bbox["h"])
    return round(L_px * mm_per_px), round(H_px * mm_per_px)

def reconcile(LH_bbox, LH_label, tol_ratio=0.05):
    if not LH_label:
        return LH_bbox, "bbox_scalata"
    (Lb, Hb) = LH_bbox
    (Ll, Hl) = LH_label
    ok_L = abs(Lb - Ll) <= tol_ratio * max(Lb, 1)
    ok_H = abs(Hb - Hl) <= tol_ratio * max(Hb, 1)
    if ok_L and ok_H:
        return (Ll, Hl), "label_ocr"
    else:
        L = round((Lb + Ll) / 2)
        H = round((Hb + Hl) / 2)
        return (L, H), "mista"

def process(json_path, excel_out="report_serramenti.xlsx", tol_group_mm=5):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if data.get("scale_bar", {}).get("present"):
        mm_per_px = scale_from_bar(
            data["scale_bar"]["pixel_length"],
            data["scale_bar"]["real_length_mm"]
        )
    else:
        raise ValueError("Scala sconosciuta: aggiungi scale_bar nel JSON oppure usa la UI per impostarla.")

    rows = []
    for obj in data.get("objects", []):
        if obj.get("class") not in ("window", "door"):
            continue
        bbox = obj["bbox_px"]
        Lb_mm, Hb_mm = mm_from_bbox(bbox, mm_per_px)
        LH_lbl = parse_LH(obj.get("label_text", ""))

        (L_mm, H_mm), fonte = reconcile((Lb_mm, Hb_mm), LH_lbl)

        rows.append({
            "plan_id": data.get("plan_id",""),
            "page": obj.get("page", 1),
            "id": obj.get("id",""),
            "classe": obj.get("class",""),
            "qta": 1,
            "L_mm": L_mm,
            "H_mm": H_mm,
            "L_m": round(L_mm/1000, 3),
            "H_m": round(H_mm/1000, 3),
            "area_m2": round((L_mm/1000)*(H_mm/1000), 3),
            "bbox_px_x": bbox["x"],
            "bbox_px_y": bbox["y"],
            "bbox_px_w": bbox["w"],
            "bbox_px_h": bbox["h"],
            "rot_deg": obj.get("rotation_deg", 0),
            "label_text": obj.get("label_text", ""),
            "fonte_misura": fonte,
            "note": ""
        })

    df = pd.DataFrame(rows)

    def round_tol(v, tol): 
        return int(tol * round(v / tol)) if tol > 0 else int(v)

    df["L_mm_grp"] = df["L_mm"].apply(lambda v: round_tol(v, tol_group_mm))
    df["H_mm_grp"] = df["H_mm"].apply(lambda v: round_tol(v, tol_group_mm))

    df_grp = (df
        .groupby(["plan_id","page","classe","L_mm_grp","H_mm_grp"], as_index=False)
        .agg(qta=("qta","sum"),
             L_media=("L_mm","mean"),
             H_media=("H_mm","mean"),
             area_tot_m2=("area_m2","sum"))
    )
    df_grp["L_media"] = df_grp["L_media"].round(0).astype(int)
    df_grp["H_media"] = df_grp["H_media"].round(0).astype(int)

    # Excel out
    import openpyxl  # ensure installed
    with pd.ExcelWriter(excel_out, engine="openpyxl") as xw:
        df.to_excel(xw, index=False, sheet_name="Dettaglio")
        df_grp.to_excel(xw, index=False, sheet_name="Raggruppo")
    return True

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("json_path")
    ap.add_argument("--excel", default="report_serramenti.xlsx")
    ap.add_argument("--tol", type=int, default=5)
    args = ap.parse_args()
    ok = process(args.json_path, excel_out=args.excel, tol_group_mm=args.tol)
    print("OK" if ok else "FAILED")
