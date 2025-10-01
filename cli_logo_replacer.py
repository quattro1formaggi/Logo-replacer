
# Simple CLI batch processor that mirrors the Gradio logic.
from PIL import Image, ImageDraw, ImageOps
import os, sys, glob

def replace_logo_pil(base, logo, position="top_right", scale=0.18, margin=30, pad_bg="white", pad_px=18, corner_radius=0.12):
    base = ImageOps.exif_transpose(base.convert("RGBA"))
    logo = ImageOps.exif_transpose(logo.convert("RGBA"))
    target_w = max(1, int(base.width * float(scale)))
    aspect = logo.height / logo.width if logo.width else 1
    logo_resized = logo.resize((target_w, max(1, int(target_w * aspect))), Image.Resampling.LANCZOS)
    if pad_bg is not None:
        w, h = logo_resized.size
        box_w, box_h = w + 2*pad_px, h + 2*pad_px
        box = Image.new("RGBA", (box_w, box_h), (0,0,0,0))
        mask = Image.new("L", (box_w, box_h), 0)
        mdraw = ImageDraw.Draw(mask)
        radius = int(min(box_w, box_h) * float(corner_radius))
        mdraw.rounded_rectangle([0,0,box_w,box_h], radius=radius, fill=255)
        bg_color = (255,255,255,255) if pad_bg == "white" else (0,0,0,180)
        bg_layer = Image.new("RGBA", (box_w, box_h), bg_color)
        box = Image.composite(bg_layer, box, mask)
        box.paste(logo_resized, (pad_px, pad_px), logo_resized)
        logo_final = box
    else:
        logo_final = logo_resized
    lw, lh = logo_final.size
    if position == "top_left":
        x, y = margin, margin
    elif position == "top_right":
        x, y = base.width - lw - margin, margin
    elif position == "bottom_left":
        x, y = margin, base.height - lh - margin
    else:
        x, y = base.width - lw - margin, base.height - lh - margin
    canvas = base.copy()
    canvas.alpha_composite(logo_final, dest=(x, y))
    return canvas

def main(in_dir, logo_path, out_dir, position="top_right", scale=0.18, margin=30, pad="white", pad_px=18):
    os.makedirs(out_dir, exist_ok=True)
    logo = Image.open(logo_path).convert("RGBA")
    for path in glob.glob(os.path.join(in_dir, "*")):
        try:
            base = Image.open(path)
        except Exception:
            continue
        out = replace_logo_pil(base, logo, position=position, scale=float(scale), margin=int(margin), pad_bg=(None if pad=="none" else pad), pad_px=int(pad_px))
        stem = os.path.splitext(os.path.basename(path))[0]
        out.save(os.path.join(out_dir, f"{stem}_with_logo.png"))

if __name__ == "__main__":
    # Example usage:
    # python cli_logo_replacer.py /path/to/photos /path/to/logo.png out_dir top_right 0.18 30 white 18
    args = sys.argv[1:]
    if len(args) < 3:
        print("Usage: python cli_logo_replacer.py IN_DIR LOGO_PATH OUT_DIR [position] [scale] [margin] [pad white|black|none] [pad_px]")
        sys.exit(1)
    main(*args)
