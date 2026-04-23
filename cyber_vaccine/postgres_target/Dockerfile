FROM python:3.11

WORKDIR /app

COPY app.py .

RUN pip install flask psycopg2-binary

EXPOSE 5001

CMD ["python", "app.py"]