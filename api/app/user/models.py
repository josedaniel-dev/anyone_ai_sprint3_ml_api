# app/user/models.py
from app.db import Base
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from . import hashing

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50))
    email = Column(String(255), unique=True, index=True)
    password = Column(String(255))

    # Relación diferida: solo se carga si la clase Feedback existe
    feedbacks = relationship("Feedback", back_populates="user", lazy="noload")

    def __init__(self, name, email, password, *args, **kwargs):
        # ⚠️ Importante: NO hasheamos aquí.
        # Este modelo ahora asume que 'password' ya viene hasheado.
        self.name = name
        self.email = email
        self.password = password

    def set_password(self, plain_password: str):
        """Utilidad opcional para setear un password en claro y guardarlo hasheado."""
        self.password = hashing.get_password_hash(plain_password)

    def check_password(self, plain_password: str) -> bool:
        # verify(plain, hashed)
        return hashing.verify_password(plain_password, self.password)
