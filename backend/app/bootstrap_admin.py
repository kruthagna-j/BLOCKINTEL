import os
import sys

from sqlalchemy import select

from .database import Base, SessionLocal, engine
from .models import User
from .security import hash_password


def main():
    email = os.getenv("BOOTSTRAP_ADMIN_EMAIL", "").strip().lower()
    password = os.getenv("BOOTSTRAP_ADMIN_PASSWORD", "")

    if not email or "@" not in email:
        raise SystemExit("Set BOOTSTRAP_ADMIN_EMAIL to a valid admin email.")
    if len(password) < 14:
        raise SystemExit("Set BOOTSTRAP_ADMIN_PASSWORD to a unique password of at least 14 characters.")

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        user = db.scalar(select(User).where(User.email == email))
        if user:
            user.password_hash = hash_password(password)
            user.role = "admin"
            user.is_active = True
            action = "Updated"
        else:
            db.add(User(email=email, password_hash=hash_password(password), role="admin", is_active=True))
            action = "Created"
        db.commit()
        print(f"{action} admin account for {email}.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
