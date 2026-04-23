from flask import Flask, request
import psycopg2
import time
import sys

app = Flask(__name__)

def get_db():
    # Reintentos con impresión de error real
    for i in range(10):
        try:
            conn = psycopg2.connect(
                host="postgres_db",
                database="mydb",
                user="postgres",
                password="postgres",
                connect_timeout=5
            )
            return conn
        except Exception as e:
            print(f"DEBUG: Intento {i+1} falló. Error: {e}", file=sys.stderr)
            time.sleep(2)
    raise Exception("Fallo total de conexión tras 10 intentos")

@app.route("/test")
def test():
    user_id = request.args.get("id")
    if not user_id: return "Falta ID", 400
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute(f"SELECT username FROM users WHERE id={user_id}")
        result = cur.fetchone()
        cur.close()
        conn.close()
        return f"User: {result[0]}" if result else "No user found"
    except Exception as e:
        return f"Error: {str(e)}", 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)