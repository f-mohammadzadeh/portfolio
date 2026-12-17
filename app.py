import sqlite3
from flask import Flask, render_template, request
from flask import Flask, render_template, request, redirect, url_for
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask (__name__)      #ساختن برنامه اصلی وب با فلسک 
app.secret_key = 'my_super_secret_key_123'  # کلید امضای کوکی‌ها (یک رشته دلخواه)
ADMIN_PASSWORD = '321Go'  # رمز عبور دلخواه خودتان را اینجا بگذارید

def init_db():
    conn = sqlite3.connect('portfolio.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            message TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')        #  تعریف آدرس صفحه اصلی سایت (Route)

def home():
    return render_template('index.html')

@app.route('/contact', methods=["POST"])  
def contact():
    user_name = request.form['name']
    user_email = request.form['email']
    user_message = request.form['message']

    conn = sqlite3.connect('portfolio.db')                # اتصال به دیتابیس و اجرای دستور INSERT در SQL
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO messages(name, email, message) 
        VALUES(?, ?, ?)''', (user_name, user_email, user_message))
    conn.commit()
    conn.close()

    return render_template('index.html', success_message="Thank you! Your message has been saved to the database.")


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        entered_password = request.form['password']
        if entered_password == ADMIN_PASSWORD:
            session['logged_in'] = True  # ثبت وضعیت ورود در سشن مرورگر
            return redirect(url_for('show_messages'))
        else:
            return render_template('login.html', error="Wrong password! Please try again.")
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('logged_in', None)  # پاک کردن سشن و خروج کاربر
    return redirect(url_for('home'))

@app.route('/messages')
def show_messages():
    # اگر کاربر لاگین نکرده باشد، هدایت می‌شود به صفحه لاگین
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    conn = sqlite3.connect('portfolio.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, name, email, message FROM messages ORDER BY id DESC')
    all_messages = cursor.fetchall()
    conn.close()
    return render_template('messages.html', messages=all_messages)

@app.route('/delete/<int:msg_id>', methods=['POST'])
def delete_message(msg_id):
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    conn = sqlite3.connect('portfolio.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM messages WHERE id = ?', (msg_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('show_messages'))


if __name__ == '__main__':
    app.run(debug=True)
