"""
Testes Unitários — SportBrasil (database.py)
============================================
Execute da raiz do projeto:
    python -m pytest tests/test_database.py -v

O conftest.py nesta pasta adiciona backend/ ao sys.path automaticamente.
"""

import unittest
import sqlite3
import os
import tempfile

import database  # resolvido via conftest.py

# ─── Schema idêntico ao do banco real ────────────────────────────────────────
SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS usuarios (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    nome     TEXT    NOT NULL,
    email    TEXT    UNIQUE NOT NULL,
    telefone TEXT,
    senha    TEXT    NOT NULL
);
CREATE TABLE IF NOT EXISTS espacos (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    nome       TEXT    NOT NULL,
    tipo       TEXT,
    endereco   TEXT,
    valor_hora REAL,
    disponivel TEXT
);
CREATE TABLE IF NOT EXISTS reservas (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL,
    espaco_id  INTEGER NOT NULL,
    data       TEXT    NOT NULL,
    horario    TEXT    NOT NULL,
    valor      REAL    NOT NULL,
    FOREIGN KEY(usuario_id) REFERENCES usuarios(id),
    FOREIGN KEY(espaco_id)  REFERENCES espacos(id)
);
"""


class TestDatabase(unittest.TestCase):

    # ── Fixture ───────────────────────────────────────────────────────────────
    def setUp(self):
        """Cria um arquivo .db temporário exclusivo para cada teste."""
        self._tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self._db_path = self._tmp.name
        self._tmp.close()

        conn = sqlite3.connect(self._db_path)
        conn.executescript(SCHEMA_SQL)
        conn.commit()
        conn.close()

        # Redireciona sqlite3.connect do módulo para o banco temporário
        self._orig_connect = sqlite3.connect

        db_path = self._db_path

        def fake_connect(path, **kwargs):
            return self._orig_connect(db_path, **kwargs)

        sqlite3.connect = fake_connect

    def tearDown(self):
        """Restaura connect original e apaga o banco temporário."""
        sqlite3.connect = self._orig_connect
        try:
            os.unlink(self._db_path)
        except OSError:
            pass

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _criar_usuario(self, email="u@test.com"):
        database.inserir_usuario("Usuário Teste", email, "(86)9000-0000", "senha")
        return database.buscar_usuario(email)[0]

    def _criar_espaco(self):
        database.inserir_espaco("Quadra A", "futebol", "Rua X, 1", 50.0, "sim")
        conn = sqlite3.connect(self._db_path)
        eid = conn.execute(
            "SELECT id FROM espacos ORDER BY id DESC LIMIT 1"
        ).fetchone()[0]
        conn.close()
        return eid

    # ─────────────────────────────────────────────────────────────────────────
    # ✅ 1. TESTE DE CADASTRO DE USUÁRIO
    # ─────────────────────────────────────────────────────────────────────────
    def test_cadastro_sucesso_retorna_true(self):
        resultado = database.inserir_usuario("Maria", "maria@email.com", "", "123")
        self.assertTrue(resultado, "Cadastro válido deve retornar True")

    def test_cadastro_email_duplicado_retorna_false(self):
        database.inserir_usuario("João", "joao@email.com", "", "abc")
        resultado = database.inserir_usuario("João 2", "joao@email.com", "", "xyz")
        self.assertFalse(resultado, "E-mail duplicado deve retornar False")

    def test_cadastro_persiste_campos_corretos(self):
        database.inserir_usuario("Ana Costa", "ana@email.com", "(11)9-0000", "pass")
        u = database.buscar_usuario("ana@email.com")
        self.assertIsNotNone(u)
        self.assertEqual(u[1], "Ana Costa")
        self.assertEqual(u[2], "ana@email.com")
        self.assertEqual(u[3], "(11)9-0000")

    # ─────────────────────────────────────────────────────────────────────────
    # ✅ 2. TESTE DE BUSCA DE USUÁRIO
    # ─────────────────────────────────────────────────────────────────────────
    def test_busca_usuario_existente_retorna_dados(self):
        database.inserir_usuario("Pedro", "pedro@email.com", "", "s3cr3t")
        u = database.buscar_usuario("pedro@email.com")
        self.assertIsNotNone(u, "Usuário existente deve ser encontrado")
        self.assertEqual(u[2], "pedro@email.com")

    def test_busca_usuario_inexistente_retorna_none(self):
        u = database.buscar_usuario("ninguem@email.com")
        self.assertIsNone(u, "E-mail não cadastrado deve retornar None")

    def test_busca_usuario_retorna_id_inteiro(self):
        database.inserir_usuario("Lúcia", "lucia@email.com", "", "pwd")
        u = database.buscar_usuario("lucia@email.com")
        self.assertIsInstance(u[0], int)
        self.assertGreater(u[0], 0)

    # ─────────────────────────────────────────────────────────────────────────
    # ✅ 3. TESTE DE CRIAÇÃO DE RESERVA
    # ─────────────────────────────────────────────────────────────────────────
    def test_criar_reserva_persiste_registro(self):
        uid = self._criar_usuario()
        eid = self._criar_espaco()
        database.reservar_espaco(uid, eid, "2025-08-10", "09:00", 50.0)
        reservas = database.buscar_reservas_usuario(uid)
        self.assertEqual(len(reservas), 1)

    def test_criar_reserva_campos_corretos(self):
        uid = self._criar_usuario()
        eid = self._criar_espaco()
        database.reservar_espaco(uid, eid, "2025-08-15", "14:00", 100.0)
        r = database.buscar_reservas_usuario(uid)[0]
        # (id_reserva, nome_espaco, data, horario, valor)
        self.assertEqual(r[2], "2025-08-15")
        self.assertEqual(r[3], "14:00")
        self.assertAlmostEqual(r[4], 100.0)

    def test_criar_multiplas_reservas_para_mesmo_usuario(self):
        uid = self._criar_usuario()
        eid = self._criar_espaco()
        database.reservar_espaco(uid, eid, "2025-08-10", "08:00", 50.0)
        database.reservar_espaco(uid, eid, "2025-08-11", "10:00", 50.0)
        self.assertEqual(len(database.buscar_reservas_usuario(uid)), 2)

    # ─────────────────────────────────────────────────────────────────────────
    # ✅ 4. TESTE DE VERIFICAÇÃO DE HORÁRIO
    # ─────────────────────────────────────────────────────────────────────────
    def test_horario_disponivel_sem_reservas(self):
        eid = self._criar_espaco()
        self.assertTrue(database.horario_disponivel(eid, "2025-09-01", "10:00"))

    def test_horario_indisponivel_apos_reserva(self):
        uid = self._criar_usuario()
        eid = self._criar_espaco()
        database.reservar_espaco(uid, eid, "2025-09-01", "10:00", 50.0)
        self.assertFalse(database.horario_disponivel(eid, "2025-09-01", "10:00"))

    def test_horario_disponivel_mesmo_horario_dia_diferente(self):
        uid = self._criar_usuario()
        eid = self._criar_espaco()
        database.reservar_espaco(uid, eid, "2025-09-01", "10:00", 50.0)
        self.assertTrue(database.horario_disponivel(eid, "2025-09-02", "10:00"))

    def test_horario_disponivel_espaco_diferente(self):
        uid = self._criar_usuario()
        eid1 = self._criar_espaco()
        database.inserir_espaco("Quadra B", "basquete", "Rua Y", 60.0, "sim")
        conn = sqlite3.connect(self._db_path)
        eid2 = conn.execute(
            "SELECT id FROM espacos ORDER BY id DESC LIMIT 1"
        ).fetchone()[0]
        conn.close()
        database.reservar_espaco(uid, eid1, "2025-09-01", "10:00", 50.0)
        self.assertTrue(database.horario_disponivel(eid2, "2025-09-01", "10:00"))

    # ─────────────────────────────────────────────────────────────────────────
    # ✅ 5. TESTE DE CANCELAMENTO DE RESERVA
    # ─────────────────────────────────────────────────────────────────────────
    def test_cancelar_reserva_remove_registro(self):
        uid = self._criar_usuario()
        eid = self._criar_espaco()
        database.reservar_espaco(uid, eid, "2025-10-01", "08:00", 50.0)
        conn = sqlite3.connect(self._db_path)
        rid = conn.execute("SELECT id FROM reservas LIMIT 1").fetchone()[0]
        conn.close()
        database.cancelar_reserva(rid)
        self.assertIsNone(database.buscar_reserva(rid))

    def test_cancelar_reserva_libera_horario(self):
        uid = self._criar_usuario()
        eid = self._criar_espaco()
        database.reservar_espaco(uid, eid, "2025-10-01", "09:00", 50.0)
        conn = sqlite3.connect(self._db_path)
        rid = conn.execute("SELECT id FROM reservas LIMIT 1").fetchone()[0]
        conn.close()
        database.cancelar_reserva(rid)
        self.assertTrue(database.horario_disponivel(eid, "2025-10-01", "09:00"))

    def test_cancelar_reserva_nao_afeta_outras(self):
        uid = self._criar_usuario()
        eid = self._criar_espaco()
        database.reservar_espaco(uid, eid, "2025-10-01", "08:00", 50.0)
        database.reservar_espaco(uid, eid, "2025-10-02", "08:00", 50.0)
        conn = sqlite3.connect(self._db_path)
        ids = [r[0] for r in conn.execute(
            "SELECT id FROM reservas ORDER BY id"
        ).fetchall()]
        conn.close()
        database.cancelar_reserva(ids[0])
        self.assertEqual(len(database.buscar_reservas_usuario(uid)), 1)

    def test_cancelar_reserva_inexistente_nao_gera_excecao(self):
        try:
            database.cancelar_reserva(9999)
        except Exception as e:
            self.fail(f"cancelar_reserva lançou exceção inesperada: {e}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
