# PrismConvert

PrismConvert is a modern, 3D-inspired image converter website built with a
Python Flask backend and a custom HTML, CSS and JavaScript frontend.

## Features

- Drag-and-drop image uploading
- Conversion to `WEBP`, `JPG`, `PNG`, `BMP` and `TIFF`
- Optional resize controls with preserved aspect ratio
- JPG and WEBP quality adjustment
- 20 MB upload protection and validated image processing
- Instant download after conversion

## Run locally

Use Python 3.10 or newer.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## Verify

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
