from getpass import getpass

from backend.database import Base, engine, SessionLocal
from backend.models.user import User
from backend.security import hash_password


Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:

    existing_user = db.query(User).filter(
        User.username == "admin"
    ).first()

    if existing_user:

        print("Admin account already exists!")

    else:

        password = getpass("Create admin password: ")

        if len(password) < 12:

            print("Use at least 12 characters.")

        else:

            admin = User(
                name="StockSmart Admin",
                username="admin",
                email="admin@stocksmart.local",
                password_hash=hash_password(password),
                role="admin"
            )

            db.add(admin)
            db.commit()

            print("Admin created successfully!")
            print("Username: admin")

except Exception:

    db.rollback()
    raise

finally:

    db.close()