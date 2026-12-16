import os
from unittest.mock import patch

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "aiec.settings")

import django
django.setup()

from django.test import SimpleTestCase

from api import cloudinary_service


class CloudinaryPrivateDocumentServiceTests(SimpleTestCase):
    @patch("api.cloudinary_service.configure_cloudinary")
    @patch("api.cloudinary_service.is_cloudinary_configured", return_value=True)
    @patch("api.cloudinary_service.cloudinary.uploader.upload")
    def test_upload_uses_authenticated_image_delivery_and_returns_no_url(
        self, upload, configured, configure
    ):
        upload.return_value = {
            "public_id": "aiec/student_documents/passport-123",
            "secure_url": "https://res.cloudinary.com/example/image/upload/passport.pdf",
        }

        result = cloudinary_service.upload_document_to_cloudinary(object())

        self.assertEqual(
            result,
            {
                "public_id": "aiec/student_documents/passport-123",
                "storage_type": "authenticated",
            },
        )
        upload.assert_called_once()
        self.assertEqual(upload.call_args.kwargs["resource_type"], "image")
        self.assertEqual(upload.call_args.kwargs["type"], "authenticated")
        self.assertFalse(upload.call_args.kwargs["overwrite"])
        self.assertTrue(upload.call_args.kwargs["unique_filename"])
        configure.assert_called_once_with()

    @patch("api.cloudinary_service.configure_cloudinary")
    @patch("api.cloudinary_service.is_cloudinary_configured", return_value=True)
    @patch("api.cloudinary_service.cloudinary.utils.private_download_url")
    def test_signed_download_is_authenticated_and_expiring(
        self, private_download_url, configured, configure
    ):
        private_download_url.return_value = "https://download.example.test/signed"

        result = cloudinary_service.generate_private_document_download_url(
            "aiec/student_documents/passport-123",
            "passport.pdf",
            expires_in_seconds=300,
        )

        self.assertEqual(result, "https://download.example.test/signed")
        args = private_download_url.call_args
        self.assertEqual(args.args[0], "aiec/student_documents/passport-123")
        self.assertEqual(args.args[1], "pdf")
        self.assertEqual(args.kwargs["resource_type"], "image")
        self.assertEqual(args.kwargs["type"], "authenticated")
        self.assertEqual(args.kwargs["expires_at"], int(__import__("time").time()) + 300)
        self.assertTrue(args.kwargs["attachment"])
        self.assertTrue(args.kwargs["secure"])
        configure.assert_called_once_with()

    @patch("api.cloudinary_service.is_cloudinary_configured", return_value=False)
    def test_upload_fails_closed_when_cloudinary_is_not_configured(self, configured):
        with self.assertRaisesRegex(ValueError, "Document storage is not configured"):
            cloudinary_service.upload_document_to_cloudinary(object())

    @patch("api.cloudinary_service.is_cloudinary_configured", return_value=True)
    def test_signed_download_rejects_unsupported_file_extension(self, configured):
        with self.assertRaisesRegex(ValueError, "Unsupported private document format"):
            cloudinary_service.generate_private_document_download_url(
                "aiec/student_documents/file-123",
                "document.exe",
            )

    @patch("api.cloudinary_service.is_cloudinary_configured", return_value=True)
    def test_signed_download_rejects_missing_metadata(self, configured):
        with self.assertRaisesRegex(ValueError, "metadata is incomplete"):
            cloudinary_service.generate_private_document_download_url("", "passport.pdf")


    def test_signed_download_rejects_expiry_outside_safe_bounds(self):
        for expiry in (0, 59, 301, -1):
            with self.subTest(expiry=expiry):
                with self.assertRaisesRegex(ValueError, "between 60 and 300 seconds"):
                    cloudinary_service.generate_private_document_download_url(
                        "aiec/student_documents/passport-123",
                        "passport.pdf",
                        expires_in_seconds=expiry,
                    )
