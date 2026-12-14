import os
import psycopg
from flask import Flask, abort, redirect, render_template, request, url_for

app = Flask(__name__, template_folder='.')


def connect():
    return psycopg.connect(os.environ['DATABASE_URL'])


@app.get('/health')
def health():
    with connect() as db:
        db.execute('SELECT 1')
    return {'status': 'ok'}


@app.get('/')
def index():
    search = request.args.get('q', '').strip()
    status = request.args.get('status', 'all')
    with connect() as db:
        db.execute('''CREATE TABLE IF NOT EXISTS tasks (
            id BIGSERIAL PRIMARY KEY, title VARCHAR(120) NOT NULL,
            done BOOLEAN NOT NULL DEFAULT FALSE)''')
        tasks = db.execute('''SELECT id, title, done FROM tasks
            WHERE title ILIKE %s AND (%s = 'all' OR done = %s)
            ORDER BY id DESC''', ('%' + search + '%', status, status == 'done')).fetchall()
    return render_template('index.html', tasks=tasks, search=search, status=status)


@app.post('/tasks')
def create():
    title = request.form.get('title', '').strip()
    if not title or len(title) > 120:
        return 'Title must contain 1 to 120 non-whitespace characters.', 400
    with connect() as db:
        db.execute('INSERT INTO tasks(title) VALUES (%s)', (title,))
    return redirect(url_for('index'))


@app.post('/tasks/<int:task_id>/<action>')
def change(task_id, action):
    with connect() as db:
        if action == 'toggle':
            result = db.execute('UPDATE tasks SET done = NOT done WHERE id = %s', (task_id,))
        elif action == 'delete':
            result = db.execute('DELETE FROM tasks WHERE id = %s', (task_id,))
        elif action == 'edit':
            title = request.form.get('title', '').strip()
            if not title or len(title) > 120:
                return 'Title must contain 1 to 120 non-whitespace characters.', 400
            result = db.execute('UPDATE tasks SET title = %s WHERE id = %s', (title, task_id))
        else:
            abort(404)
        if result.rowcount == 0:
            abort(404)
    return redirect(url_for('index'))
