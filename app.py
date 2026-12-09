import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector

app = Flask(__name__)
CORS(app)

db_config = {
    'host': os.environ.get('DB_HOST', 'muraliaai-muralia-a.e.aivencloud.com'),
    'port': int(os.environ.get('DB_PORT', 14915)),
    'user': os.environ.get('DB_USER', 'avnadmin'),
    'password': os.environ.get('DB_PASSWORD', ''),
    'database': os.environ.get('DB_NAME', 'defaultdb'),
    'ssl_disabled': False
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

# --- RUTAS DE LA API ---

@app.route('/api/murales', methods=['GET'])
def get_murales():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM murales ORDER BY id_mural DESC")
        murales = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(murales), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/murales', methods=['POST'])
def create_mural():
    try:
        data = request.get_json()
        conn = get_db_connection()
        cursor = conn.cursor()
        sql = """
            INSERT INTO murales (id_usuario, titulo, artista_crew, ubicacion_texto, latitud, longitud, imagen_url, estatus)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        valores = (
            data.get('id_usuario'),
            data.get('titulo'),
            data.get('artista_crew'),
            data.get('ubicacion_texto'),
            data.get('latitud'),
            data.get('longitud'),
            data.get('imagen_url'),
            data.get('estatus', 'pendiente')
        )
        cursor.execute(sql, valores)
        conn.commit()
        nuevo_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return jsonify({"mensaje": "Mural propuesto correctamente", "id_mural": nuevo_id}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/murales/<int:id_mural>/aprobar', methods=['PUT'])
def aprobar_mural(id_mural):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE murales SET estatus = 'aprobado' WHERE id_mural = %s", (id_mural,))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"mensaje": "Mural aprobado"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/murales/<int:id_mural>', methods=['DELETE'])
def delete_mural(id_mural):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM murales WHERE id_mural = %s", (id_mural,))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"mensaje": "Mural eliminado"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/usuarios/registro', methods=['POST'])
def registrar_usuario():
    try:
        data = request.get_json()
        conn = get_db_connection()
        cursor = conn.cursor()
        sql = "INSERT INTO usuarios (nombre_tag, email, password_hash, rol) VALUES (%s, %s, %s, %s)"
        valores = (data.get('nombre_tag'), data.get('email'), data.get('password'), data.get('rol', 'aficionado'))
        cursor.execute(sql, valores)
        conn.commit()
        nuevo_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return jsonify({"mensaje": "Usuario registrado", "id_usuario": nuevo_id}), 201
    except mysql.connector.IntegrityError:
        return jsonify({"error": "El tag o correo ya está registrado"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/usuarios/login', methods=['POST'])
def login_usuario():
    try:
        data = request.get_json()
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id_usuario, nombre_tag, email, rol, nivel_puntos FROM usuarios WHERE email = %s AND password_hash = %s", (data.get('email'), data.get('password')))
        usuario = cursor.fetchone()
        cursor.close()
        conn.close()
        if usuario:
            return jsonify(usuario), 200
        return jsonify({"error": "Credenciales incorrectas"}), 401
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/usuarios/<int:id_usuario>', methods=['DELETE'])
def delete_usuario(id_usuario):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM usuarios WHERE id_usuario = %s", (id_usuario,))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"mensaje": "Cuenta eliminada"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/comentarios', methods=['POST'])
def add_comentario():
    try:
        data = request.get_json()
        conn = get_db_connection()
        cursor = conn.cursor()
        sql = "INSERT INTO comentarios (id_mural, id_usuario, texto) VALUES (%s, %s, %s)"
        cursor.execute(sql, (data.get('id_mural'), data.get('id_usuario'), data.get('texto')))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"mensaje": "Comentario agregado"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/comentarios/<int:id_comentario>', methods=['DELETE'])
def delete_comentario(id_comentario):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM comentarios WHERE id_comentario = %s", (id_comentario,))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"mensaje": "Comentario eliminado"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    datos = request.get_json()
    password_ingresada = datos.get('password', '')
    password_real = os.environ.get('ADMIN_PASSWORD')

    if password_real and password_ingresada == password_real:
        return jsonify({"status": "ok", "mensaje": "Acceso concedido"}), 200
    else:
        return jsonify({"status": "error", "mensaje": "Contraseña incorrecta"}), 401

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
