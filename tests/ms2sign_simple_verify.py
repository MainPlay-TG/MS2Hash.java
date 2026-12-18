#!/bin/env python3
import enum
import os
from argparse import ArgumentParser
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from hashlib import file_digest, sha3_256
from io import BytesIO
from MainShortcuts2 import ms
from MainShortcuts2.ex.pathlib_ex import Path
from struct import unpack
argp = ArgumentParser()
argp.add_argument("--pubkey", default=os.getenv("MS2SIGN_PUBKEY"), help="публичный ключ в формате base64")
argp.add_argument("file", help="путь к файлу для проверки")


class VerifyResult(enum.IntEnum):
  FAIL_HASH = enum.auto()
  FAIL_SIGN = enum.auto()
  FAIL_SIZE = enum.auto()
  INVALID_PUBKEY = enum.auto()
  INVALID_SIGN = enum.auto()
  OK = enum.auto()


def verify(file: BytesIO, sign: bytes, pubkey: bytes, file_size: int = None):
  # Парсинг подписи
  if len(sign) != 133:
    return VerifyResult.INVALID_SIGN
  if sign[:4] != b"MS2S" or sign[4] != 0:
    return VerifyResult.INVALID_SIGN
  payload = sign[5:53]
  date, size = unpack(">qq", payload[:16])
  expected_hash = payload[16:48]
  # Проверка выданного размера
  if file_size is not None:
    if size != file_size:
      return VerifyResult.FAIL_SIZE
  # Парсинг ключа
  if len(pubkey) != 32:
    return VerifyResult.INVALID_PUBKEY
  try:
    key = Ed25519PublicKey.from_public_bytes(pubkey)
  except Exception:
    return VerifyResult.INVALID_PUBKEY
  # Чтение файла
  start_pos = file.tell()
  digest = file_digest(file, sha3_256)
  # Проверка файла
  if (file.tell() - start_pos) != size:
    return VerifyResult.FAIL_SIZE
  if digest.digest() != expected_hash:
    return VerifyResult.FAIL_HASH
  # Проверка подписи
  try:
    key.verify(sign[69:133], payload)
    return VerifyResult.OK
  except InvalidSignature:
    return VerifyResult.FAIL_SIGN


@ms.utils.main_func(__name__)
def main(args=None):
  if args is None:
    args = argp.parse_args()
  file = Path(args.file)
  pubkey = ms.utils.short_urlsafe_b64decode(args.pubkey)
  sign = file.with_name(file.name + ".ms2sign")
  with file.open("rb") as f:
    result = verify(f, sign.read_bytes(), pubkey, file.size())
  print(result.name)
  return int(result == VerifyResult.OK)
