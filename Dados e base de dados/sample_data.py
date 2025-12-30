# sample_data.py
import storage
from datetime import date, timedelta

def popular_exemplo():
    if storage.listar_usuarios():
        return
    storage.criar_usuario_com_senha('admin', 'Professor', 'Admin', password='admin123')
    storage.criar_usuario_com_senha('bibliotecario', 'Professor', 'Bibliotecario', password='biblio123')
    u1 = storage.criar_usuario_com_senha('Ana Silva', 'Aluno', 'Usuario', password='ana123')
    u2 = storage.criar_usuario_com_senha('Dr. João Pereira', 'Professor', 'Usuario', password='joao123')
    l1 = storage.criar_livro('Introdução à Programação', 'M. L. Author', 2018)
    l2 = storage.criar_livro('Estruturas de Dados', 'A. B. Coder', 2020)
    l3 = storage.criar_livro('Redes de Computadores', 'Net Master', 2015)
    hoje = date.today()
    storage.criar_emprestimo(u1, l1, hoje - timedelta(days=2), hoje + timedelta(days=5))
    storage.criar_emprestimo(u2, l2, hoje - timedelta(days=20), hoje - timedelta(days=5))
