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

if __name__ == '__main__':
    app.run(debug=True)
