FROM python:3.12-slim

WORKDIR /app
COPY app/main.py app/index.html .
USER 10001:10001

EXPOSE 8000
CMD ["python", "-u", "main.py"]
