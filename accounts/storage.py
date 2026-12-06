import mimetypes
from io import BytesIO

from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible

MAX_IMAGE_SIZE = (512, 512)


def shrink_image(data):
    """Resize large pictures so the free database stays small. Non-images are returned unchanged."""
    try:
        from PIL import Image

        image = Image.open(BytesIO(data))
        image_format = image.format or "PNG"
        if image.width <= MAX_IMAGE_SIZE[0] and image.height <= MAX_IMAGE_SIZE[1]:
            return data
        image.thumbnail(MAX_IMAGE_SIZE)
        if image_format == "JPEG" and image.mode not in ("RGB", "L"):
            image = image.convert("RGB")
        out = BytesIO()
        image.save(out, format=image_format)
        return out.getvalue()
    except Exception:
        return data


@deconstructible
class DatabaseStorage(Storage):
    """Django file storage that saves uploads in the StoredFile table instead of on disk."""

    def _model(self):
        from .models import StoredFile

        return StoredFile

    def _open(self, name, mode="rb"):
        stored = self._model().objects.get(name=name)
        return ContentFile(bytes(stored.content), name=name)

    def _save(self, name, content):
        name = name.replace("\\", "/")
        content.seek(0)
        data = shrink_image(content.read())
        content_type = mimetypes.guess_type(name)[0] or "application/octet-stream"
        self._model().objects.update_or_create(
            name=name, defaults={"content": data, "content_type": content_type}
        )
        return name

    def exists(self, name):
        return self._model().objects.filter(name=name).exists()

    def delete(self, name):
        self._model().objects.filter(name=name).delete()

    def size(self, name):
        stored = self._model().objects.filter(name=name).first()
        return len(stored.content) if stored else 0

    def url(self, name):
        return "/media/" + name.replace("\\", "/")
