from flask import Flask, render_template, request, session
from database import (inserir_usuario, buscar_usuario, buscar_reservas_usuario, buscar_espacos, reservar_espaco, buscar_espaco, horario_disponivel, buscar_reserva, cancelar_reserva)
from werkzeug.security import (generate_password_hash, check_password_hash)
import sqlite3
from flask import flash, redirect, url_for

app = Flask(
    __name__,
    template_folder='../templates',
    static_folder='../static'
)

app.secret_key = 'sportbrasil123'

@app.route('/')
def inicio():

    return render_template('index.html')

@app.route('/cadastro')
def tela_cadastro():

    return render_template('cadastro.html')

@app.route('/cadastro', methods=['POST'])
def cadastrar():

    nome = request.form['nome']

    email = request.form['email']

    telefone = request.form['telefone']

    senha = generate_password_hash(
        request.form['senha']
    )

    cadastro = inserir_usuario(
        nome,
        email,
        telefone,
        senha
    )

    if cadastro:

        return f'''

            <script>

                alert("Cadastro realizado com sucesso!");

                window.location.href = "/login";

            </script>
            
            '''

    return '''

        <script>

            alert("Este e-mail já está cadastrado!");

            window.location.href = "/cadastro";

        </script>

        '''

@app.route('/perfil')
def perfil():

    if 'usuario_id' not in session:

        return '''

        <script>

            alert("Você precisa fazer login para acessar seu perfil.");

            window.location.href = "/cadastro";

        </script>

        '''

    usuario_id = session['usuario_id']

    conexao = sqlite3.connect('database.db')

    cursor = conexao.cursor()

    cursor.execute(
        '''
        SELECT id, nome, email, telefone
        FROM usuarios
        WHERE id = ?
        ''',
        (usuario_id,)
    )

    usuario = cursor.fetchone()

    conexao.close()

    reservas = buscar_reservas_usuario(usuario_id)

    return render_template(
        'perfil.html',
        nome=usuario[1],
        email=usuario[2],
        telefone=usuario[3],
        reservas=reservas
    )

@app.route('/espacos')
def espacos():

    lista_espacos = buscar_espacos()

    return render_template(
        'espacos.html',
        espacos=lista_espacos
    )

@app.route('/login')
def tela_login():

    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():

    email = request.form['email']

    senha = request.form['senha']

    usuario = buscar_usuario(email)

    if usuario is None:

        return 'Usuário não encontrado'

    senha_banco = usuario[4]

    if check_password_hash(
    senha_banco,
    senha
):

        session['usuario_id'] = usuario[0]

        reservas = buscar_reservas_usuario(usuario[0])

        return render_template(
            'perfil.html',
            nome=usuario[1],
            email=usuario[2],
            telefone=usuario[3],
            reservas=reservas
        )


    return 'Senha incorreta'

@app.route('/logout')
def logout():

    session.clear()

    return render_template('login.html')

@app.route('/usuarios')
def listar_usuarios():

    conexao = sqlite3.connect('database.db')

    cursor = conexao.cursor()

    cursor.execute('SELECT id, nome, email, telefone FROM usuarios')

    usuarios = cursor.fetchall()

    conexao.close()

    return str(usuarios)

@app.route('/reserva/<int:id>')
def tela_reserva(id):

    if 'usuario_id' not in session:

        flash('Você precisa estar logado para reservar.')

        return redirect(url_for('tela_login'))

    espaco = buscar_espaco(id)

    return render_template(

        'reserva.html',

        espaco=espaco

    )

@app.route('/reservar', methods=['POST'])
def confirmar_reserva():

    if 'usuario_id' not in session:

        flash('Faça login primeiro.')

        return redirect(url_for('tela_login'))

    usuario_id = session['usuario_id']

    espaco_id = request.form['espaco_id']

    data = request.form['data']

    horario = request.form['horario']

    if not horario_disponivel(
        espaco_id,
        data,
        horario
    ):

        return f'''

    <script>

        alert("Este horário já está reservado.");

        window.history.back();

    </script>

    '''

    espaco = buscar_espaco(int(espaco_id))

    valor = espaco[4]

    reservar_espaco(

        usuario_id,

        espaco_id,

        data,

        horario,

        valor

    )

    flash('Reserva realizada com sucesso!')

    return redirect(url_for('perfil'))

@app.route('/cancelar/<int:id_reserva>')
def cancelar(id_reserva):

    if 'usuario_id' not in session:

        flash('Faça login primeiro.')

        return redirect(url_for('tela_login'))

    reserva = buscar_reserva(id_reserva)

    if reserva is None:

        flash('Reserva não encontrada.')

        return redirect(url_for('perfil'))

    multa = reserva[5] * 0.25

    cancelar_reserva(id_reserva)

    flash(
        f'Reserva cancelada com sucesso! Multa de cancelamento: R$ {multa:.2f}'
    )

    return redirect(url_for('perfil'))

if __name__ == '__main__':

    app.run(debug=True)




