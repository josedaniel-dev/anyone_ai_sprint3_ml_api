# app/utils.py
import hashlib
import os
from fastapi import UploadFile

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}

def allowed_file(filename: str) -> bool:
    if not filename or "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[-1].lower()
    return ext in ALLOWED_EXTENSIONS

async def get_file_hash(file: UploadFile) -> str:
    """
    Devuelve '<md5><extension>' calculado sobre el contenido del archivo.
    - Lee los bytes desde UploadFile
    - Calcula MD5 (no SHA256)
    - Restaura el puntero del archivo para no romper lecturas posteriores
    - Preserva la extensión original en minúsculas
    """
    # leer contenido
    content = await file.read()

    # md5 del contenido
    digest = hashlib.md5(content).hexdigest()

    # restaurar puntero para usos posteriores
    try:
        if hasattr(file, "file") and hasattr(file.file, "seek"):
            file.file.seek(0)
    except Exception:
        pass

    # tomar extensión original
    ext = os.path.splitext(getattr(file, "filename", "") or "")[1].lower()
    return f"{digest}{ext}"
