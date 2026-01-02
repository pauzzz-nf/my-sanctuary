import os
import uuid
from datetime import datetime  # [BARU] Untuk cek tanggal hari ini
from flask import Flask, render_template, redirect, url_for, flash, request, abort
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import extract  # [BARU] Untuk filter tanggal di database
from werkzeug.security import check_password_hash
from werkzeug.utils import secure_filename

# Import local modules
from config import Config
from models import db, User, Post
from forms import LoginForm, PostForm

app = Flask(__name__)
app.config.from_object(Config)

# Init extensions
db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = "Silakan masuk ke ruang pribadimu."

# Create DB
with app.app_context():
    db.create_all()
    # Pastikan folder upload ada
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- Routes ---

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and check_password_hash(user.password_hash, form.password.data):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Kunci tidak cocok. Coba lagi perlahan.', 'danger')
    return render_template('login.html', form=form)

@app.route('/dashboard')
@login_required
def dashboard():
    # 1. Ambil semua post (Feed Utama), urutkan dari terbaru
    posts = Post.query.filter_by(user_id=current_user.id).order_by(Post.created_at.desc()).all()
    
    # 2. Logic "On This Day" (Kenangan di tanggal yang sama, tapi tahun berbeda)
    today = datetime.now()
    memories = Post.query.filter_by(user_id=current_user.id).filter(
        extract('month', Post.created_at) == today.month,
        extract('day', Post.created_at) == today.day,
        extract('year', Post.created_at) != today.year
    ).all()

    return render_template('dashboard.html', posts=posts, memories=memories)

@app.route('/post/new', methods=['GET', 'POST'])
@login_required
def new_post():
    form = PostForm()
    if form.validate_on_submit():
        # Handle Image Upload
        f = form.photo.data
        filename = secure_filename(f.filename)
        # Rename file unik agar tidak bentrok (uuid)
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        f.save(os.path.join(app.config['UPLOAD_FOLDER'], unique_filename))

        post = Post(
            image_filename=unique_filename,
            caption=form.caption.data,
            mood=form.mood.data,
            author=current_user
        )
        db.session.add(post)
        db.session.commit()
        flash('Kenangan tersimpan dengan aman.', 'success')
        return redirect(url_for('dashboard'))
    return render_template('new_post.html', form=form)

@app.route('/post/<int:post_id>')
@login_required
def post_detail(post_id):
    post = Post.query.get_or_404(post_id)
    if post.author != current_user:
        abort(403) # Forbidden access
    return render_template('post_detail.html', post=post)

@app.route('/post/<int:post_id>/delete', methods=['POST'])
@login_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    if post.author != current_user:
        abort(403)
    
    # Hapus file fisik dari folder (Good Practice)
    try:
        os.remove(os.path.join(app.config['UPLOAD_FOLDER'], post.image_filename))
    except:
        pass # File mungkin sudah hilang manual, abaikan error

    db.session.delete(post)
    db.session.commit()
    flash('Lembaran halaman telah dihapus.', 'info')
    return redirect(url_for('dashboard'))

@app.route('/archive')
@login_required
def archive():
    mood_filter = request.args.get('mood')
    year_filter = request.args.get('year')
    
    query = Post.query.filter_by(user_id=current_user.id)
    
    if mood_filter:
        query = query.filter_by(mood=mood_filter)
    
    all_posts = query.order_by(Post.created_at.desc()).all()
    
    # Filter Tahun (Python side filtering untuk SQLite)
    if year_filter:
        all_posts = [p for p in all_posts if str(p.created_at.year) == year_filter]

    # Ambil list tahun unik untuk dropdown filter
    years = sorted(list(set([p.created_at.year for p in Post.query.filter_by(user_id=current_user.id).all()])), reverse=True)
    
    return render_template('archive.html', posts=all_posts, years=years, current_mood=mood_filter, current_year=year_filter)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# --- Error Handlers ---

@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback() # Reset sesi DB jika ada error transaksional
    return render_template('500.html'), 500

if __name__ == '__main__':
    app.run(debug=True)
