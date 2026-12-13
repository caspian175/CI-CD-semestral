# Imagen para desplegar la app en staging y poder escanearla con ZAP.
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN python init_db.py

# APP_MODE se puede sobrescribir al correr: -e APP_MODE=seguro
ENV APP_MODE=vuln
EXPOSE 5000
CMD ["python", "app.py"]
