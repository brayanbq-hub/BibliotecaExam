from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import mysql.connector
from datetime import date

app = Flask(__name__)
app.secret_key = 'lacrzdelsur2025'

def get_db():
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='',  # ← cambia esto
        database='library_db'
    )

# Crear tablas si no existen
def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255) NOT NULL
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(255) NOT NULL,
            available BOOLEAN DEFAULT TRUE
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS loans (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT,
            book_id INT,
            loan_date DATE,
            return_date DATE,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (book_id) REFERENCES books(id)
        )
    ''')
    conn.commit()
    cur.close()
    conn.close()

init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/stats')
def stats():
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM users")
        users = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM books")
        books = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM loans WHERE return_date IS NULL")
        loans = cur.fetchone()[0]
        cur.close()
        conn.close()
        
        # ESTA LÍNEA ES LA CLAVE → fuerza el header correcto
        return jsonify(users=users, books=books, loans_today=loans)
    except Exception as e:
        print("ERROR EN /stats:", e)
        return jsonify(users=0, books=0, loans_today=0)

@app.route('/borrow', methods=['GET', 'POST'])
def borrow():
    conn = get_db()
    cur = conn.cursor()
    if request.method == 'POST':
        user_id = request.form['user_id']
        book_id = request.form['book_id']
        cur.execute('SELECT available FROM books WHERE id = %s', (book_id,))
        if cur.fetchone()[0]:
            cur.execute('INSERT INTO loans (user_id, book_id, loan_date) VALUES (%s, %s, CURDATE())', (user_id, book_id))
            cur.execute('UPDATE books SET available = FALSE WHERE id = %s', (book_id,))
            conn.commit()
            flash('¡Préstamo registrado con éxito!', 'success')
        else:
            flash('El libro no está disponible.', 'error')
        cur.close()
        conn.close()
        return redirect(url_for('index'))

    cur.execute('SELECT id, title FROM books WHERE available = TRUE ORDER BY title')
    books = cur.fetchall()
    cur.execute('SELECT id, name FROM users ORDER BY name')
    users = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('borrow.html', books=books, users=users)

@app.route('/return', methods=['GET', 'POST'])
def return_book():
    conn = get_db()
    cur = conn.cursor()
    if request.method == 'POST':
        loan_id = request.form['loan_id']
        today = date.today()
        cur.execute('SELECT book_id FROM loans WHERE id = %s AND return_date IS NULL', (loan_id,))
        row = cur.fetchone()
        if row:
            cur.execute('UPDATE loans SET return_date = %s WHERE id = %s', (today, loan_id))
            cur.execute('UPDATE books SET available = TRUE WHERE id = %s', (row[0],))
            conn.commit()
            flash('¡Devolución registrada correctamente!', 'success')
        else:
            flash('Préstamo no encontrado o ya devuelto.')
        cur.close()
        conn.close()
        return redirect(url_for('index'))

    cur.execute('''
        SELECT l.id, u.name, b.title 
        FROM loans l 
        JOIN users u ON l.user_id = u.id 
        JOIN books b ON l.book_id = b.id 
        WHERE l.return_date IS NULL
        ORDER BY l.loan_date DESC
    ''')
    loans = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('return.html', loans=loans)

@app.route('/report', methods=['GET', 'POST'])
def report():
    selected_date = date.today()
    if request.method == 'POST':
        selected_date = request.form['date']
    conn = get_db()
    cur = conn.cursor()
    cur.execute('''
        SELECT u.name, b.title FROM loans l 
        JOIN users u ON l.user_id = u.id 
        JOIN books b ON l.book_id = b.id 
        WHERE l.loan_date = %s
    ''', (selected_date,))
    loans = cur.fetchall()
    cur.execute('''
        SELECT u.name, b.title FROM loans l 
        JOIN users u ON l.user_id = u.id 
        JOIN books b ON l.book_id = b.id 
        WHERE l.return_date = %s
    ''', (selected_date,))
    returns = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('report.html', date=selected_date, loans=loans, returns=returns)

@app.route('/books')
def books_list():
    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT id, title, available FROM books ORDER BY title')
    books = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('books_list.html', books=books)

if __name__ == '__main__':
    app.run(debug=True)