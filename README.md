# Bulk Logo Replacer

This Gradio app processes a batch of photos and overlays a branded logo on each image. You can position the logo in any corner, adjust its size, and wrap it with an optional rounded background box before downloading all processed results as a zip file.

## Features
- Upload multiple input photos and a single reference logo.
- Place the logo in any corner with custom margins.
- Scale the logo anywhere between 5% and 100% of the photo width.
- Optionally draw a white or translucent black rounded box behind the logo.
- Preview all outputs in-app and download them as a timestamped zip archive.

## Requirements
- Python 3.9+
- Dependencies listed in `requirements.txt` (install with `pip install -r requirements.txt`).

## Usage
1. Launch the interface:
   ```bash
   python logo_replacer_app.py
   ```
2. Upload one or more photos on the left side of the UI.
3. Upload the logo (PNG with transparency works best) on the right side.
4. Adjust the controls:
   - **Position**: choose the corner where the logo should appear.
   - **Scale relative to width**: set the logo size from `0.05` to `1.0` of the photo width.
   - **Margin in pixels**: offset the logo from the image edges.
   - **Padding box** and **Padding inside box**: draw and size the optional background box.
   - **Corner radius relative**: round the padding box corners.
5. Click **Run** to process the batch. A preview gallery appears, and a downloadable zip is generated.

Processed files are stored in-memory and written to a temporary directory for downloading through the Gradio interface.
