import os
import time
import cloudinary
import cloudinary.uploader
import cloudinary.utils

def is_cloudinary_configured():
    """Checks if Cloudinary credentials are set in environment variables."""
    cloud_name = os.environ.get('CLOUDINARY_CLOUD_NAME', '').strip()
    api_key = os.environ.get('CLOUDINARY_API_KEY', '').strip()
    api_secret = os.environ.get('CLOUDINARY_API_SECRET', '').strip()
    return bool(cloud_name and api_key and api_secret)


def configure_cloudinary():
    """Configures Cloudinary SDK if credentials exist."""
    if is_cloudinary_configured():
        cloudinary.config(
            cloud_name=os.environ.get('CLOUDINARY_CLOUD_NAME', '').strip(),
            api_key=os.environ.get('CLOUDINARY_API_KEY', '').strip(),
            api_secret=os.environ.get('CLOUDINARY_API_SECRET', '').strip(),
            secure=True
        )


def upload_video_to_cloudinary(file_obj, folder="aiec/video_testimonials"):
    """
    Uploads a video file object to Cloudinary.
    Returns dict with video_url, thumbnail_url, and public_id.
    Raises ValueError if Cloudinary is not configured.
    """
    if not is_cloudinary_configured():
        raise ValueError("Video storage is not configured. Please set CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, and CLOUDINARY_API_SECRET in backend/.env.")

    configure_cloudinary()

    response = cloudinary.uploader.upload_large(
        file_obj,
        resource_type="video",
        folder=folder
    )

    video_url = response.get('secure_url') or response.get('url')
    public_id = response.get('public_id', '')

    # Derive image poster/thumbnail URL from Cloudinary video asset URL
    if video_url and '.' in video_url:
        thumbnail_url = video_url.rsplit('.', 1)[0] + '.jpg'
    else:
        thumbnail_url = video_url

    return {
        'video_url': video_url,
        'thumbnail_url': thumbnail_url,
        'public_id': public_id
    }


def delete_video_from_cloudinary(public_id):
    """
    Deletes a video asset from Cloudinary using public_id.
    """
    if not is_cloudinary_configured() or not public_id:
        return False

    configure_cloudinary()
    try:
        response = cloudinary.uploader.destroy(public_id, resource_type="video")
        return response.get('result') in ['ok', 'not found']
    except Exception as e:
        print(f"Cloudinary deletion error: {e}")
        return False


def upload_document_to_cloudinary(file_obj, folder="aiec/student_documents"):
    """
    Uploads a student document (PDF, JPG, PNG) to Cloudinary.
    Returns private storage metadata only; provider delivery URLs are never exposed.
    Raises ValueError if Cloudinary is not configured.
    """
    if not is_cloudinary_configured():
        raise ValueError("Document storage is not configured. Please set CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, and CLOUDINARY_API_SECRET in backend/.env.")

    configure_cloudinary()

    # Student documents must never use Cloudinary's default public delivery type.
    # PDF, JPG and PNG are uploaded as image assets; PDFs are supported by
    # Cloudinary's image resource type.
    response = cloudinary.uploader.upload(
        file_obj,
        resource_type="image",
        type="authenticated",
        folder=folder,
        unique_filename=True,
        overwrite=False,
    )

    public_id = response.get('public_id', '')

    return {
        'public_id': public_id,
        'storage_type': 'authenticated',
    }


def generate_private_document_download_url(public_id, file_name, expires_in_seconds=300):
    """
    Generate a short-lived signed download URL for an authenticated document.

    This function must only be called after application-level authorization.
    The API secret stays server-side; callers receive a five-minute bearer URL.
    """
    if not is_cloudinary_configured():
        raise ValueError("Private document storage is not configured.")
    if not public_id or not file_name:
        raise ValueError("Private document metadata is incomplete.")
    try:
        expires_in_seconds = int(expires_in_seconds)
    except (TypeError, ValueError):
        raise ValueError("Download expiry must be an integer between 60 and 300 seconds.")
    if not 60 <= expires_in_seconds <= 300:
        raise ValueError("Download expiry must be between 60 and 300 seconds.")

    extension = os.path.splitext(file_name)[1].lower().lstrip(".")
    if extension not in {"pdf", "jpg", "jpeg", "png"}:
        raise ValueError("Unsupported private document format.")

    configure_cloudinary()
    return cloudinary.utils.private_download_url(
        public_id,
        extension,
        resource_type="image",
        type="authenticated",
        expires_at=int(time.time()) + int(expires_in_seconds),
        attachment=True,
        secure=True,
    )


def delete_document_from_cloudinary(public_id, storage_type="legacy_public"):
    """
    Delete a document asset using the delivery type it was uploaded with.
    Legacy assets may be image or raw; authenticated assets are image assets.
    """
    if not is_cloudinary_configured() or not public_id:
        return False

    configure_cloudinary()
    delivery_type = "authenticated" if storage_type == "authenticated" else "upload"
    try:
        res = cloudinary.uploader.destroy(
            public_id,
            resource_type="image",
            type=delivery_type,
            invalidate=True,
        )
        if res.get('result') == 'not found' and storage_type != "authenticated":
            res = cloudinary.uploader.destroy(
                public_id,
                resource_type="raw",
                type="upload",
                invalidate=True,
            )
        return res.get('result') in ['ok', 'not found']
    except Exception as e:
        print(f"Cloudinary document deletion error: {e}")
        return False

