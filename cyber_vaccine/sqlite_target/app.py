from flask import Flask, request
import sqlite3

'''
python3 app.py
http://localhost:5000/test?id=1
./vaccine.py "http://localhost:5000/test?id=1"
'''

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect("test.db")
    cursor = conn.cursor()

    cursor.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER, username TEXT, password TEXT)")
    cursor.execute("DELETE FROM users")

    cursor.execute("INSERT INTO users VALUES (1, 'admin', 'admin123')")
    cursor.execute("INSERT INTO users VALUES (2, 'guest', 'guest123')")

    conn.commit()
    conn.close()

@app.route("/test")
def test():
    user_input = request.args.get("id", "")

    conn = sqlite3.connect("test.db")
    cursor = conn.cursor()

    # ⚠️ vulnerable
    query = f"SELECT * FROM users WHERE id = '{user_input}'"

    try:
        result = cursor.execute(query).fetchall()
        return str(result)
    except Exception as e:
        return str(e)

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)