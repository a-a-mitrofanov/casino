from pwdlib import PasswordHash

_hasher = PasswordHash.recommended()   # argon2id

def get_password_hash(password: str) -> str:
    return _hasher.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return _hasher.verify(plain_password, hashed_password)
    except Exception:
        return False