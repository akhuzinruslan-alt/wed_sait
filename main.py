from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import uuid
import os
import requests  # 1. Подключаем библиотеку для HTTP-запросов
from werkzeug.utils import secure_filename

app = Flask(__name__)
DB_PATH = 'portfolio.db'
UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/")
def home():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS portfolio (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uuid TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            bio TEXT,
            github TEXT,
            telegram TEXT,
            avatar TEXT,
            skills TEXT
        )
    ''')

    cursor.execute('SELECT * FROM portfolio')
    rows = cursor.fetchall()
    users = [dict(row) for row in rows]

    conn.close()
    return render_template('all_portfolios.html', users=users)


@app.route('/portfolio/<uuid>')
def view_portfolio(uuid):

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Ищем запись по uuid
    cursor.execute('SELECT * FROM portfolio WHERE uuid = ?', (uuid,))
    row = cursor.fetchone()
    conn.close()

    if row is None:
        return "Портфолио не найдено", 404

    user = dict(row)


    skills_raw = user.get('skills', '') or ''
    skills_list = [skill.strip() for skill in skills_raw.split(',') if skill.strip()]
    user['skills_list'] = skills_list


    projects = []

    github_username = user.get('github', '').strip()


    if github_username:
        api_url = f'https://api.github.com/users/{github_username}/repos'
        print(f'--- GitHub: запрашиваю {api_url}')

        try:
            response = requests.get(api_url, timeout=10)
            print(f'--- GitHub: статус {response.status_code}')

            if response.status_code == 200:
                repos = response.json()
                print(f'--- GitHub: получено {len(repos)} репозиториев')

                for repo in repos[:6]:
                    projects.append({
                        'title': repo.get('name', 'Без названия'),
                        'description': repo.get('description') or 'Без описания',
                        'link': repo.get('html_url', '')
                    })
            elif response.status_code == 404:
                print('--- GitHub: пользователь не найден! Проверьте, что в БД лежит username')
            else:
                print(f'--- GitHub: ответ API — {response.text[:300]}')

        except requests.exceptions.RequestException as e:
            print(f'--- GitHub: сетевая ошибка — {e}')


    return render_template('portfolio.html', user=user, projects=projects)


@app.route("/form")
def show_form():
    return render_template('form.html')


@app.route("/generate", methods=['POST'])
def generate_portfolio():
    form = request.form
    name = form.get('name')
    bio = form.get('bio')
    github = form['github'].strip().replace('https://github.com/', '').replace('/', '')
    telegram = form.get('telegram')
    skills = form.get('skills')

    if not name:
        return "Ошибка: поле 'Имя' обязательно для заполнения.", 400

    uid = str(uuid.uuid4())

    avatar_path_db = None
    avatar = request.files.get('avatar')
    if avatar and avatar.filename:
        filename = secure_filename(f"{uid}_{avatar.filename}")
        full_path = os.path.join(UPLOAD_FOLDER, filename)
        avatar.save(full_path)
        avatar_path_db = full_path.replace("static/", "")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute('''
            INSERT INTO portfolio (uuid, name, bio, github, telegram, avatar, skills)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (uid, name, bio, github, telegram, avatar_path_db, skills))
        conn.commit()
        return redirect(url_for('home'))
    except sqlite3.IntegrityError:
        return "Произошла ошибка при сохранении. Попробуйте снова.", 500
    finally:
        conn.close()


if __name__ == "__main__":
    app.run(debug=True)





















