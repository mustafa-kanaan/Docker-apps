import os
import time
import psycopg2
from flask import Flask

app = Flask(__name__)

def get_db_connection():
    return psycopg2.connect(
        host     = os.getenv("DB_HOST", "postgres"),
        port     = os.getenv("DB_PORT", "5432"),
        database = os.getenv("DB_NAME", "myappdb"),
        user     = os.getenv("DB_USER", "admin"),
        password = os.getenv("DB_PASSWORD", "secret")
    )

def init_db():
    """Create the visits table if it doesn't exist"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS visits (
            id SERIAL PRIMARY KEY,
            visited_at TIMESTAMP DEFAULT NOW()
        );
    """)
    conn.commit()
    cursor.close()
    conn.close()

@app.route("/")
def home():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Record this visit
    cursor.execute("INSERT INTO visits (visited_at) VALUES (NOW());")
    conn.commit()

    # Count total visits
    cursor.execute("SELECT COUNT(*) FROM visits;")
    count = cursor.fetchone()[0]

    cursor.close()
    conn.close()

    return f"""
    <h1>🐳 Flask + PostgreSQL</h1>
    <p>This page has been visited <b>{count}</b> time(s).</p>
    <p>DB Host: <b>{os.getenv('DB_HOST')}</b></p>
    """

@app.route("/health")
def health():
    try:
        conn = get_db_connection()
        conn.close()
        return {"status": "healthy", "database": "connected"}, 200
    except Exception as e:
        return {"status": "unhealthy", "database": str(e)}, 500

if __name__ == "__main__":
    # Wait for PostgreSQL to be ready, then initialize
    print("Waiting for database...")
    time.sleep(3)
    init_db()
    print("Database initialized!")
    app.run(host="0.0.0.0", port=5000)