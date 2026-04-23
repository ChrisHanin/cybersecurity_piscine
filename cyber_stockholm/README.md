# stockholm

Pequeno proyecto de cifrado/descifrado de ficheros en un entorno Docker.

## Requisitos
- Docker
- make

## Comando unico
```bash
make re
```
Este comando recompila imagen, recrea contenedor y abre shell dentro del contenedor.

## Uso del programa
Dentro del contenedor, muestra la ayuda con:
```bash
./stockholm.py -h
```

Salida esperada:
```text
usage: stockholm.py [-h] [-v] [-r] [-s]

Stockholm program

options:
	-h, --help     show this help message and exit
	-v, --version  shows the version
	-r, --reverse  decrypts the files
	-s, --silent   silences the output
```

## Directorio de trabajo
El script actua sobre `/home/infection` de forma recursiva.
