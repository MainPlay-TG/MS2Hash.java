#!/bin/env python3
import base64
import os
import uuid
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from MainShortcuts2 import ms
from urllib.parse import quote_plus
PRIVKEY_ENV = "MS2SIGN_PRIVKEY"
PUBKEY_ENV = "MS2SIGN_PUBKEY"
URL_ENV = "MS2SIGN_KEYURL"


def b64encode(data: bytes):
  return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def get_keys(privkey_value: str = None):
  if not privkey_value:
    privkey_value = os.environ.get(PRIVKEY_ENV)
  if privkey_value:
    privkey = ms.utils.short_urlsafe_b64decode(privkey_value)
    if len(privkey) != 48:
      raise ValueError(f"{PRIVKEY_ENV} must decode to 48 bytes")
    keyid = privkey[:16]
    seed = privkey[16:]
    private_key = Ed25519PrivateKey.from_private_bytes(seed)
  else:
    keyid = uuid.uuid4().bytes
    private_key = Ed25519PrivateKey.generate()
    seed = private_key.private_bytes_raw()
  pubkey = private_key.public_key().public_bytes_raw()
  return keyid, seed, pubkey


def export_url(keyid: bytes, pubkey: bytes, alias: str = None) -> str:
  if len(keyid) != 16:
    raise ValueError("UUID must be exactly 16 bytes")

  if len(pubkey) != 32:
    raise ValueError("Ed25519 public key must be exactly 32 bytes")

  url = f"ms2sign:/pubkey/{uuid.UUID(bytes=keyid)}/{b64encode(pubkey)}"

  if alias:
    url += "?alias=" + quote_plus(alias, safe="*-._")

  return url


@ms.utils.main_func(__name__)
def main():
  keyid, privkey, pubkey = get_keys()
  print(f"export {PRIVKEY_ENV}={b64encode(keyid + privkey)}")
  print(f"export {PUBKEY_ENV}={b64encode(pubkey)}")
  print(f"export {URL_ENV}={export_url(keyid, pubkey, "test")}")
  return 0
