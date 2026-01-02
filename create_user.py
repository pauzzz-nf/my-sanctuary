from werkzeug.security import generate_password_hash
from app import app, db, User

def create_private_user():
    with app.app_context():
        # Cek apakah user sudah ada
        if User.query.first():
            print("User sudah ada!")
            return

        email = input("Masukkan Email Login: ")
        password = input("Masukkan Password: ")
        
        hashed_pw = generate_password_hash(password)
        new_user = User(email=email, password_hash=hashed_pw)
        
        db.session.add(new_user)
        db.session.commit()
        print(f"User {email} berhasil dibuat! Silakan jalankan aplikasi.")

if __name__ == "__main__":
    create_private_user()
