from pwdlib import PasswordHash

from backend.models.user import User
from backend.schemas.user import UserCreate

password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    return password_hasher.verify(password, hashed_password)

def create_user_instance(user_data: UserCreate) -> User:
    user_create = user_data.model_dump()
    password = user_create.pop("password")
    hashed_password = hash_password(password)
    user_instance = User(**user_create, hashed_password=hashed_password)
    return user_instance