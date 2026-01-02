from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, FileRequired
from wtforms import StringField, PasswordField, SubmitField, TextAreaField, SelectField
from wtforms.validators import DataRequired, Email

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Masuk ke Ruang Tenang')

class PostForm(FlaskForm):
    photo = FileField('Foto Kenangan', validators=[
        FileRequired(),
        FileAllowed(['jpg', 'png', 'jpeg'], 'Hanya gambar yang diperbolehkan.')
    ])
    caption = TextAreaField('Cerita hari ini...', render_kw={"rows": 5})
    mood = SelectField('Perasaan saat ini', choices=[
        ('calm', '🌿 Calm'),
        ('happy', '☀️ Happy'),
        ('tired', '☁️ Tired'),
        ('sad', '🌙 Sad'),
        ('grateful', '🤍 Grateful')
    ])
    submit = SubmitField('Simpan di Diary')
