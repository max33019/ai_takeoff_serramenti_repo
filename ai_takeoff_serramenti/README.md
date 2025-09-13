# AI Takeoff Serramenti — Flusso Ibrido (Open Source + n8n)

Questo pacchetto contiene uno **scheletro pronto** per estrarre **quantità e dimensioni** di serramenti (porte/finestre) da **piante PDF**:
- **Rasterizza** il PDF in PNG
- **Rileva** porte/finestre con un modello YOLOv8 (open source)
- **OCR** per leggere etichette tipo `1200x1500`
- **Calibrazione scala** (barra o manuale)
- **Report** Excel con dettaglio e raggruppo
- **UI di revisione** (Streamlit)
- **Workflow n8n** di esempio

> Nota: il modello YOLO **non è incluso**; inserisci i pesi in `models/floorplan_yolov8.pt` (puoi usare o riaddestrare un modello libero da GitHub/Roboflow).

## Requisiti

- Python 3.10+
- Poppler (per `pdf2image`, su Windows installa: https://blog.alivate.com.au/poppler-windows/ e aggiungi `bin` al PATH; su Ubuntu: `sudo apt-get install -y poppler-utils`)
- Tesseract OCR (Windows: https://github.com/UB-Mannheim/tesseract/wiki; Ubuntu: `sudo apt-get install -y tesseract-ocr`)

## Installazione

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Metti i pesi del modello in:
```
models/floorplan_yolov8.pt
```

## Uso rapido (CLI)

1) **PDF → PNG**
```bash
python src/pdf_to_png.py input.pdf --outdir out_png --dpi 400
```

2) **Detection (porte/finestre) → JSON**
```bash
python src/detect_floorplan.py out_png/page_1.png --weights models/floorplan_yolov8.pt --out sample/detections.json
```

3) **OCR intorno ai bbox → arricchisci JSON con label**
```bash
python src/ocr_dims.py sample/detections.json out_png/page_1.png --out sample/takeoff_with_labels.json
```

4) **Report Excel**
- Se hai una barra di scala nel JSON (`scale_bar`), vai diretto:
```bash
python src/build_report.py sample/takeoff_with_labels.json --excel out/report_serramenti.xlsx --tol 5
```
- Se **non** hai barra di scala, apri la UI e imposta scala manuale.

5) **UI di revisione (Streamlit)**
```bash
streamlit run src/review_app.py
```
Carica immagine e JSON, imposta scala se serve, genera Excel e scaricalo.

## Workflow n8n incluso

Importa `n8n/workflow_takeoff_serramenti.json` in n8n: è un **template** con nodi placeholder (Webhook → PDF→PNG → Detection → OCR → Report → Upload → Notifica). Sostituisci i percorsi dei file e le credenziali (Google Drive/Sheets, WhatsApp Cloud API, ecc.).

## Note sul modello YOLO

- Questo repository non contiene pesi proprietari. Puoi usare modelli open source per floor plans (es. progetti GitHub/Roboflow) o addestrarne uno tuo con classi `window`, `door`.  
- Lo script `detect_floorplan.py` è generico e mappa gli ID classe in etichette leggendo dal modello.

## Struttura cartelle

```
ai_takeoff_serramenti/
  ├─ src/
  │   ├─ pdf_to_png.py
  │   ├─ detect_floorplan.py
  │   ├─ ocr_dims.py
  │   ├─ build_report.py
  │   ├─ utils_scale.py
  │   ├─ parse_label.py
  │   └─ review_app.py
  ├─ models/
  │   └─ (metti qui floorplan_yolov8.pt)
  ├─ n8n/
  │   └─ workflow_takeoff_serramenti.json
  ├─ sample/
  │   └─ takeoff_example.json
  └─ requirements.txt
```

Buon lavoro! 👷‍♂️🪟

## Esecuzione con Docker

```bash
# build
docker compose build
# run UI di revisione su http://localhost:8501
docker compose up
```

> In alternativa: `docker run -p 8501:8501 -v ${PWD}:/app ai-takeoff-serramenti`

### Operazioni CLI dentro al container

Apri una shell nel container:
```bash
docker exec -it ai-takeoff-serramenti bash
```

Esegui, ad esempio:
```bash
python src/pdf_to_png.py input.pdf --outdir out_png --dpi 400
python src/detect_floorplan.py out_png/page_1.png --weights models/floorplan_yolov8.pt --out sample/detections.json
python src/ocr_dims.py sample/detections.json out_png/page_1.png --out sample/takeoff_with_labels.json
python src/annotate_overlay.py out_png/page_1.png sample/takeoff_with_labels.json --out out_png/overlay.png
python src/build_report.py sample/takeoff_with_labels.json --excel out/report_serramenti.xlsx --tol 5
```

## Annotazione overlay

Lo script `src/annotate_overlay.py` genera un PNG con riquadri e label degli oggetti rilevati. Utile per verifiche e per allegare al report.  

## n8n – Avvio UI e Notifiche

Il template `n8n/workflow_takeoff_serramenti.json` ora include:
- generazione **overlay.png**
- upload su **Google Drive** (inserisci `GOOGLE_DRIVE_FOLDER_ID` e credenziali)
- append su **Google Sheets** (inserisci `YOUR_SHEET_ID` e credenziali)
- due notifiche **WhatsApp Cloud API**: una con **template** (serve approvazione Meta), una con **link diretto** alla UI Streamlit (sostituisci `YOUR_SERVER_IP` o usa un DNS)

> **Avvio UI Streamlit**: la UI gira come servizio Docker (porta 8501). n8n invia solo il link; se vuoi farla avviare “on demand”, puoi usare un orchestratore (es. Docker API o SSH) per lanciare `docker compose up -d` da un nodo n8n Execute Command su un host con permessi.


## Novità v4

- Nodo **Extract Plan ID**: calcola automaticamente `plan_id` dal nome del PDF caricato (es. `villa_maniago_P1.pdf` → `villa_maniago_P1`).
- Variabile d'ambiente **UI_LINK_BASE**: definisci in n8n l'URL base della UI Streamlit (es. `http://YOUR_SERVER_IP:8501`). Il workflow userà sempre questa per comporre il link inviato via WhatsApp.


## Variabili d'ambiente per n8n
Imposta in n8n (Settings → Variables) o a livello di processo/host:
- `UI_LINK_BASE` → es. `http://YOUR_SERVER_IP:8501`

Il nodo **Init Context (plan_id & paths)** legge `UI_LINK_BASE` e la usa per popolare il link alla UI.
Se non impostata, usa un fallback.

## Estrazione automatica del plan_id
Il nodo **Init Context (plan_id & paths)** estrae `plan_id` dal nome file PDF (senza estensione) e costruisce `workdir` e `pdf_path` di default.


## Test Webhook (upload binario PDF)
Esempio con `curl` (sostituisci `WEBHOOK_URL_TEST` ed eventuale `repo_root` sul server):

```bash
curl -X POST "WEBHOOK_URL_TEST"   -F "plan_pdf=@/percorso/al/tuo_file.pdf"   -F "repo_root=/path/ai_takeoff_serramenti"   -F "workdir=/tmp/CANTIERE_TEST"
```
Il Webhook riceve il file nel campo **plan_pdf** (binary). Il nodo **Init Context** deriva `plan_id` dal filename e imposta `pdf_path`, poi **Salva PDF su disco** scrive il file su `/tmp/uploaded/...`. Il flusso continua con `PDF → PNG`.
