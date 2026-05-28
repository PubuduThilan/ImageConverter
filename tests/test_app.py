import unittest
from io import BytesIO

from PIL import Image

from app import FORMATS, app


class ConverterTestCase(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_home_page_renders(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"PrismConvert", response.data)

    def test_converts_supported_output_formats(self):
        for output_format, properties in FORMATS.items():
            with self.subTest(output_format=output_format):
                response = self._convert(output_format)

                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.mimetype, properties["mime"])

    def test_resizes_transparent_image_when_exporting_jpg(self):
        response = self._convert("jpg", width="16", keep_aspect="true")

        self.assertEqual(response.status_code, 200)
        with Image.open(BytesIO(response.data)) as output:
            self.assertEqual(output.size, (16, 12))
            self.assertEqual(output.mode, "RGB")

    def test_rejects_invalid_input(self):
        response = self.client.post(
            "/api/convert",
            data={"image": (BytesIO(b"not an image"), "broken.png"), "format": "png"},
            content_type="multipart/form-data",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn(b"not a valid", response.data)

    def _convert(self, output_format, **options):
        image_bytes = BytesIO()
        Image.new("RGBA", (32, 24), (42, 130, 221, 112)).save(image_bytes, format="PNG")
        data = {
            "image": (BytesIO(image_bytes.getvalue()), "sample.png"),
            "format": output_format,
            "quality": "86",
            **options,
        }
        return self.client.post(
            "/api/convert",
            data=data,
            content_type="multipart/form-data",
        )


if __name__ == "__main__":
    unittest.main()
