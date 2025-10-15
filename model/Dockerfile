FROM python:3.8.13 as base


# Append /home/app/.local/bin/ to PATH variable because
# gunicorn is installed there.
ENV PYTHONPATH=$PYTHONPATH:/app/

ADD requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

ENV PYTHONPATH=$PYTHONPATH:/app/

COPY ./ /app/

WORKDIR /app

FROM base as test
RUN ["pytest", "-v", "/app/tests"]

FROM base as build
ENTRYPOINT ["python3", "/app/ml_service.py"]

