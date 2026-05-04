from flask import Flask, render_template, request, redirect, url_for, session, flash
import json
import os

app = Flask(__name__)
app.secret_key = "comercializadora_sur_2024"

# --- Cargar productos desde JSON (DAO) ---
def cargar_productos():
    ruta = os.path.join(os.path.dirname(__file__), "productos.json")
    with open(ruta, "r", encoding="utf-8") as f:
        return json.load(f)

# --- Página principal ---
@app.route("/")
def index():
    productos = cargar_productos()
    carrito = session.get("carrito", [])

    subtotal_general = sum(item["subtotal"] for item in carrito)
    iva_general      = sum(item["iva_monto"] for item in carrito)
    total_general    = sum(item["total"] for item in carrito)

    return render_template(
        "index.html",
        productos=productos,
        carrito=carrito,
        subtotal_general=subtotal_general,
        iva_general=iva_general,
        total_general=total_general,
    )

# --- Agregar producto al carrito ---
@app.route("/agregar", methods=["POST"])
def agregar():
    productos = cargar_productos()
    id_producto = int(request.form.get("productoSelect", 0))
    cantidad    = int(request.form.get("cantidadInput", 0))

    if cantidad <= 0:
        flash("Ingresa una cantidad válida.")
        return redirect(url_for("index"))

    producto = next((p for p in productos if p["id"] == id_producto), None)
    if not producto:
        flash("Producto no encontrado.")
        return redirect(url_for("index"))

    carrito = session.get("carrito", [])

    precio_unitario = producto["precio"]
    subtotal        = precio_unitario * cantidad
    iva_monto       = subtotal * producto["iva"]
    total           = subtotal + iva_monto

    # Revisar si el producto ya está en el carrito
    item_existente = next((i for i in carrito if i["id"] == id_producto), None)

    if item_existente:
        item_existente["cantidad"] += cantidad
        item_existente["subtotal"]  = item_existente["precio"] * item_existente["cantidad"]
        item_existente["iva_monto"] = item_existente["subtotal"] * item_existente["iva"]
        item_existente["total"]     = item_existente["subtotal"] + item_existente["iva_monto"]
    else:
        carrito.append({
            "id":       producto["id"],
            "nombre":   producto["nombre"],
            "cantidad": cantidad,
            "precio":   precio_unitario,
            "iva":      producto["iva"],
            "iva_monto": iva_monto,
            "subtotal": subtotal,
            "total":    total,
        })

    session["carrito"] = carrito
    return redirect(url_for("index"))

# --- Eliminar un item del carrito ---
@app.route("/eliminar/<int:index>")
def eliminar(index):
    carrito = session.get("carrito", [])
    if 0 <= index < len(carrito):
        carrito.pop(index)
    session["carrito"] = carrito
    return redirect(url_for("index"))

# --- Vaciar carrito completo ---
@app.route("/vaciar")
def vaciar():
    session["carrito"] = []
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)