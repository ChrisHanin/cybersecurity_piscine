# Vaccine — SQL Injection Discovery & Exploitation Tool

**Vaccine** es una suite de pruebas de penetración automatizada orientada a descubrir, confirmar y explotar vulnerabilidades de SQL Injection (SQLi) en aplicaciones web. El proyecto incluye tanto la herramienta ofensiva (`vaccine.py`) como varios servicios vulnerables listos para practicar (SQLite, PostgreSQL y DVWA), todo orquestado con Docker.

## Tabla de contenidos
1. Objetivo y alcance
2. Arquitectura del laboratorio
3. Flujo interno de la herramienta
4. Técnicas de detección y explotación
5. Extracción de datos (incluye Blind SQLi)
6. Servicios vulnerables incluidos
7. Uso rápido
8. Salida y registros
9. Buenas prácticas y limitaciones

## 1) Objetivo y alcance
- Diseñar un “auditor” automático que pruebe parámetros web con múltiples vectores SQLi.
- Confirmar el motor de base de datos antes de disparar payloads específicos.
- Extraer información de forma controlada, incluyendo escenarios blind (boolean-based) donde no hay mensajes de error visibles.
- Proveer un laboratorio reproducible con targets reales: SQLite (Flask), PostgreSQL (Flask + psycopg2) y DVWA.

## 2) Arquitectura del laboratorio
- `docker-compose.yaml` levanta cuatro servicios:
  - `dvwa` en `http://localhost:8080` (imagen vulnerables/web-dvwa).
  - `sqlite_app` en `http://localhost:5000/test?id=…` (Flask + SQLite, inyección directa en la query).
  - `postgres_db` (contenedor de Postgres con datos iniciales).
  - `postgres_app` en `http://localhost:5001/test?id=…` (Flask + psycopg2, consulta vulnerable con f-string).
- `Makefile` expone atajos: `make up`, `make down`, `make re`, `make logs`, `make clean`.
- Los scripts de los targets están en `sqlite_target/app.py` y `postgres_target/app.py`; el esquema de Postgres se carga desde `postgres_target/init.sql`.

## 3) Flujo interno de la herramienta (`vaccine.py`)
- **Parsing de argumentos:** soporta `-o/--file` para definir archivo de resultados, `-X/--request` (GET/POST) y `-H/--header` repetible para headers personalizados.
- **Sesión autenticada:** inicia una sesión HTTP, aplica headers custom y, si se apunta a DVWA, realiza login automático en `/login.php` usando el token CSRF.
- **Escritura de metadatos:** `write_header` guarda fecha, URL objetivo, método y headers usados en el archivo de salida.
- **Enumeración de parámetros:** `extract_params` localiza los parámetros de la query string y los procesa uno a uno.
- **Fingerprinting temprano:** `detect_db_engine` intenta identificar el motor antes de lanzar pruebas, para ajustar payloads.
- **Batería de tests por parámetro:** boolean-based, error-based, time-based, union-based y ataques en cabeceras HTTP.
- **Extracción condicionada al motor:** caminos específicos para MySQL/MariaDB, PostgreSQL y SQLite; se evita extraer si no se detecta motor.

## 4) Técnicas de detección y explotación
- **Detección de motor (fingerprinting):**
  - PostgreSQL: búsqueda de errores `psycopg2`, casteo `::text`, o `current_database()` vía UNION.
  - MySQL/MariaDB: `database()` en UNION, errores de `updatexml/extractvalue`.
  - SQLite: lecturas desde `sqlite_master`, `sqlite_version()` y errores característicos.
- **Boolean-based:** `test_boolean_sqli` compara respuestas “true” vs “false” por longitud de contenido. Útil cuando no hay mensajes de error.
- **Error-based:** `test_error_based_sqli` fuerza conversiones inválidas (CAST en Postgres, updatexml/extractvalue en MySQL) y busca firmas de error.
- **Time-based:** `test_time_based_sqli` usa retardos (`pg_sleep`, `SLEEP`, `WAITFOR DELAY`) y compara tiempos con una línea base.
- **Union-based:** `detect_union_cols` encuentra el número de columnas; luego se genera un UNION SELECT con nulls para confirmar inyección.
- **Header-based:** `test_header_sqli` replica el boolean-based en cabeceras (`User-Agent`, `X-Forwarded-For`, `Referer`).

## 5) Extracción de datos (incluye Blind SQLi)
- **MySQL/MariaDB – Blind SQLi (boolean-based):**
  - Aunque la función se llama `extract_db_name_boolean`, también se usa para extraer tablas (`extract_tables_boolean`), columnas (`extract_columns_boolean`) y datos (`dump_table_boolean`), todas basadas en comparar longitud de respuesta true/false. Es el motor principal de extracción “a ciegas” incluso cuando el nombre de la función no explicita “blind”.
  - Flujo: se calculan baselines true/false, luego se interroga carácter a carácter (`SUBSTRING(...)='c'`) y se decide por la diferencia de longitud. Se itera sobre nombre de BD, tablas (`information_schema.tables`), columnas (`information_schema.columns`) y luego filas de cada tabla.
- **PostgreSQL – UNION controlado:**
  - `extract_db_name_postgres` prueba diferentes cantidades de columnas con `current_database()` casteado a texto.
  - `extract_tables_postgres` y `extract_columns_postgres` usan `information_schema` con `CAST(NULL AS TEXT)` para evitar errores de tipos.
  - `dump_table_postgres` concatena columnas con `||'|'||` y las captura desde la respuesta del servidor.
- **SQLite – UNION + sqlite_master:**
  - `extract_sqlite_version` y `extract_tables_sqlite` consultan `sqlite_master` con el número de columnas correcto para la UNION.
  - `extract_columns_sqlite` parsea la sentencia `CREATE TABLE` obtenida desde `sqlite_master.sql`.
  - `dump_table_sqlite` concatena columnas con `||` y separador `|` para reconstruir filas.

## 6) Servicios vulnerables incluidos
- **DVWA (`http://localhost:8080`):** laboratorio completo con múltiples niveles. El script incluye login automático para facilitar pruebas.
- **SQLite target (`http://localhost:5000/test?id=...`):** `sqlite_target/app.py` construye la query con un f-string sin sanitizar: `SELECT * FROM users WHERE id = '{input}'`.
- **PostgreSQL target (`http://localhost:5001/test?id=...`):** `postgres_target/app.py` usa `psycopg2` pero inserta `id` directamente en `SELECT username FROM users WHERE id={user_id}`.

## 7) Uso rápido
1. Preparar dependencias locales (solo la herramienta):
   ```bash
   pip install requests colorama
   ```
2. Levantar el laboratorio:
   ```bash
   make up
   # o, si ya corría algo: make re
   ```
3. Probar contra SQLite:
   ```bash
   ./vaccine.py "http://localhost:5000/test?id=1" -o data.txt
   ```
4. Probar contra PostgreSQL:
   ```bash
   ./vaccine.py "http://localhost:5001/test?id=1" -o postgres.txt
   ```
5. Probar DVWA en modo GET o POST (ejemplo boolean-based):
   ```bash
   ./vaccine.py -X GET "http://localhost:8080/vulnerabilities/sqli/?id=1&Submit=Submit"
   ./vaccine.py -X POST "http://localhost:8080/vulnerabilities/sqli/?id=1&Submit=Submit"
   ```
6. Incluir headers personalizados (se aplican a toda la sesión):
   ```bash
   ./vaccine.py -H "User-Agent: Mozilla/5.0" -H "X-Forwarded-For: 127.0.0.1" "http://localhost:5001/test?id=1"
   ```

## 8) Salida y registros
- Por defecto, los resultados se guardan en `./default.txt` (o el archivo indicado con `-o`).
- Cada escaneo incluye un encabezado con fecha, URL, método y headers usados, seguido de bloques por parámetro.
- Los hallazgos se etiquetan como `[VULNERABLE]` o `[SAFE]` con el método (BOOLEAN, ERROR, TIME, UNION, HEADER) y el payload usado.
- Las secciones de extracción agregan `[DATA]`, `[TABLE]`, `[COLUMN]` y `[ROW]` con los valores reconstruidos.

## 9) Buenas prácticas y limitaciones
- El motor de Blind SQLi se basa en diferencias de longitud; si las respuestas true/false son casi idénticas, la extracción se detiene para evitar falsos positivos.
- Los payloads de retardo usan 5 segundos; en entornos lentos puede requerir ajuste.
- Para DVWA, asegúrate de haber corrido `/setup.php` → “Create / Reset Database” y de fijar el nivel de seguridad (ej. “low”).
- La detección de motor intenta de 1 a 5 columnas en UNION; si la aplicación tiene filtros adicionales, puede requerir adaptar los payloads.
- Los dumps están limitados para no bloquear los targets (ej. 20 tablas SQLite, 15 tablas Postgres, 5 tablas MySQL en error-based).

---

¡Disfruta rompiendo cosas de forma controlada y aprendiendo cómo protegerlas después!
