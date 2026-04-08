import re
import json
import psycopg2

FILE_PATH = 'data.json'
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "mydb"
DB_USER = "user"
DB_PASSWORD = "password"

def load_and_clean_data(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        raw_data = f.read()
        
    json_string = re.sub(r':([a-zA-Z_]+)\s*=>', r'"\1":', raw_data)
    return json.loads(json_string)

def setup_database(conn):
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id NUMERIC(25, 0) PRIMARY KEY,
            title VARCHAR(255),
            author VARCHAR(255),
            genre VARCHAR(100),
            publisher VARCHAR(255),
            year INT,
            price VARCHAR(50)
        );
    """)
    conn.commit()
    cur.close()

def insert_books(conn, data):
    cur = conn.cursor()
    print("Starting data load into the database...")
    
    insert_query = """
        INSERT INTO books (id, title, author, genre, publisher, year, price)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (id) DO NOTHING;
    """
    
    for book in data:
        cur.execute(insert_query, (
            book['id'],
            book['title'],
            book['author'],
            book['genre'],
            book['publisher'],
            book['year'],
            book['price']
        ))

    conn.commit()
    print(f"Done! Successfully loaded {len(data)} books into the database.")
    cur.close()

def main():
    conn = None
    try:
        data = load_and_clean_data(FILE_PATH)
        
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        )
        
        setup_database(conn)
        insert_books(conn, data)

    except Exception as e:
        print(f"Database error: {e}")

    finally:
        if conn:
            conn.close()
            print("Database connection closed.")

if __name__ == "__main__":
    main()
