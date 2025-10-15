import json
import os
import time

import numpy as np
import redis
import settings
from tensorflow.keras.applications import ResNet50
from tensorflow.keras.applications.resnet50 import decode_predictions, preprocess_input
from tensorflow.keras.preprocessing import image

# 1. Connect to Redis
db = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    db=0,
    decode_responses=False  # keep raw bytes for safety
)

# 2. Load ML model
# (weights='imagenet' will pull the pretrained ResNet50, unless assignment gave you custom weights)
model = ResNet50(weights="imagenet")


def predict(image_name: str):
    """
    Load image from disk and run ML model.
    Returns (class_name, pred_probability).
    """
    # Build path to the uploaded image
    image_path = os.path.join(settings.UPLOAD_FOLDER, image_name)

    # Load image
    img = image.load_img(image_path, target_size=(224, 224))
    x = image.img_to_array(img)
    x = np.expand_dims(x, axis=0)  # batch dimension
    x = preprocess_input(x)

    # Predict
    preds = model.predict(x)
    decoded = decode_predictions(preds, top=1)[0][0]

    # decoded is like: ('n02124075', 'Egyptian_cat', 0.9273)
    _, class_name, pred_probability = decoded
    pred_probability = round(float(pred_probability), 4)

    return class_name, pred_probability


def classify_process():
    """
    Loop forever, listen for jobs from Redis, process them with ML model,
    and push results back into Redis under the job_id key.
    """
    while True:
        # 1. Block until there’s a job in the queue
        job = db.brpop(settings.REDIS_QUEUE)

        if job:
            # brpop returns (queue_name, job_data)
            _, job_data = job
            job_data = json.loads(job_data.decode("utf-8"))

            job_id = job_data["id"]
            image_name = job_data["image_name"]

            print(f"[ML Service] Processing job {job_id} with image {image_name}")

            # 2. Run model
            class_name, score = predict(image_name)

            # 3. Prepare result
            output = {
                "prediction": class_name,
                "score": score,
            }

            # 4. Save result back to Redis under job_id
            db.set(job_id, json.dumps(output))

        time.sleep(settings.SERVER_SLEEP)


if __name__ == "__main__":
    # (opcional) pre-descargar pesos para evitar la espera
    try:
        from tensorflow.keras.applications.resnet50 import ResNet50
        ResNet50(weights="imagenet")
    except Exception as e:
        print(f"Warning preloading weights: {e}")

    print("Launching ML service...")
    classify_process()
