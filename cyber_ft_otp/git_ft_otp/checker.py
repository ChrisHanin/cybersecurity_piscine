#!/usr/bin/env python3

import subprocess
import base64
import pyotp
import time

# python3 checker.py

# --- CONFIG ---
HEX_FILE = "key.txt"
KEY_FILE = "ft_otp.key"

# --- 1. Leer clave hex ---
with open(HEX_FILE, "r") as f:
    hex_key = f.read().strip()

# convertir a base32 (lo que usan libs TOTP)
key_bytes = bytes.fromhex(hex_key)
base32_key = base64.b32encode(key_bytes).decode()

# --- 2. Generar OTP con pyotp (REFERENCIA) ---
totp = pyotp.TOTP(base32_key)
otp_ref = totp.now()

# --- 3. Ejecutar tu programa ---
result = subprocess.run(
    ["python3", "ft_otp.py", "-k", KEY_FILE],
    capture_output=True,
    text=True
)

# extraer OTP de tu output
output = result.stdout.strip()
otp_user = output.split()[-1]  # asume "OTP: 123456"

# --- 4. Comparar ---
print(f"Referencia (pyotp): {otp_ref}")
print(f"Tu programa:        {otp_user}")

if otp_ref == otp_user:
    print("✅ OK: correcto")
else:
    print("❌ ERROR: no coinciden")