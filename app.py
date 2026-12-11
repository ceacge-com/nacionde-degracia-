import os, sqlite3
from flask import Flask, request, redirect, session, g, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'nacion-de-gracia-secreto-2026'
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
    CREATE TABLE IF NOT EXISTS miembros(id INTEGER PRIMARY KEY, nombre TEXT, telefono TEXT, barrio TEXT, fecha TEXT);
    CREATE TABLE IF NOT EXISTS diezmos(id INTEGER PRIMARY KEY, nombre TEXT, monto REAL, fecha TEXT, metodo TEXT);
    CREATE TABLE IF NOT EXISTS ofrendas(id INTEGER PRIMARY KEY, monto REAL, fecha TEXT, culto TEXT);
    CREATE TABLE IF NOT EXISTS gastos(id INTEGER PRIMARY KEY, concepto TEXT, monto REAL, fecha TEXT);
    CREATE TABLE IF NOT EXISTS oraciones(id INTEGER PRIMARY KEY, titulo TEXT, texto TEXT);
    CREATE TABLE IF NOT EXISTS imagenes(id INTEGER PRIMARY KEY, archivo TEXT, titulo TEXT);
    """)
    if not db.execute("SELECT * FROM usuarios WHERE user='admin'").fetchone():
        db.execute("INSERT INTO usuarios(user,pass) VALUES(?,?)", ('admin', generate_password_hash('1234')))
    if not db.execute("SELECT * FROM oraciones").fetchone():
        db.execute("INSERT INTO oraciones(titulo,texto) VALUES(?,?)", ('Oración del Día', 'Señor, gracias por tu gracia. Bendice a cada familia de Nación de Gracia en Bata. Amén.'))
    db.commit()

def layout(titulo, contenido):
    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{titulo} - NACION DE GRACIA</title><style>
    *{{box-sizing:border-box}} body{{margin:0;font-family:'Segoe UI',Arial,sans-serif;color:#fff;background:#020617 url('https://raw.githubusercontent.com/ceacge-com/nacionde-degracia/main/fondo.jpg') no-repeat center center fixed;background-size:cover;min-height:100vh}}
    .top{{background:rgba(2,6,23,0.9);backdrop-filter:blur(10px);color:#fff;padding:16px 20px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;border-bottom:2px solid #ec4899;position:sticky;top:0;z-index:10}}
    .top b{{font-size:22px;letter-spacing:1px}} .top span{{color:#38bdf8}} .top a{{color:#fff;text-decoration:none;background:#0ea5e9;padding:9px 16px;border-radius:25px;font-weight:bold;font-size:14px}}
    .wrap{{max-width:1100px;margin:auto;padding:16px}}
    .box{{background:rgba(13,17,23,0.92);border:1px solid #30363d;border-radius:18px;padding:20px;margin-bottom:16px;box-shadow:0 10px 30px rgba(0,0,0,0.5)}}
    .hero{{background:linear-gradient(135deg,rgba(14,165,233,0.35),rgba(236,72,153,0.35));border:1px solid #38bdf8;padding:24px;border-radius:18px;margin-bottom:16px;text-align:center}}
    h1,h2{{color:#fff;margin:10px 0}} h1{{font-size:28px}} h2{{font-size:22px;color:#38bdf8}} p{{color:#cbd5e1}}
    input,select,textarea{{width:100%;padding:12px;margin:7px 0;border:1px solid #30363d;border-radius:12px;font-size:15px;background:#0d1117;color:#fff}}
    .btn{{display:inline-block;background:#0ea5e9;color:#fff;padding:11px 20px;border-radius:25px;text-decoration:none;font-weight:bold;margin:5px 3px;border:0;cursor:pointer}}
    .btn-gold{{background:#ec4899}} .btn-ghost{{background:#21262d;color:#fff}}
    table{{width:100%;border-collapse:collapse;border-radius:12px;overflow:hidden}} th{{background:#0ea5e9;color:#fff;padding:11px;text-align:left}} td{{padding:10px;border-bottom:1px solid #30363d;color:#e2e8f0}} tr:nth-child(even) td{{background:#161b22}}
    img{{max-width:100%;border-radius:14px}} .oracion{{font-size:21px;font-weight:bold;text-align:center;line-height:1.7;color:#fff;background:linear-gradient(180deg,#0ea5e9,#ec4899);padding:24px;border-radius:18px}}
    .badge{{background:#ec4899;color:#fff;padding:6px 14px;border-radius:25px;font-weight:bold;font-size:13px}}
    a{{color:#38bdf8}}
    </style></head><body><div class='top'><b>⛪ <span>NACION</span> DE GRACIA</b><div><a href='/'>Inicio</a> <a href='/login'>Admin</a></div></div><div class='wrap'>{contenido}<p style='text-align:center;color:#94a3b8;font-size:13px'>Nacion de Gracia - Bata, Guinea Ecuatorial | Fe, Familia y Gracia</p></div></body></html>"""

def login_required():
    return 'user' in session

@app.route('/')
def inicio():
    db = get_db()
    oracion = db.execute("SELECT * FROM oraciones ORDER BY id DESC LIMIT 1").fetchone()
    imgs = db.execute("SELECT * FROM imagenes ORDER BY id DESC LIMIT 6").fetchall()
    gal = "".join([f"<img src='/uploads/{i['archivo']}'><p>{i['titulo']}</p>" for i in imgs])
    return layout("Inicio", f"""
    <div class='hero'><h1>⛪ NACION DE GRACIA</h1><p>Bienvenidos a la casa de Dios en Bata. Fe, Familia y Gracia.</p><span class='badge'>BATA - GUINEA ECUATORIAL</span><br><br><a class='btn' href='/publico'>Ver Publico</a> <a class='btn btn-gold' href='/login'>Entrar Admin</a></div>
    <div class='box'><h2>🙏 Oración del Día</h2><div class='oracion'>{oracion['texto'] if oracion else ''}</div></div>
    <div class='box'><h2>📸 Galería</h2>{gal if gal else '<p>Aún no hay fotos. El admin puede subir desde el panel.</p>'}</div>
    <div class='box'><h2>📍 Información</h2><p><b>Cultos:</b> Domingo 10:00 - Miércoles 18:00<br><b>Lugar:</b> Bata, Guinea Ecuatorial<br><b>Pastor:</b> Nacion de Gracia</p></div>
    """)

@app.route('/publico')
def publico():
    db = get_db()
    oracion = db.execute("SELECT * FROM oraciones ORDER BY id DESC LIMIT 1").fetchone()
    imgs = db.execute("SELECT * FROM imagenes ORDER BY id DESC").fetchall()
    gal = "".join([f"<div><img src='/uploads/{i['archivo']}'><p>{i['titulo']}</p></div>" for i in imgs])
    return layout("Publico", f"<div class='box'><h2>🙏 Oración</h2><div class='oracion'>{oracion['texto'] if oracion else ''}</div></div><div class='box'><h2>📸 Fotos de la Iglesia</h2>{gal}</div><a class='btn' href='/'>Volver</a>")

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        db = get_db()
        u = db.execute("SELECT * FROM usuarios WHERE user=?", (request.form['user'],)).fetchone()
        if u and check_password_hash(u['pass'], request.form['pass']):
            session['user'] = u['user']
            return redirect('/admin')
        return layout("Login", "<div class='box'><p>Usuario o contraseña incorrecta</p><a class='btn' href='/login'>Intentar de nuevo</a></div>")
    return layout("Login", "<div class='box'><h2>🔐 Entrar Admin</h2><form method='post'><input name='user' placeholder='Usuario' required><input type='password' name='pass' placeholder='Contraseña' required><button class='btn'>Entrar</button></form><p>Usuario: admin / Contraseña: 1234</p></div>")

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

@app.route('/admin')
def admin():
    if not login_required(): return redirect('/login')
    db = get_db()
    total_diezmos = db.execute("SELECT SUM(monto) as t FROM diezmos").fetchone()['t'] or 0
    total_ofrendas = db.execute("SELECT SUM(monto) as t FROM ofrendas").fetchone()['t'] or 0
    total_gastos = db.execute("SELECT SUM(monto) as t FROM gastos").fetchone()['t'] or 0
    total_miembros = db.execute("SELECT COUNT(*) as t FROM miembros").fetchone()['t']
    return layout("Admin", f"""
    <div class='box'><h2>👋 Panel Admin - Nacion de Gracia</h2><p>Miembros: <b>{total_miembros}</b> | Diezmos: <b>{total_diezmos} FCFA</b> | Ofrendas: <b>{total_ofrendas} FCFA</b> | Gastos: <b>{total_gastos} FCFA</b> | Balance: <b>{total_diezmos+total_ofrendas-total_gastos} FCFA</b></p>
    <a class='btn' href='/admin/miembros'>👥 Miembros</a> <a class='btn' href='/admin/diezmos'>💰 Diezmos</a> <a class='btn' href='/admin/ofrendas'>🎁 Ofrendas</a> <a class='btn' href='/admin/gastos'>🧾 Gastos</a> <a class='btn btn-gold' href='/admin/oracion'>🙏 Oración</a> <a class='btn btn-gold' href='/admin/imagenes'>📸 Imágenes</a> <a class='btn btn-ghost' href='/logout'>Salir</a></div>
    """)

@app.route('/admin/miembros', methods=['GET','POST'])
def miembros():
    if not login_required(): return redirect('/login')
    db = get_db()
    if request.method == 'POST':
        db.execute("INSERT INTO miembros(nombre,telefono,barrio,fecha) VALUES(?,?,?,date('now'))", (request.form['nombre'], request.form['telefono'], request.form['barrio']))
        db.commit()
        return redirect('/admin/miembros')
    rows = db.execute("SELECT * FROM miembros ORDER BY id DESC").fetchall()
    tr = "".join([f"<tr><td>{r['nombre']}</td><td>{r['telefono']}</td><td>{r['barrio']}</td><td>{r['fecha']}</td></tr>" for r in rows])
    return layout("Miembros", f"<div class='box'><h2>👥 Miembros</h2><form method='post'><input name='nombre' placeholder='Nombre completo' required><input name='telefono' placeholder='Teléfono'><input name='barrio' placeholder='Barrio'><button class='btn'>Añadir Miembro</button></form></div><div class='box'><table><tr><th>Nombre</th><th>Teléfono</th><th>Barrio</th><th>Fecha</th></tr>{tr}</table></div><a class='btn' href='/admin'>Volver</a>")

@app.route('/admin/diezmos', methods=['GET','POST'])
def diezmos():
    if not login_required(): return redirect('/login')
    db = get_db()
    if request.method == 'POST':
        db.execute("INSERT INTO diezmos(nombre,monto,fecha,metodo) VALUES(?,?,date('now'),?)", (request.form['nombre'], request.form['monto'], request.form['metodo']))
        db.commit()
        return redirect('/admin/diezmos')
    rows = db.execute("SELECT * FROM diezmos ORDER BY id DESC").fetchall()
    tr = "".join([f"<tr><td>{r['nombre']}</td><td>{r['monto']} FCFA</td><td>{r['fecha']}</td><td>{r['metodo']}</td></tr>" for r in rows])
    total = sum([r['monto'] for r in rows])
    return layout("Diezmos", f"<div class='box'><h2>💰 Diezmos - Total: {total} FCFA</h2><form method='post'><input name='nombre' placeholder='Nombre' required><input type='number' name='monto' placeholder='Monto FCFA' required><select name='metodo'><option>Efectivo</option><option>Transferencia</option><option>Orange Money</option><option>Muni</option></select><button class='btn'>Registrar Diezmo</button></form></div><div class='box'><table><tr><th>Nombre</th><th>Monto</th><th>Fecha</th><th>Método</th></tr>{tr}</table></div><a class='btn' href='/admin'>Volver</a>")

@app.route('/admin/ofrendas', methods=['GET','POST'])
def ofrendas():
    if not login_required(): return redirect('/login')
    db = get_db()
    if request.method == 'POST':
        db.execute("INSERT INTO ofrendas(monto,fecha,culto) VALUES(?,date('now'),?)", (request.form['monto'], request.form['culto']))
        db.commit()
        return redirect('/admin/ofrendas')
    rows = db.execute("SELECT * FROM ofrendas ORDER BY id DESC").fetchall()
    tr = "".join([f"<tr><td>{r['monto']} FCFA</td><td>{r['fecha']}</td><td>{r['culto']}</td></tr>" for r in rows])
    return layout("Ofrendas", f"<div class='box'><h2>🎁 Ofrendas</h2><form method='post'><input type='number' name='monto' placeholder='Monto FCFA' required><input name='culto' placeholder='Culto - Ej: Domingo'><button class='btn'>Registrar Ofrenda</button></form></div><div class='box'><table><tr><th>Monto</th><th>Fecha</th><th>Culto</th></tr>{tr}</table></div><a class='btn' href='/admin'>Volver</a>")

@app.route('/admin/gastos', methods=['GET','POST'])
def gastos():
    if not login_required(): return redirect('/login')
    db = get_db()
    if request.method == 'POST':
        db.execute("INSERT INTO gastos(concepto,monto,fecha) VALUES(?,?,date('now'))", (request.form['concepto'], request.form['monto']))
        db.commit()
        return redirect('/admin/gastos')
    rows = db.execute("SELECT * FROM gastos ORDER BY id DESC").fetchall()
    tr = "".join([f"<tr><td>{r['concepto']}</td><td>{r['monto']} FCFA</td><td>{r['fecha']}</td></tr>" for r in rows])
    return layout("Gastos", f"<div class='box'><h2>🧾 Gastos</h2><form method='post'><input name='concepto' placeholder='Concepto - Ej: Luz, Sillas' required><input type='number' name='monto' placeholder='Monto FCFA' required><button class='btn'>Registrar Gasto</button></form></div><div class='box'><table><tr><th>Concepto</th><th>Monto</th><th>Fecha</th></tr>{tr}</table></div><a class='btn' href='/admin'>Volver</a>")

@app.route('/admin/oracion', methods=['GET','POST'])
def oracion_admin():
    if not login_required(): return redirect('/login')
    db = get_db()
    if request.method == 'POST':
        db.execute("INSERT INTO oraciones(titulo,texto) VALUES(?,?)", ('Oración del Día', request.form['texto']))
        db.commit()
        return redirect('/')
    return layout("Oración", "<div class='box'><h2>🙏 Cambiar Oración del Día</h2><form method='post'><textarea name='texto' rows='5' placeholder='Escribe la oración...' required></textarea><button class='btn'>Publicar Oración</button></form></div><a class='btn' href='/admin'>Volver</a>")

@app.route('/admin/imagenes', methods=['GET','POST'])
def imagenes_admin():
    if not login_required(): return redirect('/login')
    db = get_db()
    if request.method == 'POST':
        f = request.files.get('foto')
        if f and f.filename:
            fn = secure_filename(f.filename)
            f.save(os.path.join(UPLOAD, fn))
            db.execute("INSERT INTO imagenes(archivo,titulo) VALUES(?,?)", (fn, request.form['titulo']))
            db.commit()
            return redirect('/admin/imagenes')
    rows = db.execute("SELECT * FROM imagenes ORDER BY id DESC").fetchall()
    gal = "".join([f"<div><img src='/uploads/{r['archivo']}' width='200'><p>{r['titulo']}</p></div>" for r in rows])
    return layout("Imágenes", f"<div class='box'><h2>📸 Subir Foto</h2><form method='post' enctype='multipart/form-data'><input name='titulo' placeholder='Título de la foto'><input type='file' name='foto' required><button class='btn'>Subir</button></form></div><div class='box'><h2>Galería</h2>{gal}</div><a class='btn' href='/admin'>Volver</a>")

@app.route('/uploads/<path:filename>')
def uploads(filename):
    return send_from_directory(UPLOAD, filename)

if __name__ == '__main__':
    with app.app_context(): init_db()
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
