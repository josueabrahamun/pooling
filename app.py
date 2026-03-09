import time
from flask import Flask, render_template_string
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

app = Flask(__name__)

# CONFIGURACIÓN DE LA BASE DE DATOS
# Esta es la conexión a PostgreSQL en Render
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://db_pooling_user:hxFqamgUKuUmUBRpsZyzzh9Lb9VI9QBP@dpg-d6la0jnafjfc73f95iig-a.oregon-postgres.render.com/db_pooling' 
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Aquí definimos el límite del connection pool
# La idea es que solo haya pocas conexiones disponibles
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    "pool_size": 5,          # Solo permitimos 5 conexiones al mismo tiempo
    "max_overflow": 0,       # No dejamos que se creen conexiones extra
    "pool_timeout": 5        # Si no hay conexiones libres, espera 5 segundos antes de fallar
}

db = SQLAlchemy(app)

# HTML directamente dentro del backend para no usar archivos aparte
HTML_LAB = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Laboratorio de Pooling</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body class="container mt-5">
    <h1 class="text-center mb-4">Dashboard de Connection Pooling</h1>
    
    <div class="row">
        <div class="col-md-6">
            <div class="card shadow p-4">
                <h3>Control de Optimización</h3>
                <p>Sirve para probar qué tan rápido responde el servidor.</p>
                <a href="/fast" class="btn btn-success w-100 mb-2">Consulta Rápida (Usa el Pool)</a>
                <a href="/slow" class="btn btn-warning w-100">Consulta Lenta (Simula Carga)</a>
            </div>
        </div>
        
        <div class="col-md-6">
            <div class="card shadow p-4">
                <h3>Estado del Pool</h3>
                <div class="alert alert-danger">
                    Límite del Pool: <strong>5 Conexiones Máximas</strong>
                </div>
                <p>Si se ocupan todas las conexiones al mismo tiempo, el servidor puede tardar más o incluso mostrar un error.</p>
            </div>
        </div>
    </div>

    {% if tiempo %}
    <div class="alert alert-info mt-4 text-center">
        Resultado: La consulta tardó <strong>{{ tiempo }}</strong> segundos.
    </div>
    {% endif %}
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_LAB)

# Ruta rápida: usa el pool normalmente
@app.route("/fast")
def fast_route():
    inicio = time.time()
    try:
        db.session.execute(text("SELECT 1"))
        db.session.commit()
        fin = time.time()
        return render_template_string(HTML_LAB, tiempo=round(fin - inicio, 4))
    except Exception as e:
        return f"<h1>Error de Pool: El servidor está saturado</h1><p>{str(e)}</p>", 503

# Ruta lenta: simula que la conexión se queda ocupada un rato
# Esto ayuda a ver qué pasa cuando varias peticiones usan el pool al mismo tiempo
@app.route("/slow")
def slow_route():
    inicio = time.time()
    try:
        db.session.execute(text("SELECT 1"))
        time.sleep(2)  # dejamos la conexión ocupada 2 segundos
        db.session.commit()
        fin = time.time()
        return render_template_string(HTML_LAB, tiempo=round(fin - inicio, 4))
    except Exception as e:
        return "El pool se quedó sin conexiones disponibles.", 503

if __name__ == "__main__":
    app.run(debug=True)