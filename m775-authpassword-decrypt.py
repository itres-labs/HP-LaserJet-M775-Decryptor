#!/usr/bin/env python3
"""
Reverses authpasswords protected via ProtectWithPassword M755 HP Printer Function.

Usage:
    python m775-authpassword-decrypt.py -p test base64
"""

import base64
import argparse
from hashlib import sha256, pbkdf2_hmac
from hmac import compare_digest
from Cryptodome.Cipher import AES

def unprotect(cipher_b64: str, password: str):
    raw = base64.b64decode(cipher_b64)
    if len(raw) < 16:
        raise ValueError("Ciphertext too short")

    iv, ct = raw[:16], raw[16:]                   # 1) IV + ciphertext
    key = pbkdf2_hmac('sha1',                     # 2) PBKDF2 → AES-256
                      password.encode(),
                      iv, 1000, dklen=32)

    data = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)  # 3) decrypt

    pad_len = data[-1]                              # 4) remove padding
    if not 1 <= pad_len <= 16 or data[-pad_len:] != bytes([pad_len]) * pad_len:
        raise ValueError("Invalid padding → wrong password")
    data = data[:-pad_len]

    stored_hash, plaintext = data[:32], data[32:]   # 5) hash + text
    is_valid = compare_digest(stored_hash, sha256(plaintext).digest())

    return plaintext, stored_hash.hex(), is_valid, iv.hex()


def main():
    parser = argparse.ArgumentParser(
        description="Decrypt ProtectWithPassword blobs")
    parser.add_argument("-p", "--password", required=True,
                        help="Password for key derivation")
    parser.add_argument("ciphertexts", nargs="+",
                        help="Base64 blob(s) to decrypt")
    args = parser.parse_args()

    for blob in args.ciphertexts:
        try:
            pt, h, valid, iv = unprotect(blob, args.password)
            print(f"\nBlob: {blob[:30]}…")
            print("  Plaintext    :", pt)
            print("  SHA-256      :", h)
            print("  Integrity    :", "✔" if valid else "✘")
            print("  IV           :", iv)
        except Exception as e:
            print(f"\nBlob: {blob[:30]}…")
            print("  ERROR:", e)


if __name__ == "__main__":
    main()
