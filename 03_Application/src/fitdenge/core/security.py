"""Parola özeti – NFR-04.

Parolalar düz metin saklanmaz; bcrypt (tuzlu, yavaş) ile özetlenir.
NFR-04 cost ≥ 10 ister; 12 kullanılır. Parola hiçbir yerde log'a yazılmaz.
"""

import bcrypt

BCRYPT_COST = 12
BCRYPT_MAX_BYTES = 72


def hash_password(password: str) -> str:
    """Parolanın bcrypt özetini döndürür (NFR-04)."""
    raw = password.encode("utf-8")
    if len(raw) > BCRYPT_MAX_BYTES:
        # bcrypt 72 bayttan uzun girdiyi kabul etmez; FR-01 en fazla 64 karakter
        # ister, ancak çok baytlı karakterler 72 baytı aşabilir.
        raise ValueError("Parola en fazla 72 bayt olabilir")
    return bcrypt.hashpw(raw, bcrypt.gensalt(rounds=BCRYPT_COST)).decode("ascii")


def verify_password(password: str, password_hash: str) -> bool:
    """Parola özetle eşleşiyor mu (NFR-04)."""
    raw = password.encode("utf-8")
    if len(raw) > BCRYPT_MAX_BYTES:
        return False
    return bcrypt.checkpw(raw, password_hash.encode("ascii"))
