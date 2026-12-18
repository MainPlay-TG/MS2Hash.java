#!/bin/env python3
import os
import time
from argparse import ArgumentParser
from hashlib import file_digest, sha3_256
from io import BytesIO
from struct import pack

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from MainShortcuts2 import ms
from MainShortcuts2.ex.pathlib_ex import Path

argp = ArgumentParser()
argp.add_argument(
    "--privkey",
    default=os.getenv("MS2SIGN_PRIVKEY"),
    help="приватный ключ Ed25519 в base64url (UUID ключа + 32 байта seed, всего 48 байт)",
)
argp.add_argument("file", help="путь к файлу для подписи")


def generate(file: BytesIO, privkey: bytes, date: int = None) -> bytes:
    """Сгенерировать MS2Sign v0. privkey: 16 байт UUID ключа + 32 байта Ed25519 seed."""
    if len(privkey) != 48:
        raise ValueError("privkey must contain 16-byte key UUID and 32-byte Ed25519 seed")

    key_uuid = privkey[:16]
    key = Ed25519PrivateKey.from_private_bytes(privkey[16:])

    start_pos = file.tell()
    digest = file_digest(file, sha3_256).digest()
    size = file.tell() - start_pos
    if date is None:
        date = int(time.time())

    payload = pack(">qq", date, size) + digest
    signature = key.sign(payload)
    return b"MS2S\x00" + payload + key_uuid + signature


@ms.utils.main_func(__name__)
def main(args=None):
    if args is None:
        args = argp.parse_args()
    if not args.privkey:
        argp.error("укажите --privkey или задайте MS2SIGN_PRIVKEY")

    privkey = ms.utils.short_urlsafe_b64decode(args.privkey)
    file = Path(args.file)
    with file.open("rb") as f:
        sign = generate(f, privkey)
    print(sign.hex())
    return 0
