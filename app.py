
from flask import Flask, render_template, request, redirect, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "control_visitas_secret"

DB = "visitas.db"

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute('''
    CREATE TABLE IF NOT EXISTS visitas(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        residente TEXT,
        andador TEXT,
        edificio TEXT,
        interior TEXT,
        visitante TEXT,
        placas TEXT,
        motivo TEXT
    )
    ''')

    c.execute('''
    CREATE TABLE IF NOT EXISTS usuarios(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario TEXT,
        password TEXT
    )
    ''')

    c.execute("SELECT * FROM usuarios WHERE usuario='admin'")
    if not c.fetchone():
        c.execute("INSERT INTO usuarios (usuario,password) VALUES ('admin','1234')")

    conn.commit()
    conn.close()

init_db()

def get_db():
    return sqlite3.connect(DB)

@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        usuario = request.form["usuario"]
        password = request.form["password"]

        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT * FROM usuarios WHERE usuario=? AND password=?", (usuario,password))
        user = c.fetchone()
        conn.close()

        if user:
            session["usuario"] = usuario
            return redirect("/panel")

    return render_template("login.html")

@app.route("/panel")
def panel():
    if "usuario" not in session:
        return redirect("/")

    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM visitas")
    visitas = c.fetchall()
    conn.close()

    return render_template("panel.html", visitas=visitas)

@app.route("/guardar", methods=["POST"])
def guardar():
    if "usuario" not in session:
        return redirect("/")

    datos = (
        request.form["residente"],
        request.form["andador"],
        request.form["edificio"],
        request.form["interior"],
        request.form["visitante"],
        request.form["placas"],
        request.form["motivo"]
    )

    conn = get_db()
    c = conn.cursor()

    c.execute('''
    INSERT INTO visitas
    (residente,andador,edificio,interior,visitante,placas,motivo)
    VALUES (?,?,?,?,?,?,?)
    ''', datos)

    conn.commit()
    conn.close()

    return redirect("/panel")

@app.route("/eliminar/<int:id>")
def eliminar(id):
    conn = get_db()
    c = conn.cursor()
    c.execute("DELETE FROM visitas WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/panel")

@app.route("/logout")
def logout():
    session.pop("usuario", None)
    return redirect("/")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
