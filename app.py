import os, sqlite3
from flask import Flask, request, redirect, session, g, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'nacion-de-gracia-2026'
DB = 'nacion.db'
UPLOAD = 'uploads'
os.makedirs(UPLOAD, exist_ok=True)

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(e):
    db = g.pop('db', None)
    if db: db.close()

def init_db():
    db = get_db()
    db.executescript("""
    CREATE TABLE IF NOT EXISTS usuarios(id INTEGER PRIMARY KEY, user TEXT UNIQUE, pass TEXT);
    CREATE TABLE IF NOT EXISTS imagenes(id INTEGER PRIMARY KEY, archivo TEXT, titulo TEXT);
    CREATE TABLE IF NOT EXISTS anuncios(id INTEGER PRIMARY KEY, titulo TEXT, texto TEXT, fecha TEXT);
    CREATE TABLE IF NOT EXISTS respuestas(id INTEGER PRIMARY KEY, anuncio_id INTEGER, nombre TEXT, apellidos TEXT, responsabilidad TEXT, mensaje TEXT, fecha TEXT);
    CREATE TABLE IF NOT EXISTS cultos(id INTEGER PRIMARY KEY, fecha TEXT, apertura TEXT, alabanzas TEXT, oracion1 TEXT, oracion2 TEXT, oracion3 TEXT, oracion4 TEXT, testimonios TEXT, anuncios_enc TEXT);
    CREATE TABLE IF NOT EXISTS gabinete(id INTEGER PRIMARY KEY, nombre TEXT, responsabilidad TEXT, funcion TEXT);
    CREATE TABLE IF NOT EXISTS miembros_admin(id INTEGER PRIMARY KEY, nombre TEXT, apellidos TEXT, responsabilidad TEXT, telefono TEXT, residencia TEXT, horario TEXT);
    CREATE TABLE IF NOT EXISTS actividades(id INTEGER PRIMARY KEY, titulo TEXT, fecha TEXT, detalle TEXT);
    CREATE TABLE IF NOT EXISTS ofrendas(id INTEGER PRIMARY KEY, fecha TEXT, cantidad REAL, gastos REAL, restante REAL);
    CREATE TABLE IF NOT EXISTS semillas(id INTEGER PRIMARY KEY, fecha TEXT, cantidad REAL, predicador TEXT, gastos REAL, restante REAL);
    CREATE TABLE IF NOT EXISTS otras(id INTEGER PRIMARY KEY, fecha TEXT, origen TEXT, cantidad REAL);
    CREATE TABLE IF NOT EXISTS balance(id INTEGER PRIMARY KEY, tipo TEXT, concepto TEXT, monto REAL, mes TEXT);
    """)
    if not db.execute("SELECT * FROM usuarios WHERE user='admin'").fetchone():
        db.execute("INSERT INTO usuarios(user,pass) VALUES(?,?)", ('admin', generate_password_hash('1234')))
    if not db.execute("SELECT * FROM anuncios").fetchone():
        db.execute("INSERT INTO anuncios(titulo,texto,fecha) VALUES(?,?,date('now'))", ('Bienvenidos a Nación de Gracia', 'Domingo 9:30 y Miércoles 17:30 en Bata, B/ANUSCA, Después del Puente Aéreo.'))
    db.commit()

ORACION = "OH DIOS, PELEA MIS BATALLAS, DEFIENDA MI HONRA, SUMÉRGEME EN EL RIO DE TU MISERICORDIA Y MUÉSTRAME TU FAVOR"

def layout(titulo, contenido, sidebar=""):
    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{titulo} - NACION DE GRACIA</title><style>
    *{{box-sizing:border-box}} body{{margin:0;font-family:'Segoe UI',Arial,sans-serif;color:#e6edf3;background:#010409 url('https://raw.githubusercontent.com/ceacge-com/nacionde-degracia/main/fondo.jpg') no-repeat center center fixed;background-size:cover}}
    body::before{{content:'';position:fixed;inset:0;background:linear-gradient(180deg, rgba(1,4,9,0.55), rgba(1,4,9,0.82));z-index:-1}}
    a{{color:#58a6ff;text-decoration:none}}
    .top{{background:rgba(1,4,9,0.92);backdrop-filter:blur(10px);padding:14px 20px;display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #d4af37;position:sticky;top:0;z-index:10;box-shadow:0 4px 25px rgba(0,0,0,0.6)}}
    .top b{{font-size:22px;letter-spacing:1px;text-shadow:0 0 18px rgba(212,175,55,0.7)}} .top span{{color:#d4af37}} .top a{{background:#21262d;border:1px solid #d4af37;padding:8px 14px;border-radius:20px;color:#fff;font-weight:600;margin-left:6px}}
    .grid{{max-width:1300px;margin:auto;display:grid;grid-template-columns:250px 1fr 300px;gap:16px;padding:16px}} @media(max-width:900px){{.grid{{grid-template-columns:1fr}}}}
    .side,.main,.right{{background:rgba(13,17,23,0.88);backdrop-filter:blur(12px);border:1px solid rgba(212,175,55,0.45);border-radius:16px;padding:16px;box-shadow:0 10px 30px rgba(0,0,0,0.45)}}
    .side a{{display:block;padding:10px 12px;border-radius:10px;color:#e6edf3;margin:4px 0;border:1px solid transparent}} .side a:hover{{background:#161b22;border-color:#d4af37}}
    h1{{font-size:32px;background:linear-gradient(90deg,#fff,#d4af37,#fff);-webkit-background-clip:text;-webkit-text-fill-color:transparent;text-align:center}} h2{{color:#fff;font-size:21px;border-bottom:2px solid #d4af37;padding-bottom:8px}} h3{{color:#d4af37}} p{{color:#c9d1d9}} small{{color:#8b949e}} label{{color:#d4af37;font-weight:700;font-size:13px;margin-top:8px;display:block}}
    input,select,textarea{{width:100%;padding:11px;margin:6px 0;background:#0d1117;border:1px solid #30363d;border-radius:10px;color:#fff;font-size:14px}}
    .btn{{display:inline-block;background:linear-gradient(135deg,#d4af37,#b8860b);color:#000;padding:10px 18px;border-radius:20px;font-weight:800;border:0;cursor:pointer;margin:4px 2px;box-shadow:0 4px 15px rgba(212,175,55,0.4)}} .btn-blue{{background:linear-gradient(135deg,#1f6feb,#0d3b8a);color:#fff}} .btn-ghost{{background:#21262d;border:1px solid #30363d;color:#fff}}
    .btn-volver{{display:inline-block;background:#21262d;border:2px solid #d4af37;color:#d4af37;padding:10px 20px;border-radius:20px;font-weight:800;cursor:pointer;margin:10px 0;font-size:15px}} .btn-volver:hover{{background:#d4af37;color:#000}}
    table{{width:100%;border-collapse:collapse}} th{{background:#161b22;text-align:left;padding:10px;border-bottom:1px solid #d4af37;color:#d4af37}} td{{padding:9px;border-bottom:1px solid #21262d;color:#c9d1d9;vertical-align:top}}
    img{{max-width:100%;border-radius:12px;border:1px solid rgba(212,175,55,0.4)}} .oracion{{font-size:20px;font-weight:800;text-align:center;line-height:1.6;color:#fff;background:linear-gradient(135deg,#1f6feb,#d4af37,#da3633);padding:22px;border-radius:16px;box-shadow:0 0 25px rgba(212,175,55,0.35)}} .badge{{background:linear-gradient(135deg,#d4af37,#b8860b);color:#000;padding:6px 14px;border-radius:20px;font-size:12px;font-weight:800;display:inline-block}} .card{{background:rgba(22,27,34,0.92);border:1px solid rgba(212,175,55,0.35);border-radius:14px;padding:14px;margin:10px 0;box-shadow:0 6px 20px rgba(0,0,0,0.35)}} .func{{color:#d4af37;font-weight:800}} .seccion-publica{{border:2px solid rgba(212,175,55,0.5);border-radius:16px;padding:14px;margin:14px 0;background:rgba(13,17,23,0.7)}}
    </style></head><body><div class='top'><b>⛪ <span>NACION</span> DE GRACIA</b><div><button class='btn-volver' onclick='history.back()' style='margin:0 6px 0 0;padding:8px 16px'>← VOLVER</button><a href='/'>🏠 Inicio</a><a href='/publico'>🌍 Público</a><a href='/login'>Admin</a></div></div><div class='grid'><div class='side'><h3>Menú</h3><a href='/'>🏠 Inicio</a><a href='/publico'>🌍 Público</a><a href='/publico/imagenes'>📸 Imágenes</a><a href='/publico/iglesia'>⛪ Nación de Gracia</a><a href='/publico/oracion'>🙏 Mi Oración Profética</a><a href='/publico/anuncios'>📢 Anuncios</a><a href='/login'>🔐 Admin General</a>{sidebar}</div><div class='main'><button class='btn-volver' onclick='history.back()'>← VOLVER</button>{contenido}<br><button class='btn-volver' onclick='history.back()'>← VOLVER</button> <a class='btn btn-blue' href='/'>🏠 Ir a Inicio</a></div><div class='right'><h3>📢 Anuncios Recientes</h3><p>Domingo 9:30<br>Miércoles 17:30<br>Bata, B/ANUSCA<br>Después del Puente Aéreo</p><div class='card'><b>🙏 Oración Profética</b><p>{ORACION}</p></div><p><small>Nación de Gracia - Bata, Guinea Ecuatorial</small></p></div></div></body></html>"""

def req_login():
    return 'user' in session

@app.route('/')
def inicio():
    db = get_db()
    an = db.execute("SELECT * FROM anuncios ORDER BY id DESC LIMIT 3").fetchall()
    img = db.execute("SELECT * FROM imagenes ORDER BY id DESC LIMIT 4").fetchall()
    an_html = "".join([f"<div class='card'><b>{a['titulo']}</b><p>{a['texto']}</p><small>{a['fecha']}</small><form method='post' action='/publico/anuncios'><input type='hidden' name='anuncio_id' value='{a['id']}'><input name='nombre' placeholder='Nombre' required><input name='apellidos' placeholder='Apellidos' required><input name='responsabilidad' placeholder='Responsabilidad en la iglesia' required><textarea name='mensaje' placeholder='Tu respuesta...' required></textarea><button class='btn'>Responder - Va al Admin</button></form></div>" for a in an])
    img_html = "".join([f"<div class='card'><img src='/uploads/{r['archivo']}'><p>{r['titulo']}</p></div>" for r in img])
    return layout("Inicio", f"<h1>⛪ NACION DE GRACIA</h1><p style='text-align:center'>Bienvenidos a la casa de Dios en Bata. Fe, Familia y Gracia.</p><div style='text-align:center'><span class='badge'>BATA - B/ANUSCA - DESPUÉS DEL PUENTE AÉREO</span></div><div class='seccion-publica'><h2>📢 ANUNCIOS - LO PRIMERO</h2>{an_html}</div><div class='seccion-publica'><h2>📸 IMÁGENES</h2>{img_html if img_html else '<p>Aún no hay imágenes.</p>'}<a class='btn btn-blue' href='/publico/imagenes'>Ver Todas las Imágenes</a></div><div class='seccion-publica'><h2>⛪ NACIÓN DE GRACIA</h2><p><b>Dirección:</b> Guinea Ecuatorial, Bata, B/ANUSCA, Después del Puente Aéreo</p><p><b>HORARIOS:</b><br>Miércoles a las 17:30<br>Domingo a las 9:30</p></div><div class='seccion-publica'><h2>🙏 MI ORACIÓN PROFÉTICA</h2><div class='oracion'>{ORACION}</div></div>")

@app.route('/publico')
def publico():
    db = get_db()
    an = db.execute("SELECT * FROM anuncios ORDER BY id DESC").fetchall()
    img = db.execute("SELECT * FROM imagenes ORDER BY id DESC").fetchall()
    an_html = "".join([f"<div class='card'><b>{a['titulo']}</b><p>{a['texto']}</p><small>{a['fecha']}</small><form method='post' action='/publico/anuncios'><input type='hidden' name='anuncio_id' value='{a['id']}'><input name='nombre' placeholder='Nombre' required><input name='apellidos' placeholder='Apellidos' required><input name='responsabilidad' placeholder='Responsabilidad' required><textarea name='mensaje' placeholder='Tu respuesta...' required></textarea><button class='btn'>Responder</button></form></div>" for a in an])
    img_html = "".join([f"<div class='card'><img src='/uploads/{r['archivo']}'><p>{r['titulo']}</p></div>" for r in img])
    return layout("Público", f"<h2>🌍 PÚBLICO - TODO VISIBLE AL ENTRAR</h2><div class='seccion-publica'><h2>📢 ANUNCIOS</h2>{an_html}</div><div class='seccion-publica'><h2>📸 IMÁGENES</h2>{img_html if img_html else '<p>Aún no hay imágenes.</p>'}</div><div class='seccion-publica'><h2>⛪ NACIÓN DE GRACIA</h2><p>Bata, B/ANUSCA, Después del Puente Aéreo<br>Miércoles 17:30 - Domingo 9:30</p></div><div class='seccion-publica'><h2>🙏 MI ORACIÓN PROFÉTICA</h2><div class='oracion'>{ORACION}</div></div>")

@app.route('/publico/imagenes', methods=['GET','POST'])
def pub_imagenes():
    db = get_db()
    if request.method == 'POST' and req_login():
        f = request.files.get('foto')
        if f and f.filename:
            fn = secure_filename(f.filename)
            f.save(os.path.join(UPLOAD, fn))
            db.execute("INSERT INTO imagenes(archivo,titulo) VALUES(?,?)", (fn, request.form['titulo']))
            db.commit()
            return redirect('/publico/imagenes')
    rows = db.execute("SELECT * FROM imagenes ORDER BY id DESC").fetchall()
    gal = "".join([f"<div class='card'><img src='/uploads/{r['archivo']}'><p>{r['titulo']}</p></div>" for r in rows])
    up = "<div class='card'><h3>Subir Imagen (Admin)</h3><form method='post' enctype='multipart/form-data'><label>Comentario de la imagen</label><input name='titulo' placeholder='Comentario de la imagen'><input type='file' name='foto' required><button class='btn'>Subir</button></form></div>" if req_login() else ""
    return layout("Imágenes", f"<h2>📸 IMÁGENES</h2>{up}{gal if gal else '<p>Aún no hay imágenes.</p>'}")

@app.route('/publico/iglesia')
def pub_iglesia():
    return layout("Nación de Gracia", "<h2>⛪ NACION DE GRACIA</h2><div class='card'><p><b>Dirección:</b> Guinea Ecuatorial, Bata, B/ANUSCA, Después del Puente Aéreo</p><p><b>HORARIOS DE CULTOS:</b><br>Miércoles a las 17:30<br>Domingo a las 9:30</p></div>")

@app.route('/publico/oracion')
def pub_oracion():
    return layout("Mi Oración Profética", f"<h2>🙏 MI ORACIÓN PROFÉTICA</h2><div class='oracion'>{ORACION}</div>")

@app.route('/publico/anuncios', methods=['GET','POST'])
def pub_anuncios():
    db = get_db()
    if request.method == 'POST':
        db.execute("INSERT INTO respuestas(anuncio_id,nombre,apellidos,responsabilidad,mensaje,fecha) VALUES(?,?,?,?,?,date('now'))", (request.form['anuncio_id'], request.form['nombre'], request.form['apellidos'], request.form['responsabilidad'], request.form['mensaje']))
        db.commit()
        return redirect('/publico/anuncios')
    an = db.execute("SELECT * FROM anuncios ORDER BY id DESC").fetchall()
    html = ""
    for a in an:
        html += f"<div class='card'><b>{a['titulo']}</b><p>{a['texto']}</p><small>{a['fecha']}</small><form method='post'><input type='hidden' name='anuncio_id' value='{a['id']}'><label>Nombre</label><input name='nombre' placeholder='Nombre' required><label>Apellidos</label><input name='apellidos' placeholder='Apellidos' required><label>Responsabilidad</label><input name='responsabilidad' placeholder='Responsabilidad en la iglesia' required><label>Tu respuesta</label><textarea name='mensaje' placeholder='Tu respuesta...' required></textarea><button class='btn'>Responder - Va al Admin</button></form></div>"
    return layout("Anuncios", f"<h2>📢 ANUNCIOS</h2><p>Los anuncios aparecen LO PRIMERO. Puedes responder con tu nombre, apellidos y responsabilidad.</p>{html}")

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        db = get_db()
        u = db.execute("SELECT * FROM usuarios WHERE user=?", (request.form['user'],)).fetchone()
        if u and check_password_hash(u['pass'], request.form['pass']):
            session['user'] = u['user']
            return redirect('/admin')
        return layout("Login", "<div class='card'><p>Usuario o contraseña incorrecta</p></div>")
    return layout("Login", "<h2>🔐 ADMIN GENERAL</h2><div class='card'><form method='post'><label>Usuario</label><input name='user' placeholder='Usuario' required><label>Contraseña</label><input type='password' name='pass' placeholder='Contraseña' required><button class='btn'>Entrar</button></form><p><small>Usuario: admin / Contraseña: 1234</small></p></div>")

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

@app.route('/admin')
def admin():
    if not req_login(): return redirect('/login')
    return layout("Admin General", "<h2>⚙️ ADMIN GENERAL</h2><div class='card'><a class='btn btn-blue' href='/admin/administracion'>1. ADMINISTRACIÓN</a> <a class='btn' href='/admin/finanzas'>2. FINANZAS</a> <a class='btn' href='/admin/usuarios'>3. USUARIOS</a> <a class='btn' href='/admin/mensajeria'>4. MENSAJERÍA</a></div>")

@app.route('/admin/administracion')
def administracion():
    if not req_login(): return redirect('/login')
    return layout("Administración", "<h2>📋 ADMINISTRACIÓN</h2><div class='card'><a class='btn btn-blue' href='/admin/cultos'>CULTOS DE DOMINGO</a> <a class='btn' href='/admin/gabinete'>ADMINISTRACIÓN PASTORAL - Gabinete</a> <a class='btn' href='/admin/miembros'>MIEMBROS ADMINISTRATIVOS Y GABINETE</a> <a class='btn' href='/admin/actividades'>ACTIVIDADES ADMINISTRATIVAS</a> <a class='btn' href='/admin/anuncios'>Crear Anuncios</a></div>")

@app.route('/admin/cultos', methods=['GET','POST'])
def cultos():
    if not req_login(): return redirect('/login')
    db = get_db()
    if request.method == 'POST':
        db.execute("INSERT INTO cultos(fecha,apertura,alabanzas,oracion1,oracion2,oracion3,oracion4,testimonios,anuncios_enc) VALUES(?,?,?,?,?,?,?,?,?)", (request.form['fecha'], request.form['apertura'], request.form['alabanzas'], request.form['oracion1'], request.form['oracion2'], request.form['oracion3'], request.form['oracion4'], request.form['testimonios'], request.form['anuncios_enc']))
        db.commit()
        return redirect('/admin/cultos')
    rows = db.execute("SELECT * FROM cultos ORDER BY id DESC").fetchall()
    prog = ""
    for r in rows:
        prog += f"""<div class='card'><b>📅 Culto Domingo - {r['fecha']}</b><table>
        <tr><td><span class='func'>Apertura:</span></td><td>{r['apertura']}</td></tr>
        <tr><td><span class='func'>Alabanzas:</span></td><td>{r['alabanzas']}</td></tr>
        <tr><td><span class='func'>Oración 1:</span></td><td>{r['oracion1']}</td></tr>
        <tr><td><span class='func'>Oración 2:</span></td><td>{r['oracion2']}</td></tr>
        <tr><td><span class='func'>Oración 3:</span></td><td>{r['oracion3']}</td></tr>
        <tr><td><span class='func'>Oración 4:</span></td><td>{r['oracion4']}</td></tr>
        <tr><td><span class='func'>Testimonios:</span></td><td>{r['testimonios']}</td></tr>
        <tr><td><span class='func'>Anuncios:</span></td><td>{r['anuncios_enc']}</td></tr>
        </table></div>"""
    return layout("Cultos Domingo", f"""<h2>⛪ CULTOS DE DOMINGO - Programa</h2><div class='card'><form method='post'>
    <label>Fecha del Culto</label><input type='date' name='fecha' required>
    <label>Apertura: Nombre del que apertura</label><input name='apertura' placeholder='Ej: Pastor Juan - Apertura' required>
    <label>Alabanzas: Nombre del encargado</label><input name='alabanzas' placeholder='Ej: María - Alabanzas'>
    <label>Oración 1: Nombre</label><input name='oracion1' placeholder='Ej: Pedro - Oración 1'>
    <label>Oración 2: Nombre</label><input name='oracion2' placeholder='Ej: Ana - Oración 2'>
    <label>Oración 3: Nombre</label><input name='oracion3' placeholder='Ej: Luis - Oración 3'>
    <label>Oración 4: Nombre</label><input name='oracion4' placeholder='Ej: Sara - Oración 4'>
    <label>Testimonios: Nombre del encargado</label><input name='testimonios' placeholder='Ej: Carlos - Testimonios'>
    <label>Anuncios: Nombre del encargado</label><input name='anuncios_enc' placeholder='Ej: Elena - Anuncios'>
    <button class='btn'>Guardar Programa Domingo</button></form></div><h3>Programas Guardados</h3>{prog if prog else '<p>Aún no hay programas.</p>'}""")

@app.route('/admin/gabinete', methods=['GET','POST'])
def gabinete():
    if not req_login(): return redirect('/login')
    db = get_db()
    if request.method == 'POST':
        db.execute("INSERT INTO gabinete(nombre,responsabilidad,funcion) VALUES(?,?,?)", (request.form['nombre'], request.form['responsabilidad'], request.form['funcion']))
        db.commit()
        return redirect('/admin/gabinete')
    rows = db.execute("SELECT * FROM gabinete ORDER BY id DESC").fetchall()
    tr = "".join([f"<tr><td>{r['nombre']}</td><td>{r['responsabilidad']}</td><td>{r['funcion']}</td></tr>" for r in rows])
    return layout("Gabinete", f"<h2>👔 ADMINISTRACIÓN PASTORAL - Cuadrante del Gabinete</h2><div class='card'><form method='post'><label>Nombre completo</label><input name='nombre' placeholder='Nombre completo' required><label>Responsabilidad</label><input name='responsabilidad' placeholder='Responsabilidad en la Iglesia'><label>Función en el culto</label><input name='funcion' placeholder='Función en el culto'><button class='btn'>Añadir al Gabinete</button></form></div><div class='card'><table><tr><th>Nombre</th><th>Responsabilidad</th><th>Función en Culto</th></tr>{tr}</table></div>")

@app.route('/admin/miembros', methods=['GET','POST'])
def miembros_admin():
    if not req_login(): return redirect('/login')
    db = get_db()
    if request.method == 'POST':
        db.execute("INSERT INTO miembros_admin(nombre,apellidos,responsabilidad,telefono,residencia,horario) VALUES(?,?,?,?,?,?)", (request.form['nombre'], request.form['apellidos'], request.form['responsabilidad'], request.form['telefono'], request.form['residencia'], request.form['horario']))
        db.commit()
        return redirect('/admin/miembros')
    rows = db.execute("SELECT * FROM miembros_admin ORDER BY id DESC").fetchall()
    tr = "".join([f"<tr><td>{r['nombre']} {r['apellidos']}</td><td>{r['responsabilidad']}</td><td>{r['telefono']}</td><td>{r['residencia']}</td><td>{r['horario']}</td></tr>" for r in rows])
    return layout("Miembros Admin", f"<h2>👥 MIEMBROS ADMINISTRATIVOS Y GABINETE</h2><div class='card'><form method='post'><label>Nombre</label><input name='nombre' placeholder='Nombre' required><label>Apellidos</label><input name='apellidos' placeholder='Apellidos' required><label>Responsabilidad</label><input name='responsabilidad' placeholder='Responsabilidad'><label>Teléfono</label><input name='telefono' placeholder='Teléfono de contacto'><label>Residencia</label><input name='residencia' placeholder='Residencia'><label>Horario laboral</label><input name='horario' placeholder='Horario laboral actual'><button class='btn'>Añadir Miembro</button></form></div><div class='card'><table><tr><th>Nombre</th><th>Responsabilidad</th><th>Teléfono</th><th>Residencia</th><th>Horario</th></tr>{tr}</table></div>")

@app.route('/admin/actividades', methods=['GET','POST'])
def actividades():
    if not req_login(): return redirect('/login')
    db = get_db()
    if request.method == 'POST':
        db.execute("INSERT INTO actividades(titulo,fecha,detalle) VALUES(?,?,?)", (request.form['titulo'], request.form['fecha'], request.form['detalle']))
        db.commit()
        return redirect('/admin/actividades')
    rows = db.execute("SELECT * FROM actividades ORDER BY id DESC").fetchall()
    html = "".join([f"<div class='card'><b>{r['titulo']}</b> - {r['fecha']}<p>{r['detalle']}</p></div>" for r in rows])
    return layout("Actividades", f"<h2>📅 ACTIVIDADES ADMINISTRATIVAS</h2><div class='card'><form method='post'><label>Título</label><input name='titulo' placeholder='Título actividad' required><label>Fecha</label><input type='date' name='fecha'><label>Detalle</label><textarea name='detalle' placeholder='Detalle'></textarea><button class='btn'>Registrar Actividad</button></form></div>{html}")

@app.route('/admin/anuncios', methods=['GET','POST'])
def anuncios_admin():
    if not req_login(): return redirect('/login')
    db = get_db()
    if request.method == 'POST':
        db.execute("INSERT INTO anuncios(titulo,texto,fecha) VALUES(?,?,date('now'))", (request.form['titulo'], request.form['texto']))
        db.commit()
        return redirect('/admin/anuncios')
    rows = db.execute("SELECT * FROM anuncios ORDER BY id DESC").fetchall()
    html = "".join([f"<div class='card'><b>{r['titulo']}</b><p>{r['texto']}</p></div>" for r in rows])
    return layout("Anuncios Admin", f"<h2>📢 Crear Anuncios</h2><div class='card'><form method='post'><label>Título</label><input name='titulo' placeholder='Título' required><label>Texto</label><textarea name='texto' placeholder='Texto del anuncio' required></textarea><button class='btn'>Publicar - Aparece LO PRIMERO en Público</button></form></div>{html}")

@app.route('/admin/mensajeria')
def mensajeria():
    if not req_login(): return redirect('/login')
    db = get_db()
    rows = db.execute("SELECT r.*, a.titulo FROM respuestas r LEFT JOIN anuncios a ON a.id=r.anuncio_id ORDER BY r.id DESC").fetchall()
    html = "".join([f"<div class='card'><b>{r['nombre']} {r['apellidos']}</b> - {r['responsabilidad']}<p><small>Anuncio: {r['titulo']}</small></p><p>{r['mensaje']}</p><small>{r['fecha']}</small></div>" for r in rows])
    return layout("Mensajería", f"<h2>💬 MENSAJERÍA - Respuestas de Anuncios</h2>{html if html else '<p>Aún no hay respuestas.</p>'}")

@app.route('/admin/finanzas', methods=['GET','POST'])
def finanzas():
    if not req_login(): return redirect('/login')
    if request.method == 'POST':
        if request.form['clave'] == 'finanzas123':
            session['finanzas'] = True
            return redirect('/admin/finanzas')
        return layout("Finanzas", "<div class='card'><p>Contraseña de Finanzas incorrecta. Prueba: finanzas123</p></div>")
    if not session.get('finanzas'):
        return layout("Finanzas", "<h2>🔒 FINANZAS - Contraseña</h2><div class='card'><form method='post'><label>Contraseña Finanzas</label><input type='password' name='clave' placeholder='Contraseña Finanzas' required><button class='btn'>Entrar a Finanzas</button></form><p><small>Clave inicial: finanzas123</small></p></div>")
    return layout("Finanzas", "<h2>💰 FINANZAS</h2><div class='card'><a class='btn btn-blue' href='/admin/ofrendas'>OFRENDAS</a> <a class='btn' href='/admin/semillas'>SEMILLAS</a> <a class='btn' href='/admin/otras'>OTRAS ENTRADAS</a> <a class='btn' href='/admin/balance'>BALANCE MENSUAL</a></div>")

@app.route('/admin/ofrendas', methods=['GET','POST'])
def ofrendas():
    if not req_login() or not session.get('finanzas'): return redirect('/admin/finanzas')
    db = get_db()
    if request.method == 'POST':
        cant = float(request.form['cantidad'] or 0); gas = float(request.form['gastos'] or 0)
        db.execute("INSERT INTO ofrendas(fecha,cantidad,gastos,restante) VALUES(?,?,?,?)", (request.form['fecha'], cant, gas, cant-gas))
        db.commit()
        return redirect('/admin/ofrendas')
    rows = db.execute("SELECT * FROM ofrendas ORDER BY id DESC").fetchall()
    tr = "".join([f"<tr><td>{r['fecha']}</td><td>{r['cantidad']} FCFA</td><td>{r['gastos']} FCFA</td><td><b>{r['restante']} FCFA</b></td></tr>" for r in rows])
    return layout("Ofrendas", f"<h2>🎁 OFRENDAS</h2><div class='card'><form method='post'><label>Fecha Culto</label><input type='date' name='fecha' required><label>Cantidad</label><input type='number' name='cantidad' placeholder='Cantidad de ofrendas FCFA' required><label>Gastos inmediatos</label><input type='number' name='gastos' placeholder='Gastos inmediatos FCFA' value='0'><button class='btn'>Registrar Ofrenda</button></form></div><div class='card'><table><tr><th>Fecha Culto</th><th>Cantidad</th><th>Gastos</th><th>Total Restante</th></tr>{tr}</table></div>")

@app.route('/admin/semillas', methods=['GET','POST'])
def semillas():
    if not req_login() or not session.get('finanzas'): return redirect('/admin/finanzas')
    db = get_db()
    if request.method == 'POST':
        cant = float(request.form['cantidad'] or 0); gas = float(request.form['gastos'] or 0)
        db.execute("INSERT INTO semillas(fecha,cantidad,predicador,gastos,restante) VALUES(?,?,?,?,?)", (request.form['fecha'], cant, request.form['predicador'], gas, cant-gas))
        db.commit()
        return redirect('/admin/semillas')
    rows = db.execute("SELECT * FROM semillas ORDER BY id DESC").fetchall()
    tr = "".join([f"<tr><td>{r['fecha']}</td><td>{r['cantidad']} FCFA</td><td>{r['predicador']}</td><td>{r['gastos']} FCFA</td><td><b>{r['restante']} FCFA</b></td></tr>" for r in rows])
    return layout("Semillas", f"<h2>🌱 SEMILLAS</h2><div class='card'><form method='post'><label>Fecha</label><input type='date' name='fecha' required><label>Cantidad</label><input type='number' name='cantidad' placeholder='Cantidad semilla FCFA' required><label>Predicador</label><input name='predicador' placeholder='Predicador'><label>Gastos</label><input type='number' name='gastos' placeholder='Gastos inmediatos' value='0'><button class='btn'>Registrar Semilla</button></form></div><div class='card'><table><tr><th>Fecha</th><th>Cantidad</th><th>Predicador</th><th>Gastos</th><th>Restante</th></tr>{tr}</table></div>")

@app.route('/admin/otras', methods=['GET','POST'])
def otras():
    if not req_login() or not session.get('finanzas'): return redirect('/admin/finanzas')
    db = get_db()
    if request.method == 'POST':
        db.execute("INSERT INTO otras(fecha,origen,cantidad) VALUES(?,?,?)", (request.form['fecha'], request.form['origen'], request.form['cantidad']))
        db.commit()
        return redirect('/admin/otras')
    rows = db.execute("SELECT * FROM otras ORDER BY id DESC").fetchall()
    tr = "".join([f"<tr><td>{r['fecha']}</td><td>{r['origen']}</td><td>{r['cantidad']} FCFA</td></tr>" for r in rows])
    return layout("Otras Entradas", f"<h2>💵 OTRAS ENTRADAS</h2><div class='card'><form method='post'><label>Fecha</label><input type='date' name='fecha' required><label>Origen</label><input name='origen' placeholder='Origen de la entrada - Ej: Donación, Venta' required><label>Cantidad</label><input type='number' name='cantidad' placeholder='Cantidad FCFA' required><button class='btn'>Registrar Entrada</button></form></div><div class='card'><table><tr><th>Fecha</th><th>Origen</th><th>Cantidad</th></tr>{tr}</table></div>")

@app.route('/admin/balance', methods=['GET','POST'])
def balance():
    if not req_login() or not session.get('finanzas'): return redirect('/admin/finanzas')
    db = get_db()
    if request.method == 'POST':
        db.execute("INSERT INTO balance(tipo,concepto,monto,mes) VALUES(?,?,?,?)", (request.form['tipo'], request.form['concepto'], request.form['monto'], request.form['mes']))
        db.commit()
        return redirect('/admin/balance')
    def suma(tipo):
        r = db.execute("SELECT SUM(monto) as t FROM balance WHERE tipo=?", (tipo,)).fetchone()['t']
        return r or 0
    total_rec = suma('TOTAL RECAUDADO'); deudas = suma('DEUDAS'); gastos = suma('GASTOS'); restante = suma('TOTAL RESTANTE')
    rows = db.execute("SELECT * FROM balance ORDER BY id DESC").fetchall()
    tr = "".join([f"<tr><td>{r['mes']}</td><td>{r['tipo']}</td><td>{r['concepto']}</td><td>{r['monto']} FCFA</td></tr>" for r in rows])
    return layout("Balance Mensual", f"<h2>📊 BALANCE MENSUAL</h2><div class='card'><p><b>TOTAL RECAUDADO:</b> {total_rec} FCFA | <b>DEUDAS:</b> {deudas} FCFA | <b>GASTOS:</b> {gastos} FCFA | <b>TOTAL RESTANTE:</b> {restante} FCFA</p><form method='post'><label>Mes</label><input name='mes' placeholder='Mes - Ej: Diciembre 2026' required><label>Tipo</label><select name='tipo'><option>TOTAL RECAUDADO</option><option>DEUDAS</option><option>GASTOS</option><option>TOTAL RESTANTE</option></select><label>Concepto</label><input name='concepto' placeholder='Concepto / Nombre de deuda'><label>Monto</label><input type='number' name='monto' placeholder='Monto FCFA' required><button class='btn'>+ Añadir</button></form></div><div class='card'><table><tr><th>Mes</th><th>Tipo</th><th>Concepto</th><th>Monto</th></tr>{tr}</table></div>")

@app.route('/admin/usuarios', methods=['GET','POST'])
def usuarios():
    if not req_login(): return redirect('/login')
    db = get_db()
    if request.method == 'POST':
        db.execute("UPDATE usuarios SET pass=? WHERE user='admin'", (generate_password_hash(request.form['nueva']),))
        db.commit()
        return layout("Usuarios", "<div class='card'><p>✅ Contraseña cambiada. Vuelve a entrar con la nueva.</p><a class='btn' href='/logout'>Salir</a></div>")
    return layout("Usuarios", "<h2>👤 USUARIOS - Cambiar Contraseña</h2><div class='card'><form method='post'><label>Nueva contraseña</label><input type='password' name='nueva' placeholder='Nueva contraseña' required><button class='btn'>Cambiar Contraseña Admin</button></form><p><small>Finanzas sigue con clave: finanzas123</small></p></div>")

@app.route('/uploads/<path:filename>')
def uploads(filename):
    return send_from_directory(UPLOAD, filename)

if __name__ == '__main__':
    with app.app_context(): init_db()
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
