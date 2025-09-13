import json
from io import BytesIO
from PIL import Image, ImageDraw
import streamlit as st
from build_report import process
from utils_scale import scale_from_bar

st.set_page_config(page_title="Review Serramenti", layout="wide")
st.title("Review & Takeoff – Serramenti")

json_file = st.file_uploader("Carica JSON del takeoff", type=["json"])
img_file = st.file_uploader("Carica immagine planimetria (PNG/JPG)", type=["png","jpg","jpeg"])

mm_per_px = None
data = None
img = None

if json_file:
    data = json.load(json_file)

if img_file:
    img = Image.open(img_file).convert("RGB")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Scala")
    if data and data.get("scale_bar", {}).get("present"):
        px_len = data["scale_bar"]["pixel_length"]
        real_mm = data["scale_bar"]["real_length_mm"]
        st.write(f"Scala da barra: {real_mm} mm in {px_len} px")
        mm_per_px = scale_from_bar(px_len, real_mm)
    manual = st.checkbox("Imposta scala manualmente")
    if manual:
        real_len_mm = st.number_input("Lunghezza reale mm (quota nota)", min_value=1, value=1000)
        px_len_manual = st.number_input("Lunghezza in px tra due punti", min_value=1, value=100)
        mm_per_px = real_len_mm / px_len_manual
        if data:
            data["scale_bar"] = {"present": True, "pixel_length": 1.0, "real_length_mm": mm_per_px}

with col2:
    tol_group_mm = st.number_input("Tolleranza raggruppo (mm)", min_value=1, value=5, step=1)
    if st.button("Genera Excel"):
        if not data:
            st.error("Carica prima il JSON.")
        elif not (data.get("scale_bar", {}).get("present")):
            st.error("Imposta la scala (barra o manuale).")
        else:
            # salva JSON aggiornato e genera Excel
            tmp_json = BytesIO()
            json.dump(data, tmp_json, ensure_ascii=False)
            tmp_json.seek(0)
            st.download_button("Scarica JSON aggiornato", tmp_json, file_name="takeoff_updated.json")

            # salva su /mnt/data per process()
            with open("/mnt/data/_tmp.json","w",encoding="utf-8") as f:
                json.dump(data,f,ensure_ascii=False)
            try:
                process("/mnt/data/_tmp.json", excel_out="/mnt/data/report_serramenti.xlsx", tol_group_mm=tol_group_mm)
                st.success("Report generato.")
                st.download_button("Scarica Excel", open("/mnt/data/report_serramenti.xlsx","rb"), file_name="report_serramenti.xlsx")
            except Exception as e:
                st.error(str(e))

# Overlay (solo visual)
if img and data:
    st.subheader("Anteprima overlay")
    draw = img.copy()
    d = ImageDraw.Draw(draw)
    for obj in data.get("objects", []):
        if obj.get("class") not in ("window","door"):
            continue
        b = obj["bbox_px"]
        x0, y0 = b["x"], b["y"]
        x1, y1 = x0 + b["w"], y0 + b["h"]
        d.rectangle([x0, y0, x1, y1], outline=(0,0,0), width=3)
        label = f'{obj.get("id","")} {obj.get("label_text","")}'.strip()
        d.text((x0, max(0, y0-12)), label, fill=(0,0,0))
    st.image(draw, use_container_width=True)
