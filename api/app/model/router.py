import os
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app import db
from app import settings as config
from app import utils
from app.auth.jwt import get_current_user
from app.model.schema import PredictResponse
from app.model.services import model_predict

router = APIRouter(tags=["Model"], prefix="/model")

@router.post("/predict", response_model=PredictResponse)
async def predict(
    file: UploadFile = File(...),
    current_user=Depends(get_current_user),
    session: Session = Depends(db.get_db),
):
    # 1. Validate file

    if not file or not utils.allowed_file(file.filename):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File type is not supported.",
        )

    # 2) Leer contenido y obtener hash (ahora async y sobre UploadFile)
    contents = await file.read()
    file_hash_name = await utils.get_file_hash(file)  # puede venir "hash.ext" (o el mock "fakehash123")
    hash_only, _ = os.path.splitext(file_hash_name)
    image_file_name = hash_only

    save_dir = getattr(config, "UPLOAD_FOLDER", "/tmp")
    os.makedirs(save_dir, exist_ok=True)

    # Guardamos como PNG para el servicio, manteniendo el comportamiento previo
    save_path = os.path.join(save_dir, f"{hash_only}.png")
    if not os.path.exists(save_path):
        with open(save_path, "wb") as f:
            f.write(contents)

    # 3. Call model service
    try:
        prediction, score = await model_predict(save_path)
        return PredictResponse(
            success=True,
            prediction=prediction,
            score=score,
            image_file_name=image_file_name,  # 👈 str hash esperado por el test
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(e)}",
        )
