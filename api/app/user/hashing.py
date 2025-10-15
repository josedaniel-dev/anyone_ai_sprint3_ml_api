from passlib.context import CryptContext

# Support both schemes
pwd_context = CryptContext(schemes=["argon2", "bcrypt"], deprecated="auto")

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password, scheme="argon2"):
    """
    Hash the password with the selected scheme (default: argon2).
    """
    return pwd_context.hash(password, scheme=scheme)
