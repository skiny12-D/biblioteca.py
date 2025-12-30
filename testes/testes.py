# tests.py
import unittest
import storage
from models import Aluno, Professor, Visitante, Emprestimo
from datetime import date, timedelta
import os

class TestModels(unittest.TestCase):
    def test_usuario_subclasses(self):
        a = Aluno(None, 'X'); p = Professor(None, 'Y'); v = Visitante(None, 'Z')
        self.assertEqual(a.prazo_emprestimo(), 7)
        self.assertEqual(p.prazo_emprestimo(), 15)
        self.assertEqual(v.prazo_emprestimo(), 3)

    def test_emprestimo_atraso(self):
        hoje = date.today()
        e = Emprestimo(None, 1, 1, hoje - timedelta(days=10), hoje - timedelta(days=5))
        self.assertTrue(e.esta_atrasado())

class TestStorage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        storage.DB = 'test_biblioteca.db'
        storage.init_db()

    @classmethod
    def tearDownClass(cls):
        try:
            os.remove('test_biblioteca.db')
        except Exception:
            pass

    def test_criar_usuario_livro_emprestimo(self):
        uid = storage.criar_usuario_com_senha('Teste', 'Aluno', 'Usuario', password='t123')
        lid = storage.criar_livro('Livro Teste', 'Autor', 2021)
        hoje = date.today()
        prevista = hoje + timedelta(days=7)
        eid = storage.criar_emprestimo(uid, lid, hoje, prevista)
        emprestimos = storage.listar_emprestimos(ativos_only=True)
        self.assertTrue(any(e[0]==eid for e in emprestimos))
        multa, dias = storage.calcular_multa_e_registrar(eid, hoje)
        self.assertEqual(multa, 0.0)
        # criar empréstimo atrasado e verificar multa
        lid2 = storage.criar_livro('Livro Teste 2', 'Autor', 2021)
        eid2 = storage.criar_emprestimo(uid, lid2, hoje - timedelta(days=10), hoje - timedelta(days=5))
        multa2, dias2 = storage.calcular_multa_e_registrar(eid2, hoje)
        self.assertEqual(dias2, 5)
        self.assertEqual(multa2, 5 * storage.VALOR_MULTA_POR_DIA)

if __name__ == '__main__':
    unittest.main()
