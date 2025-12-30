# Persistência SQLite, CRUD, empréstimos, multas

import sqlite3
from datetime import date
import csv
import logging
from typing import List, Tuple, Optional
from auth_utils import hash_password, verify_password

DB = 'biblioteca.db'
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('storage')

def get_conn():
    return sqlite3.connect(DB, detect_types=sqlite3.PARSE_DECLTYPES|sqlite3.PARSE_COLNAMES)

def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.execute('PRAGMA foreign_keys = ON;')
    c.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            tipo TEXT NOT NULL CHECK(tipo IN ('Aluno','Professor','Visitante')),
            papel TEXT NOT NULL CHECK(papel IN ('Admin','Bibliotecario','Usuario')) DEFAULT 'Usuario',
            password_hash TEXT
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS livros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            autor TEXT,
            ano INTEGER,
            disponivel INTEGER NOT NULL DEFAULT 1
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS emprestimos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER NOT NULL,
            livro_id INTEGER NOT NULL,
            data_emprestimo TEXT NOT NULL,
            data_devolucao_prevista TEXT NOT NULL,
            data_devolucao_real TEXT,
            FOREIGN KEY(usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
            FOREIGN KEY(livro_id) REFERENCES livros(id) ON DELETE CASCADE
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS multas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER NOT NULL,
            emprestimo_id INTEGER,
            valor REAL NOT NULL,
            data_geracao TEXT NOT NULL,
            paga INTEGER NOT NULL DEFAULT 0,
            data_pagamento TEXT,
            FOREIGN KEY(usuario_id) REFERENCES usuarios(id),
            FOREIGN KEY(emprestimo_id) REFERENCES emprestimos(id)
        )
    ''')
    conn.commit()
    conn.close()
    logger.info("Banco inicializado com autenticação e multas")

# ---------- Autenticação e criação de usuário com senha ----------
def criar_usuario_com_senha(nome: str, tipo: str, papel: str = 'Usuario', password: Optional[str] = None) -> int:
    if tipo not in ('Aluno','Professor','Visitante'):
        raise ValueError("Tipo inválido")
    if papel not in ('Admin','Bibliotecario','Usuario'):
        raise ValueError("Papel inválido")
    pw_hash = hash_password(password) if password else None
    conn = get_conn()
    c = conn.cursor()
    c.execute('INSERT INTO usuarios (nome, tipo, papel, password_hash) VALUES (?, ?, ?, ?)', (nome.strip(), tipo, papel, pw_hash))
    conn.commit()
    uid = c.lastrowid
    conn.close()
    logger.info("Usuário criado id=%s nome=%s tipo=%s papel=%s", uid, nome, tipo, papel)
    return uid

def autenticar_usuario(nome: str, password: str) -> Optional[dict]:
    conn = get_conn()
    c = conn.cursor()
    c.execute('SELECT id, nome, tipo, papel, password_hash FROM usuarios WHERE nome=?', (nome.strip(),))
    row = c.fetchone()
    conn.close()
    if not row:
        return None
    id_, nome_db, tipo, papel, pw_hash = row
    if pw_hash and verify_password(password, pw_hash):
        return {"id": id_, "nome": nome_db, "tipo": tipo, "papel": papel}
    return None

# ---------- Usuários CRUD ----------
def listar_usuarios() -> List[Tuple[int,str,str]]:
    conn = get_conn()
    c = conn.cursor()
    c.execute('SELECT id, nome, tipo FROM usuarios ORDER BY nome')
    rows = c.fetchall()
    conn.close()
    return rows

def buscar_usuario(id_: int) -> Optional[Tuple[int,str,str]]:
    conn = get_conn()
    c = conn.cursor()
    c.execute('SELECT id, nome, tipo FROM usuarios WHERE id=?', (id_,))
    row = c.fetchone()
    conn.close()
    return row

def atualizar_usuario(id_: int, nome: str, tipo: str):
    if tipo not in ('Aluno','Professor','Visitante'):
        raise ValueError("Tipo inválido")
    conn = get_conn()
    c = conn.cursor()
    c.execute('UPDATE usuarios SET nome=?, tipo=? WHERE id=?', (nome.strip(), tipo, id_))
    if c.rowcount == 0:
        conn.close()
        raise KeyError("Usuário não encontrado")
    conn.commit()
    conn.close()
    logger.info("Usuário atualizado id=%s", id_)

def remover_usuario(id_: int):
    conn = get_conn()
    c = conn.cursor()
    c.execute('DELETE FROM usuarios WHERE id=?', (id_,))
    if c.rowcount == 0:
        conn.close()
        raise KeyError("Usuário não encontrado")
    conn.commit()
    conn.close()
    logger.info("Usuário removido id=%s", id_)

# ---------- Livros CRUD ----------
def criar_livro(titulo: str, autor: str = '', ano: Optional[int] = None) -> int:
    conn = get_conn()
    c = conn.cursor()
    c.execute('INSERT INTO livros (titulo, autor, ano, disponivel) VALUES (?, ?, ?, 1)', (titulo.strip(), autor.strip(), ano))
    conn.commit()
    lid = c.lastrowid
    conn.close()
    logger.info("Livro criado id=%s titulo=%s", lid, titulo)
    return lid

def listar_livros(disponivel_only: bool = False) -> List[Tuple]:
    conn = get_conn()
    c = conn.cursor()
    if disponivel_only:
        c.execute('SELECT id, titulo, autor, ano, disponivel FROM livros WHERE disponivel=1 ORDER BY titulo')
    else:
        c.execute('SELECT id, titulo, autor, ano, disponivel FROM livros ORDER BY titulo')
    rows = c.fetchall()
    conn.close()
    return rows

def buscar_livro(id_: int) -> Optional[Tuple]:
    conn = get_conn()
    c = conn.cursor()
    c.execute('SELECT id, titulo, autor, ano, disponivel FROM livros WHERE id=?', (id_,))
    row = c.fetchone()
    conn.close()
    return row

def atualizar_livro(id_: int, titulo: str, autor: str, ano: Optional[int], disponivel: bool):
    conn = get_conn()
    c = conn.cursor()
    c.execute('UPDATE livros SET titulo=?, autor=?, ano=?, disponivel=? WHERE id=?', (titulo.strip(), autor.strip(), ano, int(disponivel), id_))
    if c.rowcount == 0:
        conn.close()
        raise KeyError("Livro não encontrado")
    conn.commit()
    conn.close()
    logger.info("Livro atualizado id=%s", id_)

def remover_livro(id_: int):
    conn = get_conn()
    c = conn.cursor()
    c.execute('DELETE FROM livros WHERE id=?', (id_,))
    if c.rowcount == 0:
        conn.close()
        raise KeyError("Livro não encontrado")
    conn.commit()
    conn.close()
    logger.info("Livro removido id=%s", id_)

# ---------- Empréstimos ----------
def contar_emprestimos_ativos_usuario(usuario_id: int) -> int:
    conn = get_conn()
    c = conn.cursor()
    c.execute('SELECT COUNT(*) FROM emprestimos WHERE usuario_id=? AND data_devolucao_real IS NULL', (usuario_id,))
    (count,) = c.fetchone()
    conn.close()
    return count

def criar_emprestimo(usuario_id: int, livro_id: int, data_emprestimo: date, data_devolucao_prevista: date) -> int:
    conn = get_conn()
    c = conn.cursor()
    try:
        c.execute('BEGIN')
        c.execute('SELECT disponivel FROM livros WHERE id=?', (livro_id,))
        row = c.fetchone()
        if not row:
            raise KeyError("Livro não encontrado")
        if row[0] == 0:
            raise ValueError("Livro não disponível")
        c.execute('INSERT INTO emprestimos (usuario_id, livro_id, data_emprestimo, data_devolucao_prevista) VALUES (?, ?, ?, ?)',
                  (usuario_id, livro_id, data_emprestimo.isoformat(), data_devolucao_prevista.isoformat()))
        c.execute('UPDATE livros SET disponivel=0 WHERE id=?', (livro_id,))
        conn.commit()
        eid = c.lastrowid
        logger.info("Empréstimo criado id=%s usuario=%s livro=%s", eid, usuario_id, livro_id)
        return eid
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def listar_emprestimos(ativos_only: bool = False) -> List[Tuple]:
    conn = get_conn()
    c = conn.cursor()
    if ativos_only:
        c.execute('SELECT id, usuario_id, livro_id, data_emprestimo, data_devolucao_prevista, data_devolucao_real FROM emprestimos WHERE data_devolucao_real IS NULL ORDER BY data_emprestimo DESC')
    else:
        c.execute('SELECT id, usuario_id, livro_id, data_emprestimo, data_devolucao_prevista, data_devolucao_real FROM emprestimos ORDER BY data_emprestimo DESC')
    rows = c.fetchall()
    conn.close()
    result = []
    for r in rows:
        id_, uid, lid, de, dp, dr = r
        de = date.fromisoformat(de)
        dp = date.fromisoformat(dp)
        dr = date.fromisoformat(dr) if dr else None
        result.append((id_, uid, lid, de, dp, dr))
    return result

def emprestimos_por_tipo_usuario() -> List[Tuple]:
    conn = get_conn()
    c = conn.cursor()
    c.execute('''
        SELECT u.tipo, e.id, u.id, u.nome, l.titulo, e.data_emprestimo, e.data_devolucao_prevista, e.data_devolucao_real
        FROM emprestimos e
        JOIN usuarios u ON e.usuario_id = u.id
        JOIN livros l ON e.livro_id = l.id
        ORDER BY u.tipo, e.data_emprestimo DESC
    ''')
    rows = c.fetchall()
    conn.close()
    return rows

def emprestimos_atrasados() -> List[Tuple]:
    hoje = date.today().isoformat()
    conn = get_conn()
    c = conn.cursor()
    c.execute('''
        SELECT e.id, u.nome, u.tipo, l.titulo, e.data_emprestimo, e.data_devolucao_prevista
        FROM emprestimos e
        JOIN usuarios u ON e.usuario_id = u.id
        JOIN livros l ON e.livro_id = l.id
        WHERE e.data_devolucao_real IS NULL AND date(e.data_devolucao_prevista) < date(?)
        ORDER BY e.data_devolucao_prevista ASC
    ''', (hoje,))
    rows = c.fetchall()
    conn.close()
    return rows

# ---------- Multas ----------
VALOR_MULTA_POR_DIA = 0.5

def calcular_multa_e_registrar(emprestimo_id: int, data_devolucao_real: date) -> Tuple[float,int]:
    conn = get_conn()
    c = conn.cursor()
    c.execute('SELECT usuario_id, data_devolucao_prevista FROM emprestimos WHERE id=?', (emprestimo_id,))
    row = c.fetchone()
    if not row:
        conn.close()
        raise KeyError("Empréstimo não encontrado")
    usuario_id, dp = row
    dp_date = date.fromisoformat(dp)
    dias_atraso = (data_devolucao_real - dp_date).days
    multa = 0.0
    if dias_atraso > 0:
        multa = dias_atraso * VALOR_MULTA_POR_DIA
        c.execute('INSERT INTO multas (usuario_id, emprestimo_id, valor, data_geracao, paga) VALUES (?, ?, ?, ?, 0)',
                  (usuario_id, emprestimo_id, multa, date.today().isoformat()))
    c.execute('UPDATE emprestimos SET data_devolucao_real=? WHERE id=?', (data_devolucao_real.isoformat(), emprestimo_id))
    c.execute('SELECT livro_id FROM emprestimos WHERE id=?', (emprestimo_id,))
    livro_id = c.fetchone()[0]
    c.execute('UPDATE livros SET disponivel=1 WHERE id=?', (livro_id,))
    conn.commit()
    conn.close()
    logger.info("Empréstimo %s devolvido; multa gerada: %s", emprestimo_id, multa)
    return multa, max(dias_atraso, 0)

def saldo_multas_pendentes(usuario_id: int) -> float:
    conn = get_conn()
    c = conn.cursor()
    c.execute('SELECT SUM(valor) FROM multas WHERE usuario_id=? AND paga=0', (usuario_id,))
    row = c.fetchone()
    conn.close()
    return float(row[0]) if row and row[0] else 0.0

def listar_multas_pendentes() -> List[Tuple]:
    conn = get_conn()
    c = conn.cursor()
    c.execute('''
        SELECT m.id, m.usuario_id, u.nome, m.emprestimo_id, m.valor, m.data_geracao
        FROM multas m
        JOIN usuarios u ON m.usuario_id = u.id
        WHERE m.paga=0
        ORDER BY m.data_geracao ASC
    ''')
    rows = c.fetchall()
    conn.close()
    return rows

def pagar_multa(multa_id: int):
    conn = get_conn()
    c = conn.cursor()
    c.execute('UPDATE multas SET paga=1, data_pagamento=? WHERE id=?', (date.today().isoformat(), multa_id))
    if c.rowcount == 0:
        conn.close()
        raise KeyError("Multa não encontrada")
    conn.commit()
    conn.close()
    logger.info("Multa %s marcada como paga", multa_id)

# ---------- Exportação ----------
def exportar_emprestimos_csv(path: str):
    rows = listar_emprestimos()
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['id','usuario_id','livro_id','data_emprestimo','data_devolucao_prevista','data_devolucao_real'])
        for r in rows:
            id_, uid, lid, de, dp, dr = r
            writer.writerow([id_, uid, lid, de.isoformat(), dp.isoformat(), dr.isoformat() if dr else ''])
    logger.info("Relatório exportado para %s", path)
