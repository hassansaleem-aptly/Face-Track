"""
scripts/create_admin.py

One-time script to seed the first admin user into the database.

Usage:
    python scripts/create_admin.py --username admin --password yourpassword --email admin@example.com
"""

import argparse
import sys
import os

# Make sure the project root is on the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.database import SessionLocal, init_db
from db.models import AdminUser
from core.security import hash_password


def create_admin(username: str, password: str, email: str) -> None:
    init_db()
    db = SessionLocal()

    existing = db.query(AdminUser).filter(AdminUser.username == username).first()
    if existing:
        print(f"[!] Admin '{username}' already exists. Nothing created.")
        db.close()
        return

    admin = AdminUser(
        username=username,
        email=email,
        hashed_password=hash_password(password),
        is_active=True,
    )
    db.add(admin)
    db.commit()
    print(f"[✓] Admin user '{username}' created successfully.")
    db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create a FaceTrack admin user.")
    parser.add_argument("--username", required=True, help="Admin login username")
    parser.add_argument("--password", required=True, help="Admin login password")
    parser.add_argument("--email",    required=True, help="Admin e-mail address")
    args = parser.parse_args()

    create_admin(args.username, args.password, args.email)
