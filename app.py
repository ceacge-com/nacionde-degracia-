from flask import Flask, request, redirect, session, g 
import sqlite3, base64, urllib.parse
app = Flask(__name__)
app.secret_key = "nacion-de-gracia-v2"
DB = "iglesia.db"
def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DB); g.db.row_factory = sqlite3.Row
    return g.db
@app.teardown_appcontext
def close_db(e):
    db = g.pop('db', None)
    if db: db.close()
def init_db():
    c = get_db()
    c.execute("CREATE TABLE IF NOT EXISTS usuarios(id INTEGER PRIMARY KEY AUTOINCREMENT, usuario TEXT UNIQUE, clave TEXT, tipo TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS imagenes(id INTEGER PRIMARY KEY AUTOINCREMENT, foto TEXT, comentario TEXT, fecha TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS anuncios(id INTEGER PRIMARY KEY AUTOINCREMENT, titulo TEXT, texto TEXT, fecha TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS respuestas_anuncios(id INTEGER PRIMARY KEY AUTOINCREMENT, anuncio_id INTEGER, nombre TEXT, apellidos TEXT, responsabilidad TEXT, respuesta TEXT, fecha TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS cultos_domingo(id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT, apertura TEXT, alabanzas TEXT, oracion1 TEXT, oracion2 TEXT, oracion3 TEXT, oracion4 TEXT, testimonios TEXT, anuncios_nombre TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS gabinete(id INTEGER PRIMARY KEY AUTOINCREMENT, nombre_completo TEXT, responsabilidad TEXT, funcion_culto TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS miembros_admin(id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT, apellidos TEXT, responsabilidad TEXT, telefono TEXT, residencia TEXT, horario TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS actividades_admin(id INTEGER PRIMARY KEY AUTOINCREMENT, titulo TEXT, descripcion TEXT, fecha TEXT, responsable TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS ofrendas(id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT, cantidad TEXT, gastos TEXT, total TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS semillas(id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT, cantidad TEXT, predicador TEXT, gastos TEXT, total TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS otras_entradas(id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT, origen TEXT, cantidad TEXT, nota TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS balance_recaudado(id INTEGER PRIMARY KEY AUTOINCREMENT, mes TEXT, total TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS balance_deudas(id INTEGER PRIMARY KEY AUTOINCREMENT, mes TEXT, nombre_deuda TEXT, cantidad TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS balance_gastos(id INTEGER PRIMARY KEY AUTOINCREMENT, mes TEXT, concepto TEXT, cantidad TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS balance_restante(id INTEGER PRIMARY KEY AUTOINCREMENT, mes TEXT, total TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS config(id INTEGER PRIMARY KEY AUTOINCREMENT, clave TEXT, valor TEXT)")
    if not c.execute("SELECT * FROM usuarios WHERE usuario='admin'").fetchone():
        c.execute("INSERT INTO usuarios(usuario,clave,tipo) VALUES('admin','admin123','admin')")
    if not c.execute("SELECT * FROM config WHERE clave='finanzas'").fetchone():
        c.execute("INSERT INTO config(clave,valor) VALUES('finanzas','finanzas123')")
    c.commit()
def layout(titulo, contenido):
    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{titulo} - NACION DE GRACIA</title><style>
    *{{box-sizing:border-box}} body{{margin:0;font-family:'Segoe UI',Arial,sans-serif;background:#0A1A3A;color:#222}}
    .top{{background:linear-gradient(90deg,#0A1A3A,#1A237E);color:#fff;padding:16px 20px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;border-bottom:3px solid #FFD700;position:sticky;top:0;z-index:10}}
    .top b{{font-size:22px;letter-spacing:1px}} .top span{{color:#FFD700}} .top a{{color:#fff;text-decoration:none;background:#FF8F00;padding:9px 16px;border-radius:25px;font-weight:bold;font-size:14px}}
    .hero{{background:linear-gradient(135deg,#1A237E,#0A1A3A);color:#fff;padding:24px;border-radius:18px;margin-bottom:16px;border:1px solid #FFD70033}}
    .hero h1{{color:#fff;margin:0}} .hero p{{color:#E8EAF6}}
    .wrap{{max-width:1100px;margin:auto;padding:16px}} .box{{background:#fff;border-radius:18px;padding:20px;margin-bottom:16px;box-shadow:0 8px 24px rgba(0,0,0,0.25);border-top:4px solid #FFD700}}
    h1,h2{{color:#1A237E;margin:10px 0}} h1{{font-size:28px}} h2{{font-size:22px}}
    input,select,textarea{{width:100%;padding:12px;margin:7px 0;border:1px solid #CFD8DC;border-radius:12px;font-size:15px;background:#F8FAFF}}
    input:focus,textarea:focus{{outline:2px solid #FFD700;border-color:#1A237E}}
    .btn{{display:inline-block;background:#1A237E;color:#fff;padding:11px 20px;border-radius:25px;text-decoration:none;font-weight:bold;margin:5px 3px;border:0;cursor:pointer;box-shadow:0 4px 10px #0002}}
    .btn:hover{{background:#283593}} .btn-gold{{background:#FF8F00}} .btn-gold:hover{{background:#FF6F00}} .btn-ghost{{background:#ECEFF1;color:#1A237E;box-shadow:none}}
    table{{width:100%;border-collapse:collapse;border-radius:12px;overflow:hidden}} th{{background:#1A237E;color:#fff;padding:11px;text-align:left}} td{{padding:10px;border-bottom:1px solid #ECEFF1}} tr:nth-child(even) td{{background:#F8FAFF}}
    img{{max-width:100%;border-radius:14px}} .oracion{{font-size:21px;font-weight:bold;text-align:center;line-height:1.7;color:#1A237E;background:linear-gradient(180deg,#FFFDE7,#FFF8E1);padding:24px;border-radius:18px;border:2px solid #FFD700}}
    .badge{{background:#FFD700;color:#1A237E;padding:6px 14px;border-radius:25px;font-weight:bold;font-size:13px}}
    </style></head><body><div class='top'><b>⛪ <span>NACION</span> DE GRACIA</b><div><a href='/'>Inicio</a> <a href='/login'>Admin</a></div></div><div class='wrap'>{contenido}<p style='text-align:center;color:#90A4AE;font-size:13px'>Nacion de Gracia - Bata, Guinea Ecuatorial | Fe, Familia y Gracia</p></div></body></html>"""
@app.route('/')
def inicio():
    return layout("Inicio", "<div class='box'><h1>⛪ NACION DE GRACIA</h1><p>Bienvenido a la casa de Dios. Elige una opcion:</p><a class='btn btn-gold' href='/publico'>👥 PUBLICO</a> <a class='btn' href='/login'>🔐 ADMIN GENERAL</a></div><div class='box'><h2>📍 Nuestra Iglesia</h2><p><b>Guinea Ecuatorial, Bata, B/Anusca, Despues del Puente Aereo</b></p><p><b>Cultos:</b> Miercoles 17:30 | Domingo 9:30</p></div>")
@app.route('/publico')
def publico():
    return layout("Publico", "<div class='box'><h1>👥 PUBLICO</h1><p>Elige que quieres ver:</p><a class='btn' href='/publico/imagenes'>🖼️ IMAGENES</a> <a class='btn' href='/publico/nacion'>⛪ NACION DE GRACIA</a> <a class='btn btn-gold' href='/publico/oracion'>🙏 MI ORACION PROFETICA</a> <a class='btn' href='/publico/anuncios'>📢 ANUNCIOS</a><br><br><a class='btn btn-ghost' href='/'>← Volver</a></div>")
@app.route('/publico/nacion')
def publico_nacion():
    return layout("Nacion de Gracia", "<div class='box'><h1>⛪ NACION DE GRACIA</h1><p><b>Direccion:</b><br>Guinea Ecuatorial, Bata, B/Anusca,<br>Despues del Puente Aereo</p><hr><h2>🕒 HORARIOS DE CULTOS</h2><p style='font-size:20px'><b>Miercoles a las 17:30</b><br><b>Domingo a las 9:30</b></p><p>Te esperamos con toda la familia.</p><a class='btn btn-ghost' href='/publico'>← Volver a Publico</a></div>")
@app.route('/publico/oracion')
def publico_oracion():
    return layout("Mi Oracion Profetica", "<div class='box'><h1>🙏 MI ORACION PROFETICA</h1><div class='oracion'>OH DIOS, PELEA MIS BATALLAS,<br>DEFIENDA MI HONRA,<br>SUMERGEME EN EL RIO DE TU MISERICORDIA<br>Y MUESTRAME TU FAVOR</div><br><a class='btn btn-ghost' href='/publico'>← Volver a Publico</a></div>")
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        c = get_db(); u = c.execute("SELECT * FROM usuarios WHERE usuario=? AND clave=?", (request.form.get('usuario'), request.form.get('clave'))).fetchone()
        if u:
            session['usuario'] = u['usuario']; session['tipo'] = u['tipo']; return redirect('/admin')
        return layout("Login", "<div class='box'><p>Usuario o clave incorrecta.</p><a class='btn' href='/login'>Intentar de nuevo</a></div>")
    return layout("Admin", "<div class='box'><h2>🔐 ADMIN GENERAL</h2><form method='POST'><input name='usuario' placeholder='Usuario - admin' required><input name='clave' type='password' placeholder='Clave' required><button class='btn'>Entrar</button></form><p>Prueba: <b>admin / admin123</b></p></div>")
@app.route('/logout')
def logout():
    session.clear(); return redirect('/')
@app.route('/admin')
def admin():
    if session.get('tipo') not in ['admin']: return redirect('/login')
    return layout("Admin General", f"<div class='box'><h1>🔐 ADMIN GENERAL</h1><p>Usuario: {session.get('usuario')}</p><a class='btn' href='/admin/administracion'>⚙️ ADMINISTRACION</a> <a class='btn btn-gold' href='/admin/finanzas-login'>💰 FINANZAS</a> <a class='btn' href='/admin/usuarios'>👤 USUARIOS</a> <a class='btn' href='/admin/mensajeria'>💬 MENSAJERIA</a><br><br><a class='btn btn-ghost' href='/logout'>Salir</a></div>")
@app.route('/publico/imagenes', methods=['GET','POST'])
def publico_imagenes():
    c = get_db()
    if request.method == 'POST':
        foto = ""
        if 'foto' in request.files:
            f = request.files['foto']
            if f and f.filename: foto = base64.b64encode(f.read()).decode('utf-8')
        c.execute("INSERT INTO imagenes(foto,comentario,fecha) VALUES(?,?,?)", (foto, request.form.get('comentario'), request.form.get('fecha'))); c.commit(); return redirect('/publico/imagenes')
    filas_q = c.execute("SELECT * FROM imagenes ORDER BY id DESC").fetchall()
    filas = ""
    for x in filas_q:
        img = f"<img src='data:image/jpeg;base64,{x['foto']}'>" if x['foto'] else "<p>Sin imagen</p>"
        filas += f"<div class='box'>{img}<p><b>Comentario:</b> {x['comentario'] or ''}</p><small>{x['fecha'] or ''}</small></div>"
    if not filas: filas = "<p>Sin imagenes aun. Se la primera persona en subir una.</p>"
    return layout("Imagenes", f"<div class='box'><a class='btn btn-ghost' href='/publico'>← Volver a Publico</a><h2>🖼️ IMAGENES</h2><form method='POST' enctype='multipart/form-data'><label>Subir Imagen</label><input name='foto' type='file' required><input name='comentario' placeholder='Añadir comentario si hace falta (opcional)'><input name='fecha' type='date'><button class='btn'>Subir Imagen</button></form></div>{filas}")
@app.route('/publico/anuncios')
def publico_anuncios():
    c = get_db(); filas_q = c.execute("SELECT * FROM anuncios ORDER BY id DESC").fetchall()
    filas = ""
    for x in filas_q:
        filas += f"<div class='box'><h3>{x['titulo']}</h3><p>{x['texto']}</p><small>{x['fecha']}</small><br><br><a class='btn btn-gold' href='/publico/anuncios/responder/{x['id']}'>💬 Responder a este Anuncio</a></div>"
    if not filas: filas = "<p>Sin anuncios aun.</p>"
    return layout("Anuncios Publico", f"<div class='box'><a class='btn btn-ghost' href='/publico'>← Volver a Publico</a><h2>📢 ANUNCIOS</h2><p>Estos anuncios salen LO PRIMERO. Puedes responder a cada uno.</p></div>{filas}")
@app.route('/publico/anuncios/responder/<int:id>', methods=['GET','POST'])
def responder_anuncio(id):
    c = get_db(); a = c.execute("SELECT * FROM anuncios WHERE id=?", (id,)).fetchone()
    if not a: return redirect('/publico/anuncios')
    if request.method == 'POST':
        c.execute("INSERT INTO respuestas_anuncios(anuncio_id,nombre,apellidos,responsabilidad,respuesta,fecha) VALUES(?,?,?,?,?,?)", (id, request.form.get('nombre'), request.form.get('apellidos'), request.form.get('responsabilidad'), request.form.get('respuesta'), request.form.get('fecha'))); c.commit()
        return layout("Respuesta Enviada", "<div class='box'><h2>✅ Respuesta Enviada</h2><p>Tu respuesta fue enviada directamente a la mensajeria del Admin. Gracias.</p><a class='btn' href='/publico/anuncios'>Volver a Anuncios</a></div>")
    return layout("Responder Anuncio", f"<div class='box'><h2>💬 Responder Anuncio</h2><p><b>Anuncio:</b> {a['titulo']}<br>{a['texto']}</p><form method='POST'><input name='nombre' placeholder='Tu Nombre' required><input name='apellidos' placeholder='Tus Apellidos' required><input name='responsabilidad' placeholder='Tu Responsabilidad en la Iglesia - Ej: Miembro, Coro, Jovenes, Diacono...' required><textarea name='respuesta' placeholder='Escribe tu respuesta...' required></textarea><input name='fecha' type='date'><button class='btn'>Enviar Respuesta al Admin</button></form></div>")
@app.route('/admin/administracion')
def admin_administracion():
    if session.get('tipo') not in ['admin']: return redirect('/login')
    return layout("Administracion", "<div class='box'><a class='btn btn-ghost' href='/admin'>← Volver a Admin General</a><h1>⚙️ ADMINISTRACION</h1><a class='btn' href='/admin/cultos-domingo'>⛪ CULTOS DE DOMINGO</a> <a class='btn' href='/admin/gabinete'>👥 ADMINISTRACION PASTORAL - Gabinete</a> <a class='btn' href='/admin/miembros-admin'>📋 MIEMBROS ADMINISTRATIVOS Y GABINETE</a> <a class='btn' href='/admin/actividades'>📝 ACTIVIDADES ADMINISTRATIVAS</a></div>")
@app.route('/admin/cultos-domingo', methods=['GET','POST'])
def cultos_domingo():
    if session.get('tipo') not in ['admin']: return redirect('/login')
    c = get_db(); nuevo = request.args.get('nuevo','')
    if request.method == 'POST':
        c.execute("INSERT INTO cultos_domingo(fecha,apertura,alabanzas,oracion1,oracion2,oracion3,oracion4,testimonios,anuncios_nombre) VALUES(?,?,?,?,?,?,?,?,?)", (request.form.get('fecha'), request.form.get('apertura'), request.form.get('alabanzas'), request.form.get('oracion1'), request.form.get('oracion2'), request.form.get('oracion3'), request.form.get('oracion4'), request.form.get('testimonios'), request.form.get('anuncios_nombre'))); c.commit(); return redirect('/admin/cultos-domingo')
    filas_q = c.execute("SELECT * FROM cultos_domingo ORDER BY id DESC").fetchall()
    filas = "".join([f"<tr><td>{x['fecha']}</td><td>{x['apertura']}</td><td>{x['alabanzas']}</td><td>{x['oracion1']}, {x['oracion2']}, {x['oracion3']}, {x['oracion4']}</td><td>{x['testimonios']}</td><td>{x['anuncios_nombre']}</td></tr>" for x in filas_q]) or "<tr><td colspan=6>Sin programas aun.</td></tr>"
    form = ""
    if nuevo == '1': form = "<div class='box'><h2>Crear Programa - Culto de Domingo</h2><form method='POST'><input name='fecha' type='date' required><input name='apertura' placeholder='APERTURA - Nombre de la persona encargada'><input name='alabanzas' placeholder='ALABANZAS - Nombre / Grupo'><input name='oracion1' placeholder='ORACION - Nombre 1'><input name='oracion2' placeholder='ORACION - Nombre 2'><input name='oracion3' placeholder='ORACION - Nombre 3'><input name='oracion4' placeholder='ORACION - Nombre 4'><input name='testimonios' placeholder='TESTIMONIOS - Nombre del que lleva los testimonios'><input name='anuncios_nombre' placeholder='ANUNCIOS - Nombre del que lleva los anuncios'><button class='btn'>Guardar Programa Domingo</button></form></div>"
    return layout("Cultos Domingo", f"<div class='box'><a class='btn btn-ghost' href='/admin/administracion'>← Volver</a><h2>⛪ CULTOS DE DOMINGO</h2><a class='btn' href='/admin/cultos-domingo?nuevo=1'>(+) Crear Programa</a></div>{form}<div class='box'><table><tr><th>Fecha</th><th>Apertura</th><th>Alabanzas</th><th>Oracion (4)</th><th>Testimonios</th><th>Anuncios</th></tr>{filas}</table></div>")
@app.route('/admin/gabinete', methods=['GET','POST'])
def gabinete():
    if session.get('tipo') not in ['admin']: return redirect('/login')
    c = get_db(); nuevo = request.args.get('nuevo','')
    if request.method == 'POST':
        c.execute("INSERT INTO gabinete(nombre_completo,responsabilidad,funcion_culto) VALUES(?,?,?)", (request.form.get('nombre_completo'), request.form.get('responsabilidad'), request.form.get('funcion_culto'))); c.commit(); return redirect('/admin/gabinete')
    filas_q = c.execute("SELECT * FROM gabinete ORDER BY id DESC").fetchall()
    filas = "".join([f"<tr><td>{x['nombre_completo']}</td><td>{x['responsabilidad']}</td><td>{x['funcion_culto']}</td></tr>" for x in filas_q]) or "<tr><td colspan=3>Sin gabinete aun.</td></tr>"
    form = ""
    if nuevo == '1': form = "<div class='box'><h2>Añadir al Gabinete</h2><form method='POST'><input name='nombre_completo' placeholder='Nombre Completo' required><input name='responsabilidad' placeholder='Responsabilidad en la Iglesia - Ej: Pastor, Secretaria, Tesorero...'><input name='funcion_culto' placeholder='Funcion en el Culto - Ej: Predica, Apertura, Alabanza...'><button class='btn'>Guardar Gabinete</button></form></div>"
    return layout("Gabinete", f"<div class='box'><a class='btn btn-ghost' href='/admin/administracion'>← Volver</a><h2>👥 ADMINISTRACION PASTORAL - Cuadrante del Gabinete</h2><a class='btn' href='/admin/gabinete?nuevo=1'>(+) AÑADIR Gabinete</a></div>{form}<div class='box'><table><tr><th>Nombre Completo</th><th>Responsabilidad</th><th>Funcion en el Culto</th></tr>{filas}</table></div>")
@app.route('/admin/miembros-admin', methods=['GET','POST'])
def miembros_admin():
    if session.get('tipo') not in ['admin']: return redirect('/login')
    c = get_db(); nuevo = request.args.get('nuevo','')
    if request.method == 'POST':
        c.execute("INSERT INTO miembros_admin(nombre,apellidos,responsabilidad,telefono,residencia,horario) VALUES(?,?,?,?,?,?)", (request.form.get('nombre'), request.form.get('apellidos'), request.form.get('responsabilidad'), request.form.get('telefono'), request.form.get('residencia'), request.form.get('horario'))); c.commit(); return redirect('/admin/miembros-admin')
    filas_q = c.execute("SELECT * FROM miembros_admin ORDER BY id DESC").fetchall()
    filas = "".join([f"<tr><td>{x['nombre']} {x['apellidos']}</td><td>{x['responsabilidad']}</td><td>{x['telefono']}</td><td>{x['residencia']}</td><td>{x['horario']}</td></tr>" for x in filas_q]) or "<tr><td colspan=5>Sin miembros aun.</td></tr>"
    form = ""
    if nuevo == '1': form = "<div class='box'><h2>Añadir Miembro Administrativo / Gabinete</h2><form method='POST'><input name='nombre' placeholder='Nombre' required><input name='apellidos' placeholder='Apellidos'><input name='responsabilidad' placeholder='Responsabilidad - Ej: Tesorero, Secretaria, Diacono...'><input name='telefono' placeholder='Telefono de contacto'><input name='residencia' placeholder='Residencia - Barrio'><input name='horario' placeholder='Horario Laboral Actual - Ej: Lunes a Viernes 8h - 15h'><button class='btn'>Guardar Miembro</button></form></div>"
    return layout("Miembros Admin", f"<div class='box'><a class='btn btn-ghost' href='/admin/administracion'>← Volver</a><h2>📋 MIEMBROS ADMINISTRATIVOS Y GABINETE</h2><a class='btn' href='/admin/miembros-admin?nuevo=1'>(+) AÑADIR Miembro</a></div>{form}<div class='box'><table><tr><th>Nombre</th><th>Responsabilidad</th><th>Telefono</th><th>Residencia</th><th>Horario Laboral</th></tr>{filas}</table></div>")
@app.route('/admin/actividades', methods=['GET','POST'])
def actividades():
    if session.get('tipo') not in ['admin']: return redirect('/login')
    c = get_db(); nuevo = request.args.get('nuevo','')
    if request.method == 'POST':
        c.execute("INSERT INTO actividades_admin(titulo,descripcion,fecha,responsable) VALUES(?,?,?,?)", (request.form.get('titulo'), request.form.get('descripcion'), request.form.get('fecha'), request.form.get('responsable'))); c.commit(); return redirect('/admin/actividades')
    filas_q = c.execute("SELECT * FROM actividades_admin ORDER BY id DESC").fetchall()
    filas = "".join([f"<tr><td>{x['titulo']}</td><td>{x['descripcion']}</td><td>{x['fecha']}</td><td>{x['responsable']}</td></tr>" for x in filas_q]) or "<tr><td colspan=4>Sin actividades.</td></tr>"
    form = ""
    if nuevo == '1': form = "<div class='box'><h2>Registrar Actividad Administrativa</h2><form method='POST'><input name='titulo' placeholder='Titulo de la actividad' required><textarea name='descripcion' placeholder='Descripcion de la actividad'></textarea><input name='fecha' type='date'><input name='responsable' placeholder='Responsable'><button class='btn'>Guardar Actividad</button></form></div>"
    return layout("Actividades", f"<div class='box'><a class='btn btn-ghost' href='/admin/administracion'>← Volver</a><h2>📝 ACTIVIDADES ADMINISTRATIVAS</h2><a class='btn' href='/admin/actividades?nuevo=1'>(+) AÑADIR Actividad</a></div>{form}<div class='box'><table><tr><th>Titulo</th><th>Descripcion</th><th>Fecha</th><th>Responsable</th></tr>{filas}</table></div>")
@app.route('/admin/finanzas-login', methods=['GET','POST'])
def finanzas_login():
    if session.get('tipo') not in ['admin']: return redirect('/login')
    if request.method == 'POST':
        c = get_db(); row = c.execute("SELECT valor FROM config WHERE clave='finanzas'").fetchone()
        clave_ok = row['valor'] if row else 'finanzas123'
        if request.form.get('clave_finanzas') == clave_ok:
            session['finanzas_ok'] = True; return redirect('/admin/finanzas')
        return layout("Finanzas", "<div class='box'><p>Contraseña de Finanzas incorrecta.</p><a class='btn' href='/admin/finanzas-login'>Intentar de nuevo</a></div>")
    return layout("Finanzas Login", "<div class='box'><a class='btn btn-ghost' href='/admin'>← Volver</a><h2>💰 FINANZAS - Contraseña</h2><p>Solo con contraseña puedes entrar a Finanzas.</p><form method='POST'><input name='clave_finanzas' type='password' placeholder='Contraseña de Finanzas' required><button class='btn'>Entrar a Finanzas</button></form><p>Clave inicial: <b>finanzas123</b> - Puedes cambiarla en USUARIOS</p></div>")
@app.route('/admin/finanzas')
def finanzas():
    if session.get('tipo') not in ['admin']: return redirect('/login')
    if not session.get('finanzas_ok'): return redirect('/admin/finanzas-login')
    return layout("Finanzas", "<div class='box'><a class='btn btn-ghost' href='/admin'>← Volver a Admin General</a><h1>💰 FINANZAS</h1><a class='btn' href='/admin/ofrendas'>🧺 OFRENDAS</a> <a class='btn' href='/admin/semillas'>🌱 SEMILLAS</a> <a class='btn' href='/admin/otras-entradas'>➕ OTRAS ENTRADAS</a> <a class='btn btn-gold' href='/admin/balance'>📊 BALANCE MENSUAL</a></div>")
@app.route('/admin/ofrendas', methods=['GET','POST'])
def ofrendas():
    if session.get('tipo') not in ['admin'] or not session.get('finanzas_ok'): return redirect('/admin/finanzas-login')
    c = get_db(); nuevo = request.args.get('nuevo','')
    if request.method == 'POST':
        c.execute("INSERT INTO ofrendas(fecha,cantidad,gastos,total) VALUES(?,?,?,?)", (request.form.get('fecha'), request.form.get('cantidad'), request.form.get('gastos'), request.form.get('total'))); c.commit(); return redirect('/admin/ofrendas')
    filas_q = c.execute("SELECT * FROM ofrendas ORDER BY id DESC").fetchall()
    filas = "".join([f"<tr><td>{x['fecha']}</td><td>{x['cantidad']} FCFA</td><td>{x['gastos']} FCFA</td><td>{x['total']} FCFA</td></tr>" for x in filas_q]) or "<tr><td colspan=4>Sin ofrendas.</td></tr>"
    form = ""
    if nuevo == '1': form = "<div class='box'><h2>Registrar Ofrendas del Culto</h2><form method='POST'><input name='fecha' type='date' required><input name='cantidad' placeholder='Cantidad de Ofrendas en FCFA' required><input name='gastos' placeholder='Gastos Inmediatos en FCFA'><input name='total' placeholder='Total Restante en FCFA'><button class='btn'>Guardar Ofrenda</button></form></div>"
    return layout("Ofrendas", f"<div class='box'><a class='btn btn-ghost' href='/admin/finanzas'>← Volver a Finanzas</a><h2>🧺 OFRENDAS</h2><a class='btn' href='/admin/ofrendas?nuevo=1'>(+) AÑADIR Ofrenda</a></div>{form}<div class='box'><table><tr><th>Fecha del Culto</th><th>Cantidad</th><th>Gastos Inmediatos</th><th>Total Restante</th></tr>{filas}</table></div>")
@app.route('/admin/semillas', methods=['GET','POST'])
def semillas():
    if session.get('tipo') not in ['admin'] or not session.get('finanzas_ok'): return redirect('/admin/finanzas-login')
    c = get_db(); nuevo = request.args.get('nuevo','')
    if request.method == 'POST':
        c.execute("INSERT INTO semillas(fecha,cantidad,predicador,gastos,total) VALUES(?,?,?,?,?)", (request.form.get('fecha'), request.form.get('cantidad'), request.form.get('predicador'), request.form.get('gastos'), request.form.get('total'))); c.commit(); return redirect('/admin/semillas')
    filas_q = c.execute("SELECT * FROM semillas ORDER BY id DESC").fetchall()
    filas = "".join([f"<tr><td>{x['fecha']}</td><td>{x['cantidad']} FCFA</td><td>{x['predicador']}</td><td>{x['gastos']} FCFA</td><td>{x['total']} FCFA</td></tr>" for x in filas_q]) or "<tr><td colspan=5>Sin semillas.</td></tr>"
    form = ""
    if nuevo == '1': form = "<div class='box'><h2>Registrar Semillas</h2><form method='POST'><input name='fecha' type='date' required><input name='cantidad' placeholder='Cantidad de Semilla en FCFA' required><input name='predicador' placeholder='Predicador'><input name='gastos' placeholder='Gastos Inmediatos en FCFA'><input name='total' placeholder='Total Restante en FCFA'><button class='btn'>Guardar Semilla</button></form></div>"
    return layout("Semillas", f"<div class='box'><a class='btn btn-ghost' href='/admin/finanzas'>← Volver a Finanzas</a><h2>🌱 SEMILLAS</h2><a class='btn' href='/admin/semillas?nuevo=1'>(+) AÑADIR Semilla</a></div>{form}<div class='box'><table><tr><th>Fecha del Culto</th><th>Cantidad</th><th>Predicador</th><th>Gastos</th><th>Total Restante</th></tr>{filas}</table></div>")
@app.route('/admin/otras-entradas', methods=['GET','POST'])
def otras_entradas():
    if session.get('tipo') not in ['admin'] or not session.get('finanzas_ok'): return redirect('/admin/finanzas-login')
    c = get_db(); nuevo = request.args.get('nuevo','')
    if request.method == 'POST':
        c.execute("INSERT INTO otras_entradas(fecha,origen,cantidad,nota) VALUES(?,?,?,?)", (request.form.get('fecha'), request.form.get('origen'), request.form.get('cantidad'), request.form.get('nota'))); c.commit(); return redirect('/admin/otras-entradas')
    filas_q = c.execute("SELECT * FROM otras_entradas ORDER BY id DESC").fetchall()
    filas = "".join([f"<tr><td>{x['fecha']}</td><td>{x['origen']}</td><td>{x['cantidad']} FCFA</td><td>{x['nota']}</td></tr>" for x in filas_q]) or "<tr><td colspan=4>Sin otras entradas.</td></tr>"
    form = ""
    if nuevo == '1': form = "<div class='box'><h2>Registrar Otra Entrada</h2><form method='POST'><input name='fecha' type='date' required><input name='origen' placeholder='Origen de la entrada - Ej: Donacion, Venta, Alquiler...' required><input name='cantidad' placeholder='Cantidad en FCFA'><input name='nota' placeholder='Nota / Detalle'><button class='btn'>Guardar Entrada</button></form></div>"
    return layout("Otras Entradas", f"<div class='box'><a class='btn btn-ghost' href='/admin/finanzas'>← Volver a Finanzas</a><h2>➕ OTRAS ENTRADAS</h2><a class='btn' href='/admin/otras-entradas?nuevo=1'>(+) AÑADIR Entrada</a></div>{form}<div class='box'><table><tr><th>Fecha</th><th>Origen</th><th>Cantidad</th><th>Nota</th></tr>{filas}</table></div>")
@app.route('/admin/balance', methods=['GET','POST'])
def balance():
    if session.get('tipo') not in ['admin'] or not session.get('finanzas_ok'): return redirect('/admin/finanzas-login')
    c = get_db(); tipo = request.args.get('tipo','recaudado')
    if request.method == 'POST':
        t = request.form.get('tipo')
        if t == 'recaudado': c.execute("INSERT INTO balance_recaudado(mes,total) VALUES(?,?)", (request.form.get('mes'), request.form.get('total')))
        elif t == 'deudas': c.execute("INSERT INTO balance_deudas(mes,nombre_deuda,cantidad) VALUES(?,?,?)", (request.form.get('mes'), request.form.get('nombre_deuda'), request.form.get('cantidad')))
        elif t == 'gastos': c.execute("INSERT INTO balance_gastos(mes,concepto,cantidad) VALUES(?,?,?)", (request.form.get('mes'), request.form.get('concepto'), request.form.get('cantidad')))
        elif t == 'restante': c.execute("INSERT INTO balance_restante(mes,total) VALUES(?,?)", (request.form.get('mes'), request.form.get('total')))
        c.commit(); return redirect(f'/admin/balance?tipo={t}')
    rec = "".join([f"<tr><td>{x['mes']}</td><td>{x['total']} FCFA</td></tr>" for x in c.execute("SELECT * FROM balance_recaudado ORDER BY id DESC").fetchall()]) or "<tr><td colspan=2>Sin datos.</td></tr>"
    deu = "".join([f"<tr><td>{x['mes']}</td><td>{x['nombre_deuda']}</td><td>{x['cantidad']} FCFA</td></tr>" for x in c.execute("SELECT * FROM balance_deudas ORDER BY id DESC").fetchall()]) or "<tr><td colspan=3>Sin deudas.</td></tr>"
    gas = "".join([f"<tr><td>{x['mes']}</td><td>{x['concepto']}</td><td>{x['cantidad']} FCFA</td></tr>" for x in c.execute("SELECT * FROM balance_gastos ORDER BY id DESC").fetchall()]) or "<tr><td colspan=3>Sin gastos.</td></tr>"
    res = "".join([f"<tr><td>{x['mes']}</td><td>{x['total']} FCFA</td></tr>" for x in c.execute("SELECT * FROM balance_restante ORDER BY id DESC").fetchall()]) or "<tr><td colspan=2>Sin datos.</td></tr>"
    return layout("Balance Mensual", f"<div class='box'><a class='btn btn-ghost' href='/admin/finanzas'>← Volver a Finanzas</a><h1>📊 BALANCE MENSUAL</h1></div><div class='box'><h2>💰 TOTAL RECAUDADO</h2><form method='POST'><input type='hidden' name='tipo' value='recaudado'><input name='mes' placeholder='Mes - Ej: Diciembre 2026'><input name='total' placeholder='Total Recaudado al Mes en FCFA'><button class='btn'>(+) Añadir Total Recaudado</button></form><table><tr><th>Mes</th><th>Total</th></tr>{rec}</table></div><div class='box'><h2>⚠️ DEUDAS</h2><form method='POST'><input type='hidden' name='tipo' value='deudas'><input name='mes' placeholder='Mes'><input name='nombre_deuda' placeholder='Nombre de la Deuda'><input name='cantidad' placeholder='Cantidad en FCFA'><button class='btn'>(+) Añadir Deuda</button></form><table><tr><th>Mes</th><th>Deuda</th><th>Cantidad</th></tr>{deu}</table></div><div class='box'><h2>🧾 GASTOS</h2><form method='POST'><input type='hidden' name='tipo' value='gastos'><input name='mes' placeholder='Mes'><input name='concepto' placeholder='Concepto del Gasto'><input name='cantidad' placeholder='Cantidad en FCFA'><button class='btn'>(+) Añadir Gasto</button></form><table><tr><th>Mes</th><th>Concepto</th><th>Cantidad</th></tr>{gas}</table></div><div class='box'><h2>✅ TOTAL RESTANTE</h2><form method='POST'><input type='hidden' name='tipo' value='restante'><input name='mes' placeholder='Mes'><input name='total' placeholder='Total Restante en FCFA'><button class='btn'>(+) Añadir Total Restante</button></form><table><tr><th>Mes</th><th>Total Restante</th></tr>{res}</table></div>")
@app.route('/admin/usuarios', methods=['GET','POST'])
def admin_usuarios():
    if session.get('tipo') not in ['admin']: return redirect('/login')
    c = get_db()
    if request.method == 'POST':
        if request.form.get('accion') == 'cambiar_admin':
            c.execute("UPDATE usuarios SET clave=? WHERE usuario='admin'", (request.form.get('nueva_clave'),)); c.commit()
            return layout("Usuarios", "<div class='box'><p>✅ Contraseña de Admin cambiada.</p><a class='btn' href='/admin/usuarios'>Volver</a></div>")
        if request.form.get('accion') == 'cambiar_finanzas':
            c.execute("UPDATE config SET valor=? WHERE clave='finanzas'", (request.form.get('nueva_finanzas'),)); c.commit()
            return layout("Usuarios", "<div class='box'><p>✅ Contraseña de Finanzas cambiada.</p><a class='btn' href='/admin/usuarios'>Volver</a></div>")
        if request.form.get('accion') == 'crear':
            c.execute("INSERT OR IGNORE INTO usuarios(usuario,clave,tipo) VALUES(?,?,?)", (request.form.get('usuario'), request.form.get('clave'), 'admin')); c.commit(); return redirect('/admin/usuarios')
    filas = "".join([f"<tr><td>{x['usuario']}</td><td>{x['tipo']}</td></tr>" for x in c.execute("SELECT * FROM usuarios").fetchall()])
    return layout("Usuarios", f"<div class='box'><a class='btn btn-ghost' href='/admin'>← Volver</a><h1>👤 USUARIOS - Cambiar Contraseñas</h1></div><div class='box'><h2>🔐 Cambiar Contraseña de Admin General</h2><form method='POST'><input type='hidden' name='accion' value='cambiar_admin'><input name='nueva_clave' placeholder='Nueva contraseña de Admin' required><button class='btn'>Cambiar Contraseña Admin</button></form></div><div class='box'><h2>💰 Cambiar Contraseña de FINANZAS</h2><form method='POST'><input type='hidden' name='accion' value='cambiar_finanzas'><input name='nueva_finanzas' placeholder='Nueva contraseña de Finanzas' required><button class='btn'>Cambiar Contraseña Finanzas</button></form></div><div class='box'><h2>➕ Crear Nuevo Usuario Admin</h2><form method='POST'><input type='hidden' name='accion' value='crear'><input name='usuario' placeholder='Nuevo usuario'><input name='clave' placeholder='Clave'><button class='btn'>Crear Usuario</button></form><table><tr><th>Usuario</th><th>Tipo</th></tr>{filas}</table></div>")
@app.route('/admin/mensajeria')
def mensajeria():
    if session.get('tipo') not in ['admin']: return redirect('/login')
    c = get_db(); filas_q = c.execute("SELECT r.*, a.titulo as titulo_anuncio FROM respuestas_anuncios r LEFT JOIN anuncios a ON a.id=r.anuncio_id ORDER BY r.id DESC").fetchall()
    filas = "".join([f"<tr><td>{x['titulo_anuncio'] or ''}</td><td>{x['nombre']} {x['apellidos']}</td><td>{x['responsabilidad']}</td><td>{x['respuesta']}</td><td>{x['fecha']}</td></tr>" for x in filas_q]) or "<tr><td colspan=5>Sin mensajes aun.</td></tr>"
    return layout("Mensajeria", f"<div class='box'><a class='btn btn-ghost' href='/admin'>← Volver</a><h1>💬 MENSAJERIA - Respuestas a Anuncios</h1><p>Aqui llegan todas las respuestas de Publico > Anuncios.</p></div><div class='box'><table><tr><th>Anuncio</th><th>Nombre</th><th>Responsabilidad</th><th>Respuesta</th><th>Fecha</th></tr>{filas}</table></div>")
@app.route('/admin/anuncios', methods=['GET','POST'])
def admin_anuncios():
    if session.get('tipo') not in ['admin']: return redirect('/login')
    c = get_db(); nuevo = request.args.get('nuevo','')
    if request.method == 'POST':
        c.execute("INSERT INTO anuncios(titulo,texto,fecha) VALUES(?,?,?)", (request.form.get('titulo'), request.form.get('texto'), request.form.get('fecha'))); c.commit(); return redirect('/admin/anuncios')
    filas_q = c.execute("SELECT * FROM anuncios ORDER BY id DESC").fetchall()
    filas = "".join([f"<tr><td>{x['titulo']}</td><td>{x['texto']}</td><td>{x['fecha']}</td></tr>" for x in filas_q]) or "<tr><td colspan=3>Sin anuncios.</td></tr>"
    form = ""
    if nuevo == '1': form = "<div class='box'><h2>Publicar Anuncio - Sale LO PRIMERO en Publico</h2><form method='POST'><input name='titulo' placeholder='Titulo del anuncio' required><textarea name='texto' placeholder='Texto del anuncio...' required></textarea><input name='fecha' type='date'><button class='btn'>Publicar Anuncio</button></form></div>"
    return layout("Anuncios Admin", f"<div class='box'><a class='btn btn-ghost' href='/admin'>← Volver</a><h2>📢 ANUNCIOS - Crear para Publico</h2><p>Para crear un anuncio, entra aqui. Para ver las respuestas, ve a MENSAJERIA.</p><a class='btn' href='/admin/anuncios?nuevo=1'>(+) Crear Anuncio</a> <a class='btn btn-gold' href='/admin/mensajeria'>Ver Respuestas →</a></div>{form}<div class='box'><table><tr><th>Titulo</th><th>Texto</th><th>Fecha</th></tr>{filas}</table></div>")
if __name__ == '__main__':
    with app.app_context(): init_db()
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
