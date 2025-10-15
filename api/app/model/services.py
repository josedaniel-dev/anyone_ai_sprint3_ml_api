import json
import time
from uuid import uuid4

import redis

from .. import settings

# Conexión a Redis
db = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    db=0,
    decode_responses=False  # mantener bytes crudos; luego decodificamos
)

def model_predict(image_name: str):
    """
    Envía un trabajo de predicción a la cola de Redis y espera el resultado.
    DEVUELVE una tupla (prediction: str, score: float).
    """
    print(f"Processing image {image_name}...")

    prediction = None
    score = None

    # 1) ID único para el job
    job_id = str(uuid4())

    # 2) Datos del job
    job_data = {
        "id": job_id,
        "image_name": image_name,
    }

    # 3) Enviar a la cola de Redis
    db.lpush(settings.REDIS_QUEUE, json.dumps(job_data))

    # 4) Esperar resultado (el servicio de modelo guardará el resultado bajo job_id)
    while True:
        output = db.get(job_id)

        if output is not None:
            output = json.loads(output.decode("utf-8"))
            prediction = output["prediction"]
            score = output["score"]

            # limpiar la key
            db.delete(job_id)
            break

        time.sleep(settings.API_SLEEP)

    return prediction, score
