FROM python:3.12-slim

WORKDIR /app

# netifaces 在 3.12 沒有 wheel，建立 stub 後再安裝
RUN pip install python-miio --no-deps && \
    python -c "import site; open(site.getsitepackages()[0]+'/netifaces.py','w').close()"

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
