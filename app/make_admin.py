import sys

from sqlalchemy import select

from app.db import SessionLocal
from app.models import Role, User


def main(email: str):
    with SessionLocal() as db:
        user = db.scalar(
            select(User).where(
                User.email == email.lower()
            )
        )

        if user is None:
            sys.exit("User not found. Register first.")

        user.role = Role.ADMIN
        db.commit()

    print(f"{email} is now an ADMIN.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python -m app.make_admin EMAIL")

    main(sys.argv[1])