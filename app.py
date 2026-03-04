from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__, template_folder='template')
app.secret_key = 'mi_clave_secreta_super_segura'

usuarios_db = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/registro', methods=['GET', 'POST'])
def registro():
    errores = []
    nombre = correo = usuario = ''
    if request.method == 'POST':
        nombre = request.form.get('nombre', '')
        correo = request.form.get('correo', '')
        usuario = request.form.get('usuario', '')
        password = request.form.get('password', '')
        confirm = request.form.get('confirm', '')

        if usuario in usuarios_db:
            errores.append('El nombre de usuario ya está en uso.')
        if password != confirm:
            errores.append('Las contraseñas no coinciden.')

        if not errores:
            usuarios_db[usuario] = {
                'password': generate_password_hash(password),
                'nombre': nombre,
                'correo': correo
            }
            flash('Registro exitoso. Ahora puedes iniciar sesión.', 'success')
            return redirect(url_for('login'))

    return render_template('registro.html', errores=errores, nombre=nombre, correo=correo, usuario=usuario)

@app.route('/login', methods=['GET', 'POST'])
def login():
    usuario = ''
    if request.method == 'POST':
        usuario = request.form.get('usuario', '')
        password = request.form.get('password', '')

        user_data = usuarios_db.get(usuario)

        if user_data and check_password_hash(user_data['password'], password):
            session['usuario'] = usuario
            flash('¡Has iniciado sesión correctamente!', 'success')
            return redirect(url_for('perfil'))
        else:
            flash('Credenciales incorrectas. Inténtalo de nuevo.', 'danger')

    return render_template('login.html', usuario=usuario)

@app.route('/perfil')
def perfil():
    if 'usuario' not in session:
        flash('Por favor inicia sesión para ver tu perfil.', 'warning')
        return redirect(url_for('login'))

    usuario = session['usuario']
    datos = usuarios_db.get(usuario, {})
    return render_template('perfil.html', usuario=usuario, datos=datos)

@app.route('/logout')
def logout():
    session.pop('usuario', None)
    flash('Has cerrado sesión.', 'info')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)