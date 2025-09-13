import argparse, os
from pdf2image import convert_from_path

def main(pdf_path, outdir="out_png", dpi=400):
    os.makedirs(outdir, exist_ok=True)
    pages = convert_from_path(pdf_path, dpi=dpi)
    paths = []
    for i, page in enumerate(pages, start=1):
        out = os.path.join(outdir, f"page_{i}.png")
        page.save(out, "PNG")
        paths.append(out)
    print("\n".join(paths))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--outdir", default="out_png")
    ap.add_argument("--dpi", type=int, default=400)
    args = ap.parse_args()
    main(args.pdf, args.outdir, args.dpi)
