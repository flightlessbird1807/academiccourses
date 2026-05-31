import os
from functools import wraps
from datetime import datetime

import psycopg2
from psycopg2.extras import RealDictCursor
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'change-this-secret-key')

DB_HOST = os.getenv('DB_HOST', 'db')
DB_NAME = os.getenv('DB_NAME', 'courses_db')
DB_USER = os.getenv('DB_USER', 'courses_user')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'courses_password')


def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        cursor_factory=RealDictCursor,
    )


def current_user():
    user_id = session.get('user_id')
    if not user_id:
        return None
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT id, name, email, role, created_at FROM users WHERE id = %s', (user_id,))
    user = cur.fetchone()
    cur.close()
    conn.close()
    return user


@app.context_processor
def inject_user():
    return {'logged_in_user': current_user()}


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not session.get('user_id'):
            flash('Please login to continue.', 'warning')
            return redirect(url_for('login', next=request.path))
        return view(*args, **kwargs)
    return wrapped_view


def admin_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        user = current_user()
        if not user or user['role'] != 'admin':
            flash('Admin access required.', 'danger')
            return redirect(url_for('index'))
        return view(*args, **kwargs)
    return wrapped_view


def course_stats_select():
    return '''
        SELECT
            c.*,
            COUNT(DISTINCT cm.id) AS comment_count,
            COALESCE(ROUND(AVG(r.rating)::numeric, 1), 0) AS average_rating,
            COUNT(DISTINCT r.id) AS rating_count
        FROM courses c
        LEFT JOIN comments cm ON cm.course_id = c.id
        LEFT JOIN ratings r ON r.course_id = c.id
    '''


@app.route('/')
def index():
    search = request.args.get('search', '').strip()
    conn = get_db_connection()
    cur = conn.cursor()

    if search:
        cur.execute(
            course_stats_select() + '''
            WHERE c.title ILIKE %s OR c.university ILIKE %s OR c.description ILIKE %s
            GROUP BY c.id
            ORDER BY c.id DESC
            ''',
            (f'%{search}%', f'%{search}%', f'%{search}%')
        )
    else:
        cur.execute(
            course_stats_select() + '''
            GROUP BY c.id
            ORDER BY c.id DESC
            '''
        )

    courses = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('index.html', courses=courses, search=search)


@app.route('/course/<int:course_id>', methods=['GET', 'POST'])
def course_detail(course_id):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        course_stats_select() + '''
        WHERE c.id = %s
        GROUP BY c.id
        ''',
        (course_id,)
    )
    course = cur.fetchone()
    if not course:
        cur.close()
        conn.close()
        flash('Course not found.', 'danger')
        return redirect(url_for('index'))

    if request.method == 'POST':
        if not session.get('user_id'):
            flash('Please login before commenting or rating.', 'warning')
            cur.close()
            conn.close()
            return redirect(url_for('login', next=url_for('course_detail', course_id=course_id)))

        action = request.form.get('action')
        if action == 'comment':
            comment_text = request.form.get('comment', '').strip()
            if len(comment_text) < 3:
                flash('Comment must be at least 3 characters.', 'warning')
            else:
                cur.execute(
                    'INSERT INTO comments (course_id, user_id, comment) VALUES (%s, %s, %s)',
                    (course_id, session['user_id'], comment_text)
                )
                conn.commit()
                flash('Comment added successfully.', 'success')
                cur.close()
                conn.close()
                return redirect(url_for('course_detail', course_id=course_id))

        elif action == 'rating':
            try:
                rating = int(request.form.get('rating', '0'))
            except ValueError:
                rating = 0

            if rating < 1 or rating > 5:
                flash('Please select a rating between 1 and 5.', 'warning')
            else:
                cur.execute(
                    '''
                    INSERT INTO ratings (course_id, user_id, rating)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (course_id, user_id)
                    DO UPDATE SET rating = EXCLUDED.rating, updated_at = CURRENT_TIMESTAMP
                    ''',
                    (course_id, session['user_id'], rating)
                )
                conn.commit()
                flash('Rating saved successfully.', 'success')
                cur.close()
                conn.close()
                return redirect(url_for('course_detail', course_id=course_id))

    comments = []
    user_rating = None
    if session.get('user_id'):
        cur.execute(
            '''
            SELECT cm.id, cm.comment, cm.created_at, u.name, u.email
            FROM comments cm
            JOIN users u ON u.id = cm.user_id
            WHERE cm.course_id = %s
            ORDER BY cm.created_at DESC
            ''',
            (course_id,)
        )
        comments = cur.fetchall()

        cur.execute(
            'SELECT rating FROM ratings WHERE course_id = %s AND user_id = %s',
            (course_id, session['user_id'])
        )
        rating_row = cur.fetchone()
        user_rating = rating_row['rating'] if rating_row else None

    cur.close()
    conn.close()
    return render_template('course_detail.html', course=course, comments=comments, user_rating=user_rating)


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        if not name or not email or not password:
            flash('All fields are required.', 'warning')
            return render_template('signup.html')
        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'warning')
            return render_template('signup.html')
        if password != confirm_password:
            flash('Passwords do not match.', 'warning')
            return render_template('signup.html')

        password_hash = generate_password_hash(password)

        conn = get_db_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                'INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s) RETURNING id',
                (name, email, password_hash)
            )
            user = cur.fetchone()
            conn.commit()
            session['user_id'] = user['id']
            flash('Account created successfully.', 'success')
            next_url = request.args.get('next') or url_for('index')
            return redirect(next_url)
        except psycopg2.errors.UniqueViolation:
            conn.rollback()
            flash('Email already registered. Please login.', 'warning')
        finally:
            cur.close()
            conn.close()

    return render_template('signup.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT * FROM users WHERE email = %s', (email,))
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            flash('Logged in successfully.', 'success')
            next_url = request.args.get('next') or url_for('index')
            return redirect(next_url)

        flash('Invalid email or password.', 'danger')

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('index'))


@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        '''
        SELECT cm.id, cm.comment, cm.created_at, c.title AS course_title, c.id AS course_id
        FROM comments cm
        JOIN courses c ON c.id = cm.course_id
        WHERE cm.user_id = %s
        ORDER BY cm.created_at DESC
        ''',
        (session['user_id'],)
    )
    my_comments = cur.fetchall()

    cur.execute(
        '''
        SELECT r.rating, r.updated_at, c.title AS course_title, c.id AS course_id
        FROM ratings r
        JOIN courses c ON c.id = r.course_id
        WHERE r.user_id = %s
        ORDER BY r.updated_at DESC
        ''',
        (session['user_id'],)
    )
    my_ratings = cur.fetchall()

    cur.close()
    conn.close()
    return render_template('dashboard.html', my_comments=my_comments, my_ratings=my_ratings)


@app.route('/admin/courses/add', methods=['GET', 'POST'])
@admin_required
def add_course():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        university = request.form.get('university', '').strip()
        duration = request.form.get('duration', '').strip()
        fees = request.form.get('fees', '').strip()
        description = request.form.get('description', '').strip()

        if not title or not university or not description:
            flash('Title, university, and description are required.', 'warning')
        else:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute(
                '''
                INSERT INTO courses (title, university, duration, fees, description)
                VALUES (%s, %s, %s, %s, %s)
                ''',
                (title, university, duration, fees, description)
            )
            conn.commit()
            cur.close()
            conn.close()
            flash('Course added successfully.', 'success')
            return redirect(url_for('index'))

    return render_template('add_course.html')


@app.route('/health')
def health():
    return {'status': 'ok', 'time': datetime.utcnow().isoformat()}


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
