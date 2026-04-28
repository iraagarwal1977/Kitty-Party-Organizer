from flask import Flask, render_template, request, redirect
import sqlite3
import random

app = Flask(__name__)

# DATABASE CONNECTION
def get_db():
    return sqlite3.connect('friends.db')


# CREATE TABLE (if not exists)
def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS friends (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        hosted INTEGER DEFAULT 0
    )
    """)
    
    conn.commit()
    conn.close()

init_db()


# HOME PAGE
@app.route('/')
def index():
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM friends")
    data = cursor.fetchall()
    
    conn.close()
    
    return render_template('index.html', friends=data, picked=None)


# ADD FRIEND
@app.route('/add', methods=['POST'])
def add():
    name = request.form['name']
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("INSERT INTO friends (name) VALUES (?)", (name,))
    
    conn.commit()
    conn.close()
    
    return redirect('/')


# UPDATE HOSTED STATUS
@app.route('/update', methods=['POST'])
def update():
    selected = request.form.getlist('hosted')
    
    conn = get_db()
    cursor = conn.cursor()
    
    # reset all
    cursor.execute("UPDATE friends SET hosted = 0")
    
    # mark selected
    for id in selected:
        cursor.execute("UPDATE friends SET hosted = 1 WHERE id = ?", (id,))
    
    conn.commit()
    conn.close()
    
    return redirect('/')


# DELETE PAGE (separate screen)
@app.route('/delete_page')
def delete_page():
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM friends")
    data = cursor.fetchall()
    
    conn.close()
    
    return render_template('delete.html', friends=data)


# DELETE FRIENDS
@app.route('/delete', methods=['POST'])
def delete():
    ids = request.form.getlist('delete')
    
    conn = get_db()
    cursor = conn.cursor()
    
    for id in ids:
        cursor.execute("DELETE FROM friends WHERE id = ?", (id,))
    
    conn.commit()
    conn.close()
    
    return redirect('/delete_page')


# PICK RANDOM HOST
@app.route('/pick')
def pick():
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, name FROM friends WHERE hosted = 0")
    data = cursor.fetchall()
    
    if not data:
        cursor.execute("SELECT * FROM friends")
        all_data = cursor.fetchall()
        conn.close()
        return render_template('index.html', friends=all_data, picked="Everyone has hosted!")

    choice = random.choice(data)

    # mark selected as hosted
    cursor.execute("UPDATE friends SET hosted = 1 WHERE id = ?", (choice[0],))
    
    conn.commit()
    
    cursor.execute("SELECT * FROM friends")
    all_data = cursor.fetchall()
    
    conn.close()
    
    return render_template('index.html', friends=all_data, picked=choice[1])


# RESET ALL HOSTED
@app.route('/reset')
def reset():
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("UPDATE friends SET hosted = 0")
    
    conn.commit()
    conn.close()
    
    return redirect('/')


# RUN APP
if __name__ == '__main__':
    app.run(debug=True)