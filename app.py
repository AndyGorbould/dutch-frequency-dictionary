from flask import Flask, render_template, request, g
import sqlite3
import random

app = Flask(__name__)
DATABASE = 'dictionary.db'

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

@app.route('/')
def index():
    # specific_id = request.args.get('id')
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Get a random entry for "Word of the Moment"
    # Efficient random row selection for sqlite
    cursor.execute("SELECT * FROM entries ORDER BY RANDOM() LIMIT 1")
    random_entry = cursor.fetchone()
    
    return render_template('index.html', random_entry=random_entry)

@app.route('/search')
def search():
    query = request.args.get('q', '').strip()
    results = []
    
    if query:
        conn = get_db()
        cursor = conn.cursor()
        # Search in dutch_word or english_word
        # Using simple LIKE for now, could be improved with FTS later if needed
        sql = """
            SELECT * FROM entries 
            WHERE dutch_word LIKE ? OR english_word LIKE ? OR category LIKE ?
            ORDER BY rank ASC
            LIMIT 50
        """
        wildcard_query = f"%{query}%"
        cursor.execute(sql, (wildcard_query, wildcard_query, wildcard_query))
        results = cursor.fetchall()
        
    return render_template('index.html', results=results, query=query)

@app.route('/sql', methods=['GET', 'POST'])
def sql_interface():
    query = ""
    results = []
    columns = []
    error = None

    if request.method == 'POST':
        query = request.form.get('query', '').strip()
        if query:
            try:
                conn = get_db()
                cursor = conn.cursor()
                
                # Ensure queries table exists
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS queries (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        query_text TEXT NOT NULL,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Log the query
                cursor.execute("INSERT INTO queries (query_text) VALUES (?)", (query,))
                conn.commit()
                
                # Execute the actual query
                cursor.execute(query)
                
                if cursor.description:
                    columns = [description[0] for description in cursor.description]
                    results = cursor.fetchall()
                    # If it's a modification query, commit it
                    if query.upper().startswith(('INSERT', 'UPDATE', 'DELETE', 'CREATE', 'DROP', 'ALTER')):
                        conn.commit()
                else:
                    # For queries that don't return rows (like updates/inserts executed without returning)
                    conn.commit()
            except sqlite3.Error as e:
                error = str(e)
            except Exception as e:
                error = f"An unexpected error occurred: {str(e)}"

    return render_template('sql.html', query=query, results=results, columns=columns, error=error)

if __name__ == '__main__':
    app.run(debug=True, port=8080)
