from flask import Flask, render_template, request, redirect, url_for, jsonify
import pymysql
from datetime import datetime

app = Flask(__name__)

# Configuración de la base de datos
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'root',
    'database': 'registro_atrasos'  # Cambia por el nombre de tu BD
}

def get_db_connection():
    return pymysql.connect(**DB_CONFIG)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/estudiantes')
def listar_estudiantes():
    conn = get_db_connection()
    cursor = conn.cursor(cursor=pymysql.cursors.DictCursor)
    cursor.execute("SELECT * FROM estudiantes")
    estudiantes = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('estudiantes.html', estudiantes=estudiantes)

@app.route('/atrasos')
def listar_atrasos():
    conn = get_db_connection()
    cursor = conn.cursor(cursor=pymysql.cursors.DictCursor)
    
    cursor.execute('''
        SELECT a.*, e.nombre, e.apellido, e.curso, e.rut 
        FROM atrasos a 
        JOIN estudiantes e ON a.estudiante = e.id 
        ORDER BY a.hora_llegada DESC
    ''')
    atrasos = cursor.fetchall()
    
    cursor.close()
    conn.close()
    return render_template('atrasos.html', atrasos=atrasos)

@app.route('/registrar-atraso', methods=['GET', 'POST'])
def registrar_atraso():
    if request.method == 'POST':
        estudiante_id = request.form['estudiante_id']
        motivo = request.form['motivo']
        justificado = 1 if request.form.get('justificado') else 0
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO atrasos (hora_llegada, estudiante, motivo, justificado) VALUES (%s, %s, %s, %s)",
            (datetime.now(), estudiante_id, motivo, justificado)
        )
        conn.commit()
        cursor.close()
        conn.close()
        
        return redirect(url_for('listar_atrasos'))
    
    # GET: Mostrar formulario
    conn = get_db_connection()
    cursor = conn.cursor(cursor=pymysql.cursors.DictCursor)
    cursor.execute("SELECT * FROM estudiantes")
    estudiantes = cursor.fetchall()
    cursor.close()
    conn.close()
    
    return render_template('registrar_atraso.html', estudiantes=estudiantes)

@app.route('/api/estudiantes')
def api_estudiantes():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, rut, nombre, apellido, curso FROM estudiantes")
    estudiantes = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(estudiantes)

@app.route('/agregar-estudiante', methods=['GET', 'POST'])
def agregar_estudiante():
    if request.method == 'POST':
        rut = request.form['rut']
        nombre = request.form['nombre']
        apellido = request.form['apellido']
        curso = request.form['curso']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO estudiantes (rut, nombre, apellido, curso) VALUES (%s, %s, %s, %s)",
                (rut, nombre, apellido, curso)
            )
            conn.commit()
            return redirect(url_for('listar_estudiantes'))
        except pymysql.connector.Error as err:
            return f"Error: {err}"
        finally:
            cursor.close()
            conn.close()
    
    return render_template('agregar_estudiante.html')



















if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)



