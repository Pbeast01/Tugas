from flask import Flask, render_template, request, redirect, url_for, session
import pymysql

app = Flask(__name__)
app.secret_key = '!@#$'

# Konfigurasi database
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'flaskmysql',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

def get_db_connection():
    """Membuat koneksi ke database"""
    return pymysql.connect(**db_config)

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST' and 'inpEmail' in request.form and 'inpPass' in request.form:
        email = request.form['inpEmail']
        password = request.form['inpPass']
        
        try:
            connection = get_db_connection()
            cursor = connection.cursor()
            cursor.execute("SELECT * FROM users WHERE email = %s and password = %s", (email, password))
            user = cursor.fetchone()
            cursor.close()
            connection.close()
            
            if user:
                session['is_logged_in'] = True
                session['username'] = user['username']  # Sesuaikan nama kolom
                return redirect(url_for('home'))
            else:
                return render_template('login.html')
        except pymysql.Error as e:
            print(f"Database error: {e}")
            return render_template('login.html')
    
    return render_template('login.html')

@app.route('/home')
def home():
    if 'is_logged_in' in session:
        try:
            connection = get_db_connection()
            cursor = connection.cursor()
            cursor.execute("SELECT * FROM users")
            data = cursor.fetchall()
            cursor.close()
            connection.close()
            
            return render_template('home.html', users=data)
        except pymysql.Error as e:
            print(f"Database error: {e}")
            return redirect(url_for('login'))
    else:
        return redirect(url_for('login'))

@app.route('/logout')
def logout():
    session.pop('is_logged_in', None)
    session.pop('username', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)