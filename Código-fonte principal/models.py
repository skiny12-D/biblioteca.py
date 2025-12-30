#  Código-fonte principal

# Classes de domínio (Usuario, Aluno, Professor, Visitante, Livro, Emprestimo)

from datetime import date
from typing import Optional

class UsuarioError(Exception):
    pass

class Usuario:
    def __init__(self, id_: Optional[int], nome: str):
        if not nome or not nome.strip():
            raise UsuarioError("Nome inválido")
        self.id = id_
        self.nome = nome.strip()

    def prazo_emprestimo(self) -> int:
        raise NotImplementedError

    def limite_emprestimos(self) -> int:
        raise NotImplementedError

    def tipo(self) -> str:
        return self.__class__.__name__

    def to_dict(self) -> dict:
        return {"id": self.id, "nome": self.nome, "tipo": self.tipo()}

class Aluno(Usuario):
    def prazo_emprestimo(self) -> int:
        return 7
    def limite_emprestimos(self) -> int:
        return 3

class Professor(Usuario):
    def prazo_emprestimo(self) -> int:
        return 15
    def limite_emprestimos(self) -> int:
        return 5

class Visitante(Usuario):
    def prazo_emprestimo(self) -> int:
        return 3
    def limite_emprestimos(self) -> int:
        return 1

class LivroError(Exception):
    pass

class Livro:
    def __init__(self, id_: Optional[int], titulo: str, autor: str = '', ano: Optional[int] = None, disponivel: bool = True):
        if not titulo or not titulo.strip():
            raise LivroError("Título inválido")
        self.id = id_
        self.titulo = titulo.strip()
        self.autor = (autor or '').strip()
        self.ano = int(ano) if ano else None
        self.disponivel = bool(disponivel)

    def to_dict(self) -> dict:
        return {"id": self.id, "titulo": self.titulo, "autor": self.autor, "ano": self.ano, "disponivel": self.disponivel}

class EmprestimoError(Exception):
    pass

class Emprestimo:
    def __init__(self, id_: Optional[int], usuario_id: int, livro_id: int, data_emprestimo: date,
                 data_devolucao_prevista: date, data_devolucao_real: Optional[date] = None):
        if data_devolucao_prevista < data_emprestimo:
            raise EmprestimoError("Data prevista anterior à data de empréstimo")
        self.id = id_
        self.usuario_id = usuario_id
        self.livro_id = livro_id
        self.data_emprestimo = data_emprestimo
        self.data_devolucao_prevista = data_devolucao_prevista
        self.data_devolucao_real = data_devolucao_real

    def esta_atrasado(self, hoje: Optional[date] = None) -> bool:
        hoje = hoje or date.today()
        if self.data_devolucao_real:
            return self.data_devolucao_real > self.data_devolucao_prevista
        return hoje > self.data_devolucao_prevista

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "usuario_id": self.usuario_id,
            "livro_id": self.livro_id,
            "data_emprestimo": self.data_emprestimo.isoformat(),
            "data_devolucao_prevista": self.data_devolucao_prevista.isoformat(),
            "data_devolucao_real": self.data_devolucao_real.isoformat() if self.data_devolucao_real else None
        }