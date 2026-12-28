# The image has only what the service needs: Python, the locked packages and three things of this project.
FROM python:3.13-slim@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /srv/stockhouse

# The packages change less than the code, so their layer comes first and is reused.
COPY requirements/runtime.txt requirements/
RUN pip install --no-cache-dir --require-hashes --only-binary :all: -r requirements/runtime.txt

COPY alembic.ini ./
COPY migrations migrations
COPY app app

# A number and not a name, so that whoever runs the image can check that it is not root.
USER 10001:10001
EXPOSE 8000
# The brackets matter: the service receives the signal to stop, and not a shell in front of it.
# app/logs.py writes the line of each request. The one of uvicorn would repeat the whole address, with its values.
CMD ["python", "-m", "uvicorn", "--factory", "app.main:create_app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
