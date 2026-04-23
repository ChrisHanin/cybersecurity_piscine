#!/usr/bin/env python3
import sys
import piexif
from PIL import Image
import os

# python3 scorpion.py ~/Downloads/chanin_2.jpg  

# faltan los with
# --- Colores ANSI ---
class C:
    BLUE = "\033[94m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    CYAN = "\033[96m"
    RESET = "\033[0m"

# --- Parse argumentos ---
def parse_arg() -> list:
    extensiones = (".jpg", ".jpeg", ".png", ".gif", ".bmp")
    args = sys.argv[1:]

    if not args:
        print(f"{C.RED}[ERROR]{C.RESET} Debes pasar al menos una URL como argumento")
        sys.exit(1)
        
    urls_validas = []
      
    for url in args:
        if url.lower().endswith(extensiones):
            urls_validas.append(url)
        else:
            print(f"{C.RED}[ERROR]{C.RESET} La URL no tiene una extensión válida: {url}")
            
    if urls_validas:
        print(f"{C.GREEN}[OK]{C.RESET} URLs válidas:")
        for u in urls_validas:
            print(f"{C.CYAN}- {u}{C.RESET}")
        return urls_validas
    else:
        print(f"{C.YELLOW}[INFO]{C.RESET} No hay URLs válidas")
        sys.exit(1)

# --- Funciones para JPEG ---
def mostrar_exif_jpeg(path):
    if not os.path.exists(path):
        print(f"[ERROR] Archivo no encontrado: {path}")
        return

    exif_dict = piexif.load(path)
    if not any(exif_dict.values()):
        print("[INFO] No hay EXIF en esta imagen")
        return

    print(f"{C.GREEN}[INFO]{C.RESET} Metadatos EXIF de {path}:")
    for ifd, content in exif_dict.items():
        print(f"  {C.CYAN}IFD{C.RESET}: {ifd}")
        if ifd == "thumbnail":
            if content:
                print(f"    {C.CYAN}[thumbnail]{C.RESET} tamaño: {len(content)} bytes")
            else:
                print(f"    {C.YELLOW}[INFO]{C.RESET} thumbnail: none")
            continue
        for tag, value in content.items():
            tag_name = piexif.TAGS.get(ifd, {}).get(tag, {}).get("name", str(tag))
            if isinstance(value, bytes):
                try:
                    value = value.decode("utf-8", errors="replace")
                except Exception:
                    pass
            print(f"    {C.CYAN}{tag_name}{C.RESET}: {value}")

def editar_exif_jpeg(path, ifd, tag, nuevo_valor):
    exif_dict = piexif.load(path)
    if ifd not in exif_dict or tag not in exif_dict[ifd]:
        print("[WARN] Tag no encontrado, se añadirá nuevo")
    exif_dict[ifd][tag] = nuevo_valor
    exif_bytes = piexif.dump(exif_dict)
    piexif.insert(exif_bytes, path)
    print(f"[OK] EXIF actualizado en {path}")

def borrar_exif_jpeg(path):
    piexif.remove(path)
    print(f"[OK] Todos los metadatos eliminados de {path}")

# --- Funciones para otros formatos ---
def mostrar_metadata_general(path):
    if not os.path.exists(path):
        print(f"[ERROR] Archivo no encontrado: {path}")
        return
    try:
        img = Image.open(path)
        print(f"[INFO] Metadatos básicos de {path}:")
        for k, v in img.info.items():
            print(f"  {k}: {v}")
    except Exception as e:
        print(f"[ERROR] No se pudo leer metadata: {e}")

def borrar_metadata_general(path):
    try:
        img = Image.open(path)
        data = list(img.getdata())
        new_img = Image.new(img.mode, img.size)
        new_img.putdata(data)
        new_img.save(path)
        print(f"[OK] Metadata eliminada (general) de {path}")
    except Exception as e:
        print(f"[ERROR] No se pudo eliminar metadata: {e}")

# --- Función principal ---
def main():
    urls_validas = parse_arg()

    for u in urls_validas:
        if u.lower().endswith((".jpg", ".jpeg")):
            # JPEG: EXIF completo
            mostrar_exif_jpeg(u)
            editar_exif_jpeg(u, "0th", 271, b"Chris")  # Cambiar Make
            mostrar_exif_jpeg(u)
            # borrar_exif_jpeg(u)
        else:
            # Otros formatos: metadata general con Pillow
            mostrar_metadata_general(u)
            # borrar_metadata_general(u)

if __name__ == "__main__":
    main()
    

# con interfaz grafico
'''
#!/usr/bin/env python3
import piexif
from PIL import Image
import os
import tkinter as tk
from tkinter import filedialog, messagebox

# --- Funciones EXIF ---
def obtener_exif_legible(path):
    if not os.path.exists(path):
        return "Archivo no encontrado"

    try:
        exif_dict = piexif.load(path)
    except Exception:
        return "No hay EXIF o formato no compatible"

    if not any(exif_dict.values()):
        return "No hay EXIF"

    resultado = f"Metadatos EXIF de {path}:\n\n"

    for ifd, content in exif_dict.items():
        resultado += f"[{ifd}]\n"

        if ifd == "thumbnail":
            if content:
                resultado += f"  thumbnail: {len(content)} bytes\n"
            else:
                resultado += "  thumbnail: none\n"
            continue

        for tag, value in content.items():
            tag_name = piexif.TAGS.get(ifd, {}).get(tag, {}).get("name", str(tag))
            if isinstance(value, bytes):
                try:
                    value = value.decode("utf-8", errors="replace")
                except:
                    pass
            resultado += f"  {tag_name}: {value}\n"

    return resultado


def editar_make(path):
    try:
        exif_dict = piexif.load(path)
        exif_dict["0th"][271] = b"Chris"  # Make
        exif_bytes = piexif.dump(exif_dict)
        piexif.insert(exif_bytes, path)
        return "Make cambiado a Chris"
    except Exception as e:
        return f"Error editando EXIF: {e}"


def borrar_exif(path):
    try:
        piexif.remove(path)
        return "EXIF eliminado"
    except Exception as e:
        return f"Error borrando EXIF: {e}"


def metadata_general(path):
    try:
        img = Image.open(path)
        texto = "Metadata básica:\n\n"
        for k, v in img.info.items():
            texto += f"{k}: {v}\n"
        return texto if img.info else "No hay metadata"
    except Exception as e:
        return f"Error: {e}"


# --- GUI ---
class App:
    def __init__(self, root):
        self.root = root
        self.root.title("EXIF Viewer")

        self.file_path = None

        # Botones
        tk.Button(root, text="Seleccionar imagen", command=self.cargar).pack(pady=5)
        tk.Button(root, text="Mostrar metadata", command=self.mostrar).pack(pady=5)
        tk.Button(root, text="Editar Make -> Chris", command=self.editar).pack(pady=5)
        tk.Button(root, text="Borrar metadata", command=self.borrar).pack(pady=5)

        # Caja de texto
        self.text = tk.Text(root, width=80, height=25)
        self.text.pack(padx=10, pady=10)

    def cargar(self):
        self.file_path = filedialog.askopenfilename()
        if self.file_path:
            messagebox.showinfo("OK", f"Archivo cargado:\n{self.file_path}")

    def mostrar(self):
        if not self.file_path:
            return
        
        self.text.delete(1.0, tk.END)

        if self.file_path.lower().endswith((".jpg", ".jpeg")):
            contenido = obtener_exif_legible(self.file_path)
        else:
            contenido = metadata_general(self.file_path)

        self.text.insert(tk.END, contenido)

    def editar(self):
        if not self.file_path:
            return
        msg = editar_make(self.file_path)
        messagebox.showinfo("Resultado", msg)

    def borrar(self):
        if not self.file_path:
            return
        msg = borrar_exif(self.file_path)
        messagebox.showinfo("Resultado", msg)


# --- MAIN ---
if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
'''