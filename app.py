from __future__ import annotations

from io import BytesIO
from pathlib import Path

from flask import Flask, jsonify, render_template, request, send_file
from PIL import Image, ImageOps, UnidentifiedImageError
from werkzeug.utils import secure_filename


app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024
Image.MAX_IMAGE_PIXELS = 64_000_000

MAX_DIMENSION = 8000
FORMATS = {
    "png": {"pillow": "PNG", "mime": "image/png", "extension": "png"},
    "jpg": {"pillow": "JPEG", "mime": "image/jpeg", "extension": "jpg"},
    "webp": {"pillow": "WEBP", "mime": "image/webp", "extension": "webp"},
    "bmp": {"pillow": "BMP", "mime": "image/bmp", "extension": "bmp"},
    "tiff": {"pillow": "TIFF", "mime": "image/tiff", "extension": "tiff"},
}


@app.get("/")
def index() -> str:
    return render_template("index.html")


@app.post("/api/convert")
def convert_image():
    upload = request.files.get("image")
    output_format = request.form.get("format", "").lower()

    if not upload or not upload.filename:
        return _error("Please choose an image to convert.")
    if output_format not in FORMATS:
        return _error("Choose a supported output format.")

    try:
        source_bytes = upload.read()
        with Image.open(BytesIO(source_bytes)) as source:
            source.verify()
        with Image.open(BytesIO(source_bytes)) as source:
            image = ImageOps.exif_transpose(source)
            image.load()
            image = _resize_image(image)
            converted = _prepare_for_format(image, output_format)
            result = BytesIO()
            converted.save(result, format=FORMATS[output_format]["pillow"], **_save_options(output_format))
    except (Image.DecompressionBombError, UnidentifiedImageError, OSError, ValueError):
        return _error("The uploaded file is not a valid or supported image.")

    result.seek(0)
    original_name = Path(secure_filename(upload.filename)).stem or "converted-image"
    download_name = f"{original_name}.{FORMATS[output_format]['extension']}"
    return send_file(
        result,
        mimetype=FORMATS[output_format]["mime"],
        as_attachment=True,
        download_name=download_name,
    )


def _resize_image(image: Image.Image) -> Image.Image:
    width = _parse_dimension(request.form.get("width"))
    height = _parse_dimension(request.form.get("height"))

    if not width and not height:
        return image.copy()

    original_width, original_height = image.size
    keep_aspect = request.form.get("keep_aspect") == "true"

    if keep_aspect:
        target_width = width or round(original_width * (height / original_height))
        target_height = height or round(original_height * (width / original_width))
        resized = image.copy()
        resized.thumbnail((target_width, target_height), Image.Resampling.LANCZOS)
        return resized

    target_width = width or original_width
    target_height = height or original_height
    return image.resize((target_width, target_height), Image.Resampling.LANCZOS)


def _parse_dimension(value: str | None) -> int | None:
    if not value:
        return None
    parsed = int(value)
    if parsed < 1 or parsed > MAX_DIMENSION:
        raise ValueError("Invalid image dimension")
    return parsed


def _prepare_for_format(image: Image.Image, output_format: str) -> Image.Image:
    if output_format == "jpg":
        if image.mode in ("RGBA", "LA") or "transparency" in image.info:
            rgba = image.convert("RGBA")
            background = Image.new("RGB", rgba.size, "white")
            background.paste(rgba, mask=rgba.getchannel("A"))
            return background
        return image.convert("RGB")
    if output_format == "bmp":
        return image.convert("RGB")
    return image


def _save_options(output_format: str) -> dict[str, object]:
    quality = request.form.get("quality", "90")
    try:
        quality_value = min(max(int(quality), 20), 100)
    except ValueError:
        quality_value = 90

    if output_format in {"jpg", "webp"}:
        return {"quality": quality_value, "optimize": True}
    if output_format == "png":
        return {"optimize": True}
    return {}


def _error(message: str, status: int = 400):
    return jsonify({"error": message}), status


@app.errorhandler(413)
def too_large(_error_response):
    return _error("Your image is larger than the 20 MB upload limit.", 413)


if __name__ == "__main__":
    app.run(debug=True)
