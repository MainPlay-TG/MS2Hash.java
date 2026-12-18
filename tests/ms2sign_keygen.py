#!/bin/env python3
import os
import base64
import uuid

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from MainShortcuts2 import ms


PRIVKEY_ENV = "MS2SIGN_PRIVKEY"
PUBKEY_ENV = "MS2SIGN_PUBKEY"


def b64encode(data: bytes) -> str:
    """Base64url без завершающих символов '='."""
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def b64decode(value: str) -> bytes:
    """Декодировать base64url, в том числе без завершающих '='."""
    value = value.encode("ascii")
    return base64.urlsafe_b64decode(value + b"=" * (-len(value) % 4))


def get_keys(privkey_value: str | None = None) -> tuple[bytes, bytes]:
    """
    Получить ключи MS2Sign.

    Приватный ключ имеет формат: 16 байт UUID + 32 байта seed Ed25519.
    Если значение не передано, используется MS2SIGN_PRIVKEY из окружения;
    если переменная отсутствует, создаётся новая пара ключей.
    """
    if privkey_value is None:
        privkey_value = os.environ.get(PRIVKEY_ENV)

    if privkey_value is None:
        key_uuid = uuid.uuid4().bytes
        private_key = Ed25519PrivateKey.generate()
        seed = private_key.private_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PrivateFormat.Raw,
            encryption_algorithm=serialization.NoEncryption(),
        )
        privkey = key_uuid + seed
    else:
        privkey = b64decode(privkey_value)
        if len(privkey) != 48:
            raise ValueError(
                f"{PRIVKEY_ENV} must decode to 48 bytes "
                "(16-byte UUID + 32-byte Ed25519 seed)"
            )
        private_key = Ed25519PrivateKey.from_private_bytes(privkey[16:])

    pubkey = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    return privkey, pubkey


@ms.utils.main_func(__name__)
def main():
    privkey, pubkey = get_keys()
    print(f"export {PRIVKEY_ENV}={b64encode(privkey)}")
    print(f"export {PUBKEY_ENV}={b64encode(pubkey)}")
    return 0
