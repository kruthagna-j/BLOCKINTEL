import os
import sys

from sqlalchemy import select

from app.database import Base, SessionLocal, engine
from app.models import User
from app.security import hash_password


def main():
    email = os.environ.get("BOOTSTRAP_ADMIN_EMAIL", "").strip().lower()
    password = os.environ.get("BOOTSTRAP_ADMIN_PASSWORD", "")

    if not email or not password:
        raise SystemExit("Set BOOTSTRAP_ADMIN_EMAIL and BOOTSTRAP_ADMIN_PASSWORD.")
    if len(password) < 14:
        raise SystemExit("BOOTSTRAP_ADMIN_PASSWORD must be at least 14 characters.")

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        user = db.scalar(select(User).where(User.email == email))
        if user:
            user.password_hash = hash_password(password)
            user.role = "admin"
            user.is_active = True
        else:
            db.add(User(
                email=email,
                password_hash=hash_password(password),
                role="admin",
                is_active=True,
            ))
        db.commit()
        print(f"Admin account ready for {email}.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
