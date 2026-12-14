"""Almacenamiento de imágenes en Cloudinary (el disco de Render se borra en cada despliegue)."""

import os
import uuid
from urllib.parse import urlparse

import cloudinary
import cloudinary.uploader
import cloudinary.utils
from django.conf import settings
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible


def configurar_cloudinary():
    """Lee CLOUDINARY_URL con formato cloudinary://<api_key>:<api_secret>@<cloud_name>."""
    url = urlparse(settings.CLOUDINARY_URL)
    cloudinary.config(
        cloud_name=url.netloc.split("@")[-1],
        api_key=url.username,
        api_secret=url.password,
        secure=True,
    )


@deconstructible
class CloudinaryMediaStorage(Storage):
    """Sube los archivos a Cloudinary y guarda en la base de datos solo su identificador público."""

    def __init__(self):
        configurar_cloudinary()

    def _save(self, name, content):
        carpeta = os.path.dirname(name).replace("\\", "/")
        public_id = f"sigot/{carpeta}/{uuid.uuid4().hex}" if carpeta else f"sigot/{uuid.uuid4().hex}"
        if hasattr(content, "seek"):
            content.seek(0)
        resultado = cloudinary.uploader.upload(content, public_id=public_id, resource_type="image", overwrite=False)
        return resultado["public_id"]

    def url(self, name):
        url, _ = cloudinary.utils.cloudinary_url(name, secure=True, fetch_format="auto", quality="auto")
        return url

    def exists(self, name):
        return False

    def delete(self, name):
        if name:
            cloudinary.uploader.destroy(name, resource_type="image")

    def size(self, name):
        return 0

    def _open(self, name, mode="rb"):
        raise NotImplementedError("Las imágenes se sirven directamente desde Cloudinary.")
