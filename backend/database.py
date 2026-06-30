import sqlite3

def criar_banco():

    conexao = sqlite3.connect('database.db')

    cursor = conexao.cursor()


    cursor.execute('''

    CREATE TABLE IF NOT EXISTS usuarios(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        nome TEXT NOT NULL,

        email TEXT UNIQUE NOT NULL,

        telefone TEXT,

        senha TEXT NOT NULL

    )

    ''')


    cursor.execute('''

    CREATE TABLE IF NOT EXISTS espacos(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        nome TEXT NOT NULL,

        tipo TEXT,

        endereco TEXT,

        valor_hora REAL,

        disponivel TEXT

    )

    ''')


    cursor.execute('''

    CREATE TABLE IF NOT EXISTS reservas(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        usuario_id INTEGER NOT NULL,

        espaco_id INTEGER NOT NULL,

        data TEXT NOT NULL,

        horario TEXT NOT NULL,

        valor REAL NOT NULL,

        FOREIGN KEY(usuario_id) REFERENCES usuarios(id),

        FOREIGN KEY(espaco_id) REFERENCES espacos(id)

    )

    ''')


    conexao.commit()

    conexao.close()

def inserir_usuario(nome, email, telefone, senha):

    try:

        with sqlite3.connect('database.db', timeout=10) as conexao:

            cursor = conexao.cursor()

            cursor.execute(

                '''

                INSERT INTO usuarios(

                    nome,

                    email,

                    telefone,

                    senha

                )

                VALUES (?, ?, ?, ?)

                ''',

                (

                    nome,

                    email,

                    telefone,

                    senha

                )

            )

            conexao.commit()

            return True

    except sqlite3.IntegrityError:

        return False

def buscar_usuario(email):

    conexao = sqlite3.connect('database.db')

    cursor = conexao.cursor()

    cursor.execute(

        '''

        SELECT id, nome, email, telefone, senha

        FROM usuarios

        WHERE email = ?

        ''',

        (email,)

    )

    usuario = cursor.fetchone()

    conexao.close()

    return usuario

def buscar_reservas_usuario(usuario_id):

    conexao = sqlite3.connect('database.db')

    cursor = conexao.cursor()

    cursor.execute(

        '''
        SELECT

            reservas.id,

            espacos.nome,

            reservas.data,

            reservas.horario,

            reservas.valor

        FROM reservas

        INNER JOIN espacos

        ON reservas.espaco_id = espacos.id

        WHERE reservas.usuario_id = ?

        ''',

        (usuario_id,)

    )


    reservas = cursor.fetchall()

    conexao.close()

    return reservas

def inserir_espaco(nome, tipo, endereco, valor_hora, disponivel):

    conexao = sqlite3.connect('database.db')

    cursor = conexao.cursor()

    cursor.execute(

        '''
        INSERT INTO espacos(
            nome,
            tipo,
            endereco,
            valor_hora,
            disponivel
        )

        VALUES (?, ?, ?, ?, ?)
        ''',

        (
            nome,
            tipo,
            endereco,
            valor_hora,
            disponivel
        )

    )

    conexao.commit()

    conexao.close()

def buscar_espacos():

    conexao = sqlite3.connect('database.db')

    cursor = conexao.cursor()

    cursor.execute(
        '''
        SELECT
            id,
            nome,
            tipo,
            endereco,
            valor_hora,
            disponivel
        FROM espacos
        '''
    )

    espacos = cursor.fetchall()

    conexao.close()

    return espacos

def buscar_espaco(id):

    conexao = sqlite3.connect('database.db')

    cursor = conexao.cursor()

    cursor.execute(

        '''
        SELECT id, nome, tipo, endereco, valor_hora
        FROM espacos
        WHERE id = ?
        ''',

        (id,)

    )

    espaco = cursor.fetchone()

    conexao.close()

    return espaco

def reservar_espaco(
    usuario_id,
    espaco_id,
    data,
    horario,
    valor
):

    conexao = sqlite3.connect("database.db")

    cursor = conexao.cursor()

    cursor.execute(
        """
        INSERT INTO reservas(
            usuario_id,
            espaco_id,
            data,
            horario,
            valor
        )

        VALUES (?, ?, ?, ?, ?)
        """,

        (
            usuario_id,
            espaco_id,
            data,
            horario,
            valor
        )

    )

    conexao.commit()

    conexao.close()

def horario_disponivel(espaco_id, data, horario):

    conexao = sqlite3.connect('database.db')

    cursor = conexao.cursor()

    cursor.execute(
        '''
        SELECT id
        FROM reservas
        WHERE espaco_id = ?
        AND data = ?
        AND horario = ?
        ''',
        (
            espaco_id,
            data,
            horario
        )
    )

    reserva = cursor.fetchone()

    conexao.close()

    return reserva is None

def buscar_reserva(id_reserva):

    conexao = sqlite3.connect('database.db')

    cursor = conexao.cursor()

    cursor.execute(

        '''

        SELECT

            id,

            usuario_id,

            espaco_id,

            data,

            horario,

            valor

        FROM reservas

        WHERE id = ?

        ''',

        (id_reserva,)

    )

    reserva = cursor.fetchone()

    conexao.close()

    return reserva

def cancelar_reserva(id_reserva):

    conexao = sqlite3.connect('database.db')

    cursor = conexao.cursor()

    cursor.execute(

        '''
        DELETE FROM reservas
        WHERE id = ?
        ''',

        (id_reserva,)

    )

    conexao.commit()

    conexao.close()

if __name__ == '__main__':




    criar_banco()

    print('Banco criado com sucesso')






    