#!/usr/bin/env python3

import requests
import sys
import argparse
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
import os


#use: python3 spider.py -rlp 5 ./images/ http://books.toscrape.com/
#use: python3 spider.py -rlp 5 ./images/ https://giphy.com/
#use: python3 spider.py -h


"""

def arg_parser() -> argparse.Namespace:
	parser = argparse.ArgumentParser(description="spider program")

	parser.add_argument("-r", "--recursive", action="store_true", 
					 help="downloads images recursively")
	parser.add_argument("-l", "--level", type=int, default=5, 
					 help="max depth recursivity(default=5)")
	parser.add_argument("-p", "--path", type=str, default="./data/",
					 help="where to save the files")
	parser.add_argument("url", type=str, 
					 help="url of page to be scraped")
	
	args = parser.parse_args()

	print("Recursive:", args.recursive)
	print("Depth level:", args.level)
	print("Path:", args.path)
	print("URL:", args.url)
	return (args)


def save_image(abs_src, args):
	base_dir = args.path or "./data/"
	os.makedirs(base_dir, exist_ok=True)
	filename = os.path.basename(urlparse(abs_src).path)
	if not filename:  # URL sin nombre legible
		return
	dst = os.path.join(base_dir, filename)

	try:
		if os.path.exists(dst):
			print("Already exists:", dst)
			return
		with requests.get(abs_src, stream=True, timeout=10) as r:
			r.raise_for_status()
			with open(dst, "wb") as f:
				for chunk in r.iter_content(chunk_size=8192):
					if chunk:
						f.write(chunk)
		print("Saved:", dst)
	except requests.RequestException as e:
		print("Error downloading", abs_src, "->", e)


def find_all_images(args, response):
	# html = contenido de la página obtenido con requests
	soup = BeautifulSoup(response.text, "html.parser")
	# Buscar todas las etiquetas <img>
	imagenes = soup.find_all("img")
	# Choose extensions
	extensiones = (".jpg", ".jpeg", ".png", ".gif", ".bmp")
	
	images = []

	for img in imagenes:
		src = img.get("src")
		if not src:
			continue
		if not src.lower().endswith(extensiones):
			continue
		abs_src = urljoin(args.url, src)
		print(abs_src)
		images.append(abs_src)

	return images

def find_links(args, response, links):
	# html = contenido de la página obtenido con requests
	soup = BeautifulSoup(response.text, "html.parser")
	# Buscar todas las etiquetas <img>
	all_links = soup.find_all("a")

	for a in all_links:
		print(a)
		links.append(a)

	return links



def crawl_page(url, args, level, response, visited_urls):
    if level == 0 or url in visited_urls:
        return
    visited_urls.add(url)

    html = requests.get(url).text

    # 1️⃣ guardar imágenes
    for img_src in find_all_images(args, response):
        save_image(args, response)

    # 2️⃣ seguir enlaces
    for link in find_links(html, url, visited_urls):
        crawl_page(link, args, level-1, visited_urls)

def main():
	args = arg_parser()

	try:
		response = requests.get(args.url)
		response.raise_for_status()
		if response.status_code == 200:
			print("The page exists ✅")
		else:
			print(f"The page returned code {response.status_code} ⚠️")
	except requests.exceptions.RequestException as e:
		print("Error accessing page:", e)

	visited_urls = set()

	
	crawl_page(args.url, args, args.level, response, visited_urls)



	


if __name__ == "__main__":
	main()

"""

#!/usr/bin/env python3

import requests
import argparse
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
import os

# --- Colores ANSI ---
class C:
    BLUE = "\033[94m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    CYAN = "\033[96m"
    RESET = "\033[0m"

# --- Parser de argumentos ---
def arg_parser() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Spider program")
    parser.add_argument("-r", "--recursive", action="store_true",
                        help="downloads images recursively")
    parser.add_argument("-l", "--level", type=int, default=5,
                        help="max depth recursivity (default=5)")
    parser.add_argument("-p", "--path", type=str, default="./data/",
                        help="where to save the files")
    parser.add_argument("url", type=str,
                        help="URL of page to be scraped")
    args = parser.parse_args()

    print(f"{C.BLUE}--- SPIDER START ---{C.RESET}")
    print(f"{C.BLUE}URL:{C.RESET} {args.url}")
    print(f"{C.BLUE}DEPTH:{C.RESET} {args.level}")
    print(f"{C.BLUE}RECURSIVE:{C.RESET} {args.recursive}")
    print(f"{C.BLUE}PATH:{C.RESET} {args.path}\n")

    return args

# --- Guardar imagen ---
def save_image(abs_src, args):
    base_dir = args.path or "./data/"
    os.makedirs(base_dir, exist_ok=True)

    # NOMBRE ÚNICO
    safe_name = abs_src.replace("https://", "").replace("http://", "")
    safe_name = safe_name.replace("/", "_").replace("?", "_").replace("&", "_")
    filename = safe_name[-100:]

    dst = os.path.join(base_dir, filename)

    try:
        if os.path.exists(dst):
            print(f"{C.YELLOW}[SKIP]{C.RESET} Ya existe: {dst}")
            return

        with requests.get(abs_src, stream=True, timeout=10) as r:
            r.raise_for_status()
            with open(dst, "wb") as f:
                for chunk in r.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

        print(f"{C.GREEN}[SAVED]{C.RESET} {dst}")

    except requests.RequestException:
        print(f"{C.RED}[ERROR]{C.RESET} {abs_src}")

# --- Extraer imágenes ---
def find_all_images(base_url, response):
    soup = BeautifulSoup(response.text, "html.parser")
    extensiones = (".jpg", ".jpeg", ".png", ".gif", ".bmp")
    images = []

    for img in soup.find_all("img"):
        src = img.get("src")
        if not src:
            continue
        if not src.lower().endswith(extensiones):
            continue
        abs_src = urljoin(base_url, src)
        print(f"{C.CYAN}[IMG]{C.RESET} {abs_src}")
        images.append(abs_src)

    print(f"{C.BLUE}[INFO]{C.RESET} {len(images)} imágenes encontradas")
    return images

# --- Extraer enlaces ---
def find_links(base_url, response):
    soup = BeautifulSoup(response.text, "html.parser")
    links = []

    for a in soup.find_all("a", href=True):
        href = a.get("href")
        abs_href = urljoin(base_url, href)
        print(f"{C.BLUE}[LINK]{C.RESET} {abs_href}")
        links.append(abs_href)

    print(f"{C.BLUE}[INFO]{C.RESET} {len(links)} links encontrados")
    return links

# --- Crawl recursivo ---
def crawl_page(url, args, level, visited_urls):
    print(f"{C.CYAN}[CRAWL]{C.RESET} {url} | nivel={level}")

    if level == 0:
        print(f"{C.YELLOW}[STOP]{C.RESET} Nivel máximo alcanzado")
        return

    if url in visited_urls:
        print(f"{C.YELLOW}[SKIP]{C.RESET} Ya visitada: {url}")
        return

    visited_urls.add(url)

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"{C.RED}[ERROR]{C.RESET} No se pudo acceder: {url}")
        return

    # 1️⃣ Guardar imágenes
    for img_src in find_all_images(url, response):
        save_image(img_src, args)

    # 2️⃣ Seguir enlaces si la recursividad está activada
    if args.recursive and level > 1:
        for link in find_links(url, response):
            crawl_page(link, args, level-1, visited_urls)

# --- Función principal ---
def main():
    args = arg_parser()

    try:
        response = requests.get(args.url)
        response.raise_for_status()
        print(f"{C.GREEN}[OK]{C.RESET} La página existe ✅\n")
    except requests.RequestException as e:
        print(f"{C.RED}[ERROR]{C.RESET} Error accessing page: {e}")
        return

    visited_urls = set()
    crawl_page(args.url, args, args.level, visited_urls)

    print(f"\n{C.GREEN}--- SPIDER END ---{C.RESET}")

if __name__ == "__main__":
    main()