#!/bin/env python3
import base64
import os
import uuid
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from MainShortcuts2 import ms
PRIVKEY_ENV = "MS2SIGN_PRIVKEY"
PUBKEY_ENV = "MS2SIGN_PUBKEY"


def b64encode(data: bytes):
  return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def get_keys(privkey_value: str = None):
  if not privkey_value:
    privkey_value = os.environ.get(PRIVKEY_ENV)
  if privkey_value:
    privkey = ms.utils.short_urlsafe_b64decode(privkey_value)
    if len(privkey) != 48:
      raise ValueError(f"{PRIVKEY_ENV} must decode to 48 bytes")
    private_key = Ed25519PrivateKey.from_private_bytes(privkey[16:])
  else:
    key_uuid = uuid.uuid4().bytes
    private_key = Ed25519PrivateKey.generate()
    seed = private_key.private_bytes_raw()
    privkey = key_uuid + seed
  pubkey = private_key.public_key().public_bytes_raw()
  return privkey, pubkey


@ms.utils.main_func(__name__)
def main():
  privkey, pubkey = get_keys()
  print(f"export {PRIVKEY_ENV}={b64encode(privkey)}")
  print(f"export {PUBKEY_ENV}={b64encode(pubkey)}")
  return 0
