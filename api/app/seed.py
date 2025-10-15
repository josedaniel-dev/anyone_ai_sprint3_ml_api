# -*- coding: utf-8 -*-

# app/seed.py
import os
import sys
import argparse
import time
import psycopg2
from typing import Optional
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db import Base, engine, SessionLocal
from app.user.models import User
from app.user import hashing  # 🔹 usar siempre el mismo hashing del modelo

try:
    from app.feedback.models import Feedback  # noqa: F401
    from app.model.models import Model  # noqa: F401
except Exception:
    pass


def wait_for_db():
    for i in range(10):  # 10 reintentos
        try:
            with psycopg2.connect(
                dbname="sp3",
                user="postgres",
                password="postgres",
                host="postgres_db",
                port=5432,
            ):
                print("✅ DB está lista")
                return
        except Exception as e:
            print(f"⏳ DB aún no lista ({i+1}/10): {e}")
            time.sleep(3)
    raise RuntimeError("❌ DB no respondió a tiempo")


wait_for_db()


def get_session() -> Session:
    return SessionLocal()


def ensure_tables() -> None:
    Base.metadata.create_all(bind=engine)


def ping_db(session: Session) -> None:
    session.execute("SELECT 1")


def upsert_admin(session: Session, *, email: str, name: str, password_plain: str) -> User:
    """
    Inserta o actualiza el usuario admin.
    Usa SIEMPRE el mismo esquema de hashing definido en app.user.hashing (bcrypt).
    """
    user: Optional[User] = session.query(User).filter(User.email == email).first()

    if user:
        user.name = name
        # 🔹 actualizar hash con la misma función que usa el modelo
        user.password = hashing.get_password_hash(password_plain)
        action = "updated"
    else:
        # 🔹 el modelo User.__init__ ya aplica hashing automáticamente
        user = User(name=name, email=email, password=password_plain)
        session.add(user)
        action = "created"

    session.flush()
    print(f"↳ Admin {action}: id={user.id}, email={user.email}, hash_len={len(user.password)}")
    return user


def show_user_summary(session: Session, email: str) -> None:
    user: Optional[User] = session.query(User).filter(User.email == email).first()
    if not user:
        print("❌ No se encontró el usuario.")
        return
    print("- Usuario en DB -")
    print(f"  id:       {user.id}")
    print(f"  name:     {user.name}")
    print(f"  email:    {user.email}")
    print(f"  pwd_len:  {len(user.password)}")
    print(f"  pwd_head: {user.password[:7]}...")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Seed de base de datos: crea tablas y usuario admin."
    )
    parser.add_argument("--email", default=os.getenv("ADMIN_EMAIL", "admin@example.com"))
    parser.add_argument("--name", default=os.getenv("ADMIN_NAME", "Admin"))
    parser.add_argument("--password", default=os.getenv("ADMIN_PASSWORD", "admin"))
    parser.add_argument(
        "--only-admin",
        action="store_true",
        help="No crear tablas (solo upsert de admin). Útil si las tablas ya existen.",
    )
    args = parser.parse_args()

    print("== DB Seed ==")
    print(f" email={args.email}  name={args.name}  (password provista)")

    try:
        if not args.only_admin:
            print(" Creando tablas (idempotente).")
            ensure_tables()
            print("  ✅ Tablas listas")

        session = get_session()
        try:
            print(" Ping DB.")
            ping_db(session)
            print("  ✅ OK")

            print(" Upsert admin.")
            upsert_admin(
                session,
                email=args.email,
                name=args.name,
                password_plain=args.password,
            )

            session.commit()
            print("  ✅ Commit OK")
            show_user_summary(session, args.email)

        except Exception as e:
            session.rollback()
            print("  ❌ Error, se hizo rollback")
            raise e
        finally:
            session.close()

        print("✅ Seed completado")
        return 0

    except SQLAlchemyError as e:
        print(f"❌ SQLAlchemyError: {e}")
        return 2
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
