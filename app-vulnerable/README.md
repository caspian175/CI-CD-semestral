# App vulnerable — objetivo de escaneo (OWASP A03: Inyección / SQL Injection)

Aplicación web **deliberadamente vulnerable** que sirve como objetivo del pipeline de
escaneo OWASP del proyecto semestral. Está hecha con **Python + Flask + SQLite** y expone
la misma lógica por dos vías para cubrir ambos marcos del proyecto:

- **Web** → clasificable con **OWASP Web Top 10 2021** (lo escanea OWASP ZAP).
- **API REST** (con `openapi.yaml`) → clasificable con **OWASP API Security Top 10 2023**
  (lo escanea OWASP ZAP usando la especificación OpenAPI).

> ⚠️ **Solo para staging autorizado.** No desplegar en producción ni en un servidor público.

---

## Vulnerabilidad principal: A03:2021 — Inyección (SQL Injection)

El código arma las consultas SQL **concatenando** la entrada del usuario, en lugar de usar
consultas parametrizadas. Eso permite inyectar SQL para evadir la autenticación y extraer
datos de la base.

Puntos de inyección:

| Vía | Endpoint | Parámetro |
|---|---|---|
| Web | `POST /login` | `usuario`, `clave` |
| Web | `GET /buscar` | `q` |
| API | `POST /api/login` | `usuario`, `clave` (JSON) |
| API | `GET /api/productos` | `nombre` |

### Segundo hallazgo (para la corrección exigida por el proyecto)
La app también se despliega **sin cabeceras de seguridad** (CSP, X-Content-Type-Options,
etc.), que el escaneo pasivo de ZAP reporta. Es el segundo hallazgo que se corrige y se
re-escanea. Ver `MODO SEGURO` más abajo.

---

## Cómo ejecutarla

```bash
cd app-vulnerable
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python init_db.py           # crea database.db con datos de prueba
python app.py               # arranca en http://127.0.0.1:5000  (modo vulnerable)
```

Usuarios de prueba (en `schema.sql`): `admin`, `ana`, `luis` (sus claves están en la BD).

## Cómo demostrar la inyección (ejemplos)

**Login web / API — evadir autenticación.** En el campo `usuario` escribe:

```
admin' --
```

(con cualquier clave). La consulta queda `... WHERE usuario = 'admin' --' AND clave = '...'`
y el `--` comenta el resto, entrando como admin sin saber la contraseña.

O en `clave`:

```
' OR '1'='1
```

**Extraer datos (UNION) por la búsqueda:**

```
GET /buscar?q=x' UNION SELECT usuario, clave FROM usuarios --
```

Devuelve los usuarios y sus claves junto a los productos.

**Por la API:**

```bash
curl "http://127.0.0.1:5000/api/productos?nombre=x' UNION SELECT usuario, clave FROM usuarios --"
curl -X POST http://127.0.0.1:5000/api/login -H "Content-Type: application/json" \
     -d '{"usuario":"admin'\'' --","clave":"loquesea"}'
```

---

## MODO SEGURO (la corrección + re-escaneo)

La misma app corre en modo seguro con una variable de entorno. En modo seguro usa
**consultas parametrizadas** (adiós SQLi) y añade **cabeceras de seguridad**:

```bash
APP_MODE=seguro python app.py
```

Flujo del entregable "hallazgo corregido": escaneas en modo `vuln` (aparece la SQLi y la
alerta de cabeceras) → cambias a modo `seguro` → vuelves a escanear → los hallazgos ya no
aparecen. La diferencia de código está marcada en `app.py` con comentarios `# VULNERABLE`
y `# SEGURO`.

---

## Archivos

```
app-vulnerable/
├── app.py            # la aplicación (modos: vuln / seguro)
├── init_db.py        # crea y llena la base de datos
├── schema.sql        # tablas y datos de prueba
├── openapi.yaml      # especificación de la API (para el escaneo de API)
├── requirements.txt
├── Dockerfile        # para desplegar en staging / escanear con ZAP
└── templates/        # login.html, panel.html
```
