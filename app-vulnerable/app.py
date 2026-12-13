"""
App web deliberadamente vulnerable — objetivo de escaneo del pipeline OWASP.
Vulnerabilidad principal: A03:2021 Inyección (SQL Injection).

Dos modos (variable de entorno APP_MODE):
  - "vuln"   (por defecto): consultas SQL construidas por concatenación  -> VULNERABLE
  - "seguro"                : consultas parametrizadas + cabeceras de seguridad -> CORREGIDO

SOLO para un entorno de staging autorizado. No usar en producción.
"""
import os
import sqlite3
from flask import Flask, request, render_template, redirect, url_for, session, jsonify

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "database.db")
APP_MODE = os.environ.get("APP_MODE", "vuln").lower()   # "vuln" | "seguro"

app = Flask(__name__)
app.secret_key = "demo-clave-de-sesion"  # solo para la demostración


def get_db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


# -------------------------------------------------------------------------
# Cabeceras de seguridad: SEGUNDO hallazgo del proyecto.
# En modo "vuln" NO se envían (el escaneo pasivo de ZAP lo reporta).
# En modo "seguro" SÍ se envían (corrección + re-escaneo).
# -------------------------------------------------------------------------
@app.after_request
def cabeceras(resp):
    if APP_MODE == "seguro":
        resp.headers["Content-Security-Policy"] = "default-src 'self'"
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["Referrer-Policy"] = "no-referrer"
    return resp


# ============================  WEB  ======================================

@app.route("/")
def index():
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        usuario = request.form.get("usuario", "")
        clave = request.form.get("clave", "")
        con = get_db()
        cur = con.cursor()

        if APP_MODE == "seguro":
            # SEGURO: consulta parametrizada, la entrada nunca se mezcla con el SQL
            cur.execute(
                "SELECT * FROM usuarios WHERE usuario = ? AND clave = ?",
                (usuario, clave),
            )
        else:
            # VULNERABLE (A03): concatenación directa de la entrada del usuario
            query = (
                "SELECT * FROM usuarios WHERE usuario = '"
                + usuario + "' AND clave = '" + clave + "'"
            )
            cur.execute(query)

        fila = cur.fetchone()
        con.close()
        if fila:
            session["usuario"] = fila["usuario"]
            return redirect(url_for("panel"))
        error = "Credenciales inválidas."
    return render_template("login.html", error=error, modo=APP_MODE)


@app.route("/panel")
def panel():
    if "usuario" not in session:
        return redirect(url_for("login"))
    q = request.args.get("q")
    resultados = None
    if q is not None:
        con = get_db()
        cur = con.cursor()
        if APP_MODE == "seguro":
            # SEGURO: parametrizado
            cur.execute(
                "SELECT nombre, precio FROM productos WHERE nombre LIKE ?",
                ("%" + q + "%",),
            )
        else:
            # VULNERABLE (A03): concatenación en la cláusula LIKE
            query = (
                "SELECT nombre, precio FROM productos WHERE nombre LIKE '%"
                + q + "%'"
            )
            cur.execute(query)
        resultados = cur.fetchall()
        con.close()
    return render_template(
        "panel.html", usuario=session["usuario"], q=q,
        resultados=resultados, modo=APP_MODE,
    )


@app.route("/buscar")
def buscar():
    # Atajo de búsqueda sin iniciar sesión, mismo punto de inyección (GET ?q=)
    q = request.args.get("q", "")
    con = get_db()
    cur = con.cursor()
    if APP_MODE == "seguro":
        cur.execute(
            "SELECT nombre, precio FROM productos WHERE nombre LIKE ?",
            ("%" + q + "%",),
        )
    else:
        query = "SELECT nombre, precio FROM productos WHERE nombre LIKE '%" + q + "%'"
        cur.execute(query)
    filas = [dict(r) for r in cur.fetchall()]
    con.close()
    return render_template("panel.html", usuario=None, q=q,
                           resultados=filas, modo=APP_MODE)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ============================  API  ======================================

@app.route("/api/login", methods=["POST"])
def api_login():
    datos = request.get_json(silent=True) or {}
    usuario = str(datos.get("usuario", ""))
    clave = str(datos.get("clave", ""))
    con = get_db()
    cur = con.cursor()
    if APP_MODE == "seguro":
        cur.execute(
            "SELECT usuario, rol FROM usuarios WHERE usuario = ? AND clave = ?",
            (usuario, clave),
        )
    else:
        # VULNERABLE (API2/A03): concatenación en el endpoint de la API
        query = (
            "SELECT usuario, rol FROM usuarios WHERE usuario = '"
            + usuario + "' AND clave = '" + clave + "'"
        )
        cur.execute(query)
    fila = cur.fetchone()
    con.close()
    if fila:
        return jsonify({"autenticado": True, "usuario": fila["usuario"],
                        "rol": fila["rol"]})
    return jsonify({"autenticado": False}), 401


@app.route("/api/productos", methods=["GET"])
def api_productos():
    nombre = request.args.get("nombre", "")
    con = get_db()
    cur = con.cursor()
    if APP_MODE == "seguro":
        cur.execute(
            "SELECT nombre, precio FROM productos WHERE nombre LIKE ?",
            ("%" + nombre + "%",),
        )
    else:
        # VULNERABLE (A03): concatenación en el parámetro de consulta
        query = ("SELECT nombre, precio FROM productos WHERE nombre LIKE '%"
                 + nombre + "%'")
        cur.execute(query)
    filas = [dict(r) for r in cur.fetchall()]
    con.close()
    return jsonify(filas)


@app.route("/health")
def health():
    return jsonify({"estado": "ok", "modo": APP_MODE})


if __name__ == "__main__":
    print(f"Arrancando en modo: {APP_MODE.upper()}")
    # host 0.0.0.0 para poder escanearla desde ZAP en staging
    app.run(host="0.0.0.0", port=5000, debug=False)
