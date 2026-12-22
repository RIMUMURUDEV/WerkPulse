FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt analyse.py vorlage.html ./
RUN pip install -r requirements.txt && python analyse.py
CMD ["python","-m","http.server","8000"]
