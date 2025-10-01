
import gradio as gr
from PIL import Image, ImageDraw, ImageOps
import os, io, zipfile, datetime, tempfile

def replace_logo_pil(
    base: Image.Image,
    logo: Image.Image,
    position: str = "top_right",
    scale: float = 0.18,
    margin: int = 30,
    pad_bg: str = "white",
    pad_px: int = 18,
    corner_radius: float = 0.22
) -> Image.Image:
    base = ImageOps.exif_transpose(base.convert("RGBA"))
    logo = ImageOps.exif_transpose(logo.convert("RGBA"))
    target_w = max(1, int(base.width * float(scale)))
    aspect = logo.height / logo.width if logo.width else 1
    logo_resized = logo.resize((target_w, max(1, int(target_w * aspect))), Image.Resampling.LANCZOS)

    if pad_bg is not None:
        w, h = logo_resized.size
        box_w, box_h = w + 2*pad_px, h + 2*pad_px
        box = Image.new("RGBA", (box_w, box_h), (0,0,0,0))
        # rounded background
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
    elif position == "bottom_right":
        x, y = base.width - lw - margin, base.height - lh - margin
    else:
        x, y = base.width - lw - margin, margin

    canvas = base.copy()
    canvas.alpha_composite(logo_final, dest=(x, y))
    return canvas

def process_images(images, logo_file, position, scale, margin, pad, pad_px, corner_radius):
    if logo_file is None:
        raise gr.Error("Please upload the logo in the right-hand input.")
    # Read logo
    logo = Image.open(logo_file.name).convert("RGBA")
    out_images = []
    memory_zip = io.BytesIO()
    with zipfile.ZipFile(memory_zip, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for f in images:
            base = Image.open(f.name)
            out = replace_logo_pil(
                base, logo,
                position=position,
                scale=scale,
                margin=margin,
                pad_bg=("white" if pad == "White box" else ("black" if pad == "Black box" else None)),
                pad_px=pad_px,
                corner_radius=corner_radius
            )
            # Save PNG to preserve transparency flattening
            stem = os.path.splitext(os.path.basename(f.name))[0]
            out_name = f"{stem}_with_logo.png"
            buf = io.BytesIO()
            out.save(buf, format="PNG")
            buf.seek(0)
            zf.writestr(out_name, buf.getvalue())
            # For gallery preview
            out_images.append(out)
    memory_zip.seek(0)
    zip_name = f"processed_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
    zip_path = os.path.join(tempfile.gettempdir(), zip_name)
    if os.path.exists(zip_path):
        os.remove(zip_path)
    with open(zip_path, "wb") as zip_file:
        zip_file.write(memory_zip.getvalue())
    return out_images, zip_path

with gr.Blocks(title="Bulk Logo Replacer") as demo:
    gr.Markdown("# Bulk Logo Replacer")
    gr.Markdown("Upload many photos in the left widget, set a single stable logo on the right. Choose size, position, and padding. Download a zip with all outputs.")
    with gr.Row():
        with gr.Column():
            images = gr.File(label="Photos", file_count="multiple", file_types=["image"])
            position = gr.Radio(choices=["top_left","top_right","bottom_left","bottom_right"], value="top_right", label="Position")
            scale = gr.Slider(0.05, 1.0, value=0.18, step=0.01, label="Scale relative to width")
            margin = gr.Slider(0, 200, value=30, step=1, label="Margin in pixels")
            pad = gr.Radio(choices=["White box","Black box","No box"], value="White box", label="Padding box")
            pad_px = gr.Slider(0, 80, value=18, step=1, label="Padding inside box")
            corner_radius = gr.Slider(0.0, 0.5, value=0.12, step=0.01, label="Corner radius relative")
            run = gr.Button("Run")
        with gr.Column():
            logo = gr.File(label="Stable logo image", file_count="single", file_types=["image"])
            gallery = gr.Gallery(label="Preview", columns=2, height="auto")
            zip_out = gr.File(label="Download zip")
    run.click(fn=process_images, inputs=[images, logo, position, scale, margin, pad, pad_px, corner_radius], outputs=[gallery, zip_out])

if __name__ == "__main__":
    demo.launch()
