#!/usr/bin/env python3

import argparse

# make install
# # Generar ft_otp.key desde archivo de texto
# python3 ft_otp.py -g key.txt
# 
# # Generar OTP desde clave cifrada
# python3 ft_otp.py -k ft_otp.key
# 
# # Generar ft_otp.key y QR
# python3 ft_otp.py -g key.txt -q
# 
# # Abrir GUI (no necesita -g ni -k)
# python3 ft_otp.py --gui

# --- Colores ANSI ---
class C:
	BLUE = "\033[94m"
	GREEN = "\033[92m"
	YELLOW = "\033[93m"
	RED = "\033[91m"
	CYAN = "\033[96m"
	RESET = "\033[0m"

# --- Parser de argumentos ---
import argparse

import argparse
from sys import exit

def arg_parser() -> argparse.Namespace:
	parser = argparse.ArgumentParser(description="ft_otp")
	group = parser.add_mutually_exclusive_group(required=True)

	# Mutuamente excluyentes entre sí
	group.add_argument("-g", "--generate", type=str, metavar="FILE", help="file containing hexadecimal key")
	group.add_argument("-k", "--key", type=str, metavar="FILE", help="encrypted key file (ft_otp.key)")
	group.add_argument("--gui", action="store_true", help="abrir interfaz gráfica")

	# Opcionales
	parser.add_argument("-q", "--qr", action="store_true", help="generar QR code de la clave")

	args = parser.parse_args()

	# Contar cuántas flags principales están activas
	flags_active = sum(bool(f) for f in [args.generate, args.key, args.gui, args.qr])

	# Validación de combinaciones válidas
	if flags_active > 1 and args.gui:
		parser.error("Invalid combination of flags.")

	if flags_active > 1 and args.key:
			parser.error("Invalid combination of flags.")

	if flags_active > 2 and args.generate and args.qr:
			parser.error("Invalid combination of flags.")


	# Mensaje de inicio
	print(f"--- FT_OTP START ---")
	print(f"generate: {args.generate}")
	print(f"key: {args.key}")
	print(f"qr: {args.qr}")
	print(f"gui: {args.gui}")

	return args

# encriptar
import os
from cryptography.fernet import Fernet

# ⚠️ clave fija (debes generarla una vez y dejarla fija)
# print(Fernet.generate_key())
FERNET_KEY = b'Q8v1m3WZzYF6YkF5Z8m1Jp3kL2X9s0abcDEFghijkLM='

def handle_generate(file_path: str):
	print(f"Generando clave desde: {file_path}")

	# comprobar archivo
	if not os.path.exists(file_path):
		raise FileNotFoundError(f"No existe: {file_path}")
	if not os.path.isfile(file_path):
		raise IsADirectoryError(f"No es un archivo regular: {file_path}")
	if not file_path.lower().endswith(".txt"):
		raise ValueError("Debe ser un archivo .txt")

	with open(file_path, "r", encoding="utf-8") as f:
		hex_key = f.read().strip()
			

	# validar longitud (>= 64 chars)
	if len(hex_key) < 64:
		raise ValueError("La clave debe tener al menos 64 caracteres hex")

	# validar formato hex
	try:
		key_bytes = bytes.fromhex(hex_key)
	except ValueError:
		raise ValueError("El archivo no contiene hexadecimal válido")

	# cifrar
	fernet = Fernet(FERNET_KEY)
	encrypted = fernet.encrypt(key_bytes)

	# guardar
	with open("ft_otp.key", "wb") as f:
		f.write(encrypted)

	print(f"Clave cifrada guardada en ft_otp.key")
	# print(f"Tamaño original: {len(key_bytes)} bytes")
	# print(f"Tamaño cifrado: {len(encrypted)} bytes")


# generar
import time
import hmac
import hashlib

# misma clave que en handle_generate

def hotp(key: bytes, counter: int) -> str:
	# contador en 8 bytes big endian
	counter_bytes = counter.to_bytes(8, 'big')
	
	# HMAC-SHA1
	hmac_digest = hmac.new(key, counter_bytes, hashlib.sha1).digest()
	
	# dynamic truncation
	offset = hmac_digest[-1] & 0x0F
	code_bytes = hmac_digest[offset:offset+4]
	
	code_int = int.from_bytes(code_bytes, 'big') & 0x7FFFFFFF
	otp = code_int % 1_000_000  # 6 dígitos
	return f"{otp:06d}"  # rellenar con ceros a la izquierda

def handle_key(file_path: str):
	print(f"Generando OTP desde: {file_path}")

	# 1. leer archivo cifrado
	with open(file_path, "rb") as f:
		encrypted = f.read()
	
	# 2. descifrar
	fernet = Fernet(FERNET_KEY)
	key_bytes = fernet.decrypt(encrypted)

	# 3. contador TOTP basado en tiempo
	counter = int(time.time()) // 30

	# 4. generar OTP
	otp = hotp(key_bytes, counter)

	# 5. imprimir
	print(f"OTP: {otp}")


import base64

def hex_to_base32(hex_key: str) -> str:
	key_bytes = bytes.fromhex(hex_key)
	return base64.b32encode(key_bytes).decode('utf-8')


def totp_uri(label: str, base32_key: str) -> str:
	return f"otpauth://totp/{label}?secret={base32_key}&digits=6&period=30"


import qrcode

def generate_qr(uri: str, filename: str = "otp_qr.png"):
	img = qrcode.make(uri)
	img.save(filename)
	print(f"QR code saved as {filename}")


import tkinter as tk
from tkinter import filedialog, messagebox

def gui():
    root = tk.Tk()
    root.title("ft_otp GUI")
    root.geometry("400x250")

    selected_file = tk.StringVar()

    # --- Selección de archivo ---
    tk.Label(root, text="Archivo seleccionado:").pack(pady=5)
    tk.Label(root, textvariable=selected_file, fg="blue").pack(pady=5)

    def select_file():
        path = filedialog.askopenfilename()
        if path:
            selected_file.set(path)

    tk.Button(root, text="Seleccionar archivo", command=select_file).pack(pady=5)

    # --- Acciones ---

    def do_generate():
        path = selected_file.get()
        if not path:
            messagebox.showerror("Error", "Selecciona un archivo primero")
            return
        try:
            handle_generate(path)
            messagebox.showinfo("OK", "Clave generada y cifrada (ft_otp.key)")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def do_key():
        path = selected_file.get()
        if not path:
            messagebox.showerror("Error", "Selecciona un archivo primero")
            return
        try:
            # reutilizamos tu lógica pero capturamos el OTP
            with open(path, "rb") as f:
                encrypted = f.read()

            fernet = Fernet(FERNET_KEY)
            key_bytes = fernet.decrypt(encrypted)

            counter = int(time.time()) // 30
            otp = hotp(key_bytes, counter)

            messagebox.showinfo("OTP", f"Código actual: {otp}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def do_qr():
        path = selected_file.get()
        if not path:
            messagebox.showerror("Error", "Selecciona un archivo primero")
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                hex_key = f.read().strip()

            base32_key = hex_to_base32(hex_key)
            uri = totp_uri("ft_otp:usuario", base32_key)
            generate_qr(uri)

            messagebox.showinfo("QR", "QR generado como otp_qr.png")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # --- Botones ---
    tk.Button(root, text="Generar clave (-g)", command=do_generate).pack(pady=5)
    tk.Button(root, text="Generar OTP (-k)", command=do_key).pack(pady=5)
    tk.Button(root, text="Generar QR (-q)", command=do_qr).pack(pady=5)

    tk.Button(root, text="Salir", command=root.destroy).pack(pady=10)

    root.mainloop()


# --- Función principal ---
def main():
	args = arg_parser()
	try:
		if args.gui:
			gui()  # GUI sola
		elif args.generate:
			handle_generate(args.generate)  # generar clave
			if args.qr:  # si también pidió QR
				# leer el archivo de texto con la clave hexadecimal
				with open(args.generate, "r", encoding="utf-8") as f:
					hex_key = f.read().strip()

				base32_key = hex_to_base32(hex_key)
				uri = totp_uri("ft_otp:usuario", base32_key)
				generate_qr(uri)
		elif args.key:
			handle_key(args.key)  # generar OTP desde clave cifrada
		else:
			# no debería llegar aquí, argparse ya obliga a una flag principal
			raise RuntimeError("No valid action specified")
	except Exception as e:
		print(f"{C.RED}ERROR:{C.RESET} {e}")
		raise SystemExit(1)

if __name__ == "__main__":
	main()