"""Parola özeti – NFR-04, FR-01.

Parolalar düz metin saklanmaz; bcrypt (tuzlu, yavaş) ile özetlenir.
NFR-04 cost ≥ 10 ister; 12 kullanılır. Parola hiçbir yerde log'a yazılmaz.

bcrypt girdisi en fazla 72 bayttır. FR-01 8–64 karakterlik parolaya izin verir;
çok baytlı (ör. Türkçe) karakterlerle 64 karakter UTF-8'de 72 baytı aşabilir.
Bu yüzden parola önce SHA-256 ile özetlenir ve base64'e çevrilir (44 bayt, NUL
içermez); bcrypt bu değere uygulanır. Böylece FR-01'in kabul ettiği her parola
kesilmeden özetlenir (PR#2 inceleme bulgusu 3).
"""

import base64
import hashlib

import bcrypt

BCRYPT_COST = 12


def _prehash(password: str) -> bytes:
    """Parolanın SHA-256 özetinin base64 hâli (her zaman 44 bayt)."""
    return base64.b64encode(hashlib.sha256(password.encode("utf-8")).digest())


def hash_password(password: str) -> str:
    """Parolanın bcrypt özetini döndürür (NFR-04)."""
    return bcrypt.hashpw(_prehash(password), bcrypt.gensalt(rounds=BCRYPT_COST)).decode("ascii")


def verify_password(password: str, password_hash: str) -> bool:
    """Parola özetle eşleşiyor mu (NFR-04)."""
    return bcrypt.checkpw(_prehash(password), password_hash.encode("ascii"))
