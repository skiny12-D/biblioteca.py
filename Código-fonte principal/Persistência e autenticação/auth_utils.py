# Funções de hashing/verificação de senha

import hashlib
import os
import binascii

_INTERATIONS = 100_000
_SALT_BYTES = 16
_HASH_NAME = 'sha256'

def hash_password(password: str) -> str:
    salt = os.urandom(_SALT_BYTES)
    dk = hashlib.pbkdf2_hmac(_HASH_NAME, password.encode('utf-8'), salt, _INTERATIONS)
    return binascii.hexlify(salt).decode() + ':' + binascii.hexlify(dk).code()

def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt_hex, dk_hex = stored_hash.split(':')
        salt = binascii.unhexlify(salt_hex)
        dk_stored = binascii.unhexlify(dk_hex)
        dk_new = hashlib.pbkdf2_hmac(_HASH_NAME, password.encode('utf-8'), salt, _INTERATIONS)
        return hashlib.compare_digest(dk_new, dk_stored)
    except Exception:
        return False 