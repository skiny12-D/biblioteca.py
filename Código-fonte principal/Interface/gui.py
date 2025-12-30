#Interface Tkinter (login, abas, relatórios)

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from datetime import date, timedelta
import storage
from models import Aluno, Professor, Visitante

class LoginWindow(tk.Toplevel):
    def __init__(self, master, on_success):
        super().__init__(master)
        self.on_success = on_success
        self.title('Login')
        self.geometry('320x160')
        self.resizable(False, False)
        ttk.Label(self, text='Nome:').pack(pady=(10,0))
        self.entry_nome = ttk.Entry(self); self.entry_nome.pack(fill='x', padx=20)
        ttk.Label(self, text='Senha:').pack(pady=(8,0))
        self.entry_senha = ttk.Entry(self, show='*'); self.entry_senha.pack(fill='x', padx=20)
        ttk.Button(self, text='Entrar', command=self.try_login).pack(pady=12)
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def try_login(self):
        nome = self.entry_nome.get().strip()
        senha = self.entry_senha.get()
        user = storage.autenticar_usuario(nome, senha)
        if user:
            self.on_success(user)
            self.destroy()
        else:
            messagebox.showerror('Erro', 'Credenciais inválidas')

    def on_close(self):
        if messagebox.askokcancel('Sair', 'Fechar a aplicação?'):
            self.master.destroy()

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.current_user = None
        self.withdraw()
        self.login = LoginWindow(self, self.on_login_success)

    def on_login_success(self, user):
        self.current_user = user
        self.deiconify()
        self.title(f"Sistema de Biblioteca - {user['nome']} ({user['papel']})")
        self.geometry('1000x640')
        self.create_widgets()
        self.apply_permissions()

    def create_widgets(self):
        tabControl = ttk.Notebook(self)
        self.tab_usuarios = ttk.Frame(tabControl)
        self.tab_livros = ttk.Frame(tabControl)
        self.tab_emprestimos = ttk.Frame(tabControl)
        self.tab_relatorios = ttk.Frame(tabControl)
        tabControl.add(self.tab_usuarios, text='Usuários')
        tabControl.add(self.tab_livros, text='Livros')
        tabControl.add(self.tab_emprestimos, text='Empréstimos')
        tabControl.add(self.tab_relatorios, text='Relatórios')
        tabControl.pack(expand=1, fill="both")
        self.build_usuarios_tab()
        self.build_livros_tab()
        self.build_emprestimos_tab()
        self.build_relatorios_tab()

    # Usuários
    def build_usuarios_tab(self):
        frame = self.tab_usuarios
        top = ttk.Frame(frame); top.pack(fill='x', padx=6, pady=6)
        ttk.Label(top, text='Buscar:').pack(side='left')
        self.entry_busca_usuario = ttk.Entry(top); self.entry_busca_usuario.pack(side='left', padx=6)
        ttk.Button(top, text='Buscar', command=self.buscar_usuarios).pack(side='left')
        ttk.Button(top, text='Novo', command=self.novo_usuario).pack(side='right')
        ttk.Button(top, text='Atualizar', command=self.atualizar_usuarios).pack(side='right')
        cols = ('id','nome','tipo')
        self.tree_usuarios = ttk.Treeview(frame, columns=cols, show='headings', height=12)
        for c in cols:
            self.tree_usuarios.heading(c, text=c.capitalize())
            self.tree_usuarios.column(c, width=220 if c=='nome' else 80)
        self.tree_usuarios.pack(fill='both', expand=True, padx=6, pady=6)
        btn_frame = ttk.Frame(frame); btn_frame.pack(fill='x', padx=6, pady=6)
        self.btn_editar_usuario = ttk.Button(btn_frame, text='Editar', command=self.editar_usuario); self.btn_editar_usuario.pack(side='left')
        self.btn_remover_usuario = ttk.Button(btn_frame, text='Remover', command=self.remover_usuario); self.btn_remover_usuario.pack(side='left')
        self.atualizar_usuarios()

    def atualizar_usuarios(self):
        for i in self.tree_usuarios.get_children(): self.tree_usuarios.delete(i)
        for u in storage.listar_usuarios(): self.tree_usuarios.insert('', 'end', values=u)

    def buscar_usuarios(self):
        termo = self.entry_busca_usuario.get().strip().lower()
        for i in self.tree_usuarios.get_children(): self.tree_usuarios.delete(i)
        for u in storage.listar_usuarios():
            if termo in u[1].lower(): self.tree_usuarios.insert('', 'end', values=u)

    def novo_usuario(self):
        nome = simpledialog.askstring('Nome', 'Nome do usuário:')
        if not nome: return
        tipo = simpledialog.askstring('Tipo', 'Tipo (Aluno/Professor/Visitante):', initialvalue='Aluno')
        if tipo not in ('Aluno','Professor','Visitante'):
            messagebox.showerror('Erro', 'Tipo inválido'); return
        papel = simpledialog.askstring('Papel', 'Papel (Admin/Bibliotecario/Usuario):', initialvalue='Usuario')
        if papel not in ('Admin','Bibliotecario','Usuario'):
            messagebox.showerror('Erro', 'Papel inválido'); return
        senha = simpledialog.askstring('Senha', 'Senha (mínimo 4 caracteres):', show='*')
        if not senha or len(senha) < 4:
            messagebox.showerror('Erro', 'Senha inválida'); return
        try:
            storage.criar_usuario_com_senha(nome, tipo, papel, senha)
            self.atualizar_usuarios()
        except Exception as e:
            messagebox.showerror('Erro', str(e))

    def editar_usuario(self):
        sel = self.tree_usuarios.selection()
        if not sel: messagebox.showinfo('Info', 'Selecione um usuário'); return
        item = self.tree_usuarios.item(sel[0])['values']
        uid, nome, tipo = item
        novo_nome = simpledialog.askstring('Nome', 'Nome:', initialvalue=nome)
        novo_tipo = simpledialog.askstring('Tipo', 'Tipo (Aluno/Professor/Visitante):', initialvalue=tipo)
        if novo_tipo not in ('Aluno','Professor','Visitante'):
            messagebox.showerror('Erro', 'Tipo inválido'); return
        try:
            storage.atualizar_usuario(uid, novo_nome, novo_tipo)
            self.atualizar_usuarios()
        except Exception as e:
            messagebox.showerror('Erro', str(e))

    def remover_usuario(self):
        if self.current_user['papel'] != 'Admin':
            messagebox.showerror('Erro', 'Apenas Admin pode remover usuários'); return
        sel = self.tree_usuarios.selection()
        if not sel: messagebox.showinfo('Info', 'Selecione um usuário'); return
        uid = self.tree_usuarios.item(sel[0])['values'][0]
        if messagebox.askyesno('Confirmar', 'Remover usuário?'):
            try:
                storage.remover_usuario(uid)
                self.atualizar_usuarios()
            except Exception as e:
                messagebox.showerror('Erro', str(e))

    # Livros
    def build_livros_tab(self):
        frame = self.tab_livros
        top = ttk.Frame(frame); top.pack(fill='x', padx=6, pady=6)
        ttk.Button(top, text='Novo', command=self.novo_livro).pack(side='right')
        ttk.Button(top, text='Atualizar', command=self.atualizar_livros).pack(side='right')
        ttk.Button(top, text='Disponíveis', command=lambda: self.atualizar_livros(disponivel_only=True)).pack(side='right')
        cols = ('id','titulo','autor','ano','disponivel','categoria')
        self.tree_livros = ttk.Treeview(frame, columns=cols, show='headings', height=12)
        for c in cols:
            self.tree_livros.heading(c, text=c.capitalize())
            self.tree_livros.column(c, width=220 if c=='titulo' else 90)
        self.tree_livros.pack(fill='both', expand=True, padx=6, pady=6)
        btn_frame = ttk.Frame(frame); btn_frame.pack(fill='x', padx=6, pady=6)
        self.btn_editar_livro = ttk.Button(btn_frame, text='Editar', command=self.editar_livro); self.btn_editar_livro.pack(side='left')
        self.btn_remover_livro = ttk.Button(btn_frame, text='Remover', command=self.remover_livro); self.btn_remover_livro.pack(side='left')
        self.atualizar_livros()

    def atualizar_livros(self, disponivel_only: bool = False):
        for i in self.tree_livros.get_children(): self.tree_livros.delete(i)
        for l in storage.listar_livros(disponivel_only=disponivel_only): self.tree_livros.insert('', 'end', values=l)

    def novo_livro(self):
        titulo = simpledialog.askstring('Título', 'Título:')
        if not titulo: return
        autor = simpledialog.askstring('Autor', 'Autor:')
        ano = simpledialog.askinteger('Ano', 'Ano:')
        categoria = simpledialog.askstring('Categoria', 'Categoria:', initialvalue='Geral')
        try:
            storage.criar_livro(titulo, autor or '', ano or None, categoria or 'Geral')
            self.atualizar_livros()
        except Exception as e:
            messagebox.showerror('Erro', str(e))

    def editar_livro(self):
        sel = self.tree_livros.selection()
        if not sel: messagebox.showinfo('Info', 'Selecione um livro'); return
        item = self.tree_livros.item(sel[0])['values']
        lid, titulo, autor, ano, disponivel, categoria = item
        novo_titulo = simpledialog.askstring('Título', 'Título:', initialvalue=titulo)
        novo_autor = simpledialog.askstring('Autor', 'Autor:', initialvalue=autor)
        novo_ano = simpledialog.askinteger('Ano', 'Ano:', initialvalue=ano)
        nova_categoria = simpledialog.askstring('Categoria', 'Categoria:', initialvalue=categoria)
        try:
            storage.atualizar_livro(lid, novo_titulo, novo_autor, novo_ano, disponivel, nova_categoria)
            self.atualizar_livros()
        except Exception as e:
            messagebox.showerror('Erro', str(e))

    def remover_livro(self):
        sel = self.tree_livros.selection()
        if not sel: messagebox.showinfo('Info', 'Selecione um livro'); return
        lid = self.tree_livros.item(sel[0])['values'][0]
        if messagebox.askyesno('Confirmar', 'Remover livro?'):
            try:
                storage.remover_livro(lid)
                self.atualizar_livros()
            except Exception as e:
                messagebox.showerror('Erro', str(e))

    # Empréstimos
    def build_emprestimos_tab(self):
        frame = self.tab_emprestimos
        top = ttk.Frame(frame); top.pack(fill='x', padx=6, pady=6)
        self.btn_novo_emprestimo = ttk.Button(top, text='Novo Empréstimo', command=self.novo_emprestimo); self.btn_novo_emprestimo.pack(side='left')
        ttk.Button(top, text='Devolver', command=self.devolver_emprestimo).pack(side='left')
        ttk.Button(top, text='Atualizar', command=self.atualizar_emprestimos).pack(side='left')
        ttk.Button(top, text='Exportar CSV', command=self.exportar_csv).pack(side='right')
        cols = ('id','usuario_id','livro_id','data_emprestimo','data_prevista','data_real')
        self.tree_emp = ttk.Treeview(frame, columns=cols, show='headings', height=14)
        for c in cols:
            self.tree_emp.heading(c, text=c.capitalize())
            self.tree_emp.column(c, width=140)
        self.tree_emp.pack(fill='both', expand=True, padx=6, pady=6)
        self.atualizar_emprestimos()

    def atualizar_emprestimos(self):
        for i in self.tree_emp.get_children(): self.tree_emp.delete(i)
        rows = storage.listar_emprestimos()
        for r in rows:
            id_, uid, lid, de, dp, dr = r
            self.tree_emp.insert('', 'end', values=(id_, uid, lid, de.isoformat(), dp.isoformat(), dr.isoformat() if dr else ''))

    def novo_emprestimo(self):
        if self.current_user['papel'] not in ('Admin','Bibliotecario'):
            messagebox.showerror('Erro', 'Sem permissão para criar empréstimos'); return
        uid = simpledialog.askinteger('Usuário', 'ID do usuário:')
        lid = simpledialog.askinteger('Livro', 'ID do livro:')
        if not uid or not lid: return
        urow = storage.buscar_usuario(uid)
        if not urow: messagebox.showerror('Erro', 'Usuário não encontrado'); return
        tipo = urow[2]
        usuario = Aluno(uid, urow[1]) if tipo=='Aluno' else Professor(uid, urow[1]) if tipo=='Professor' else Visitante(uid, urow[1])
        ativos = storage.contar_emprestimos_ativos_usuario(uid)
        if ativos >= usuario.limite_emprestimos():
            messagebox.showerror('Erro', f'Limite atingido ({usuario.limite_emprestimos()})'); return
        prazo = usuario.prazo_emprestimo()
        hoje = date.today()
        prevista = hoje + timedelta(days=prazo)
        try:
            storage.criar_emprestimo(uid, lid, hoje, prevista)
            messagebox.showinfo('Sucesso', f'Empréstimo criado. Devolução prevista: {prevista.isoformat()}')
            self.atualizar_emprestimos(); self.atualizar_livros()
        except Exception as e:
            messagebox.showerror('Erro', str(e))

    def devolver_emprestimo(self):
        sel = self.tree_emp.selection()
        if not sel: messagebox.showinfo('Info', 'Selecione um empréstimo'); return
        eid = self.tree_emp.item(sel[0])['values'][0]
        hoje = date.today()
        try:
            multa, dias = storage.calcular_multa_e_registrar(eid, hoje)
            if multa > 0:
                messagebox.showinfo('Multa', f'Empréstimo devolvido com {dias} dias de atraso. Multa: {multa:.2f}')
            else:
                messagebox.showinfo('Sucesso', 'Livro devolvido sem multa')
            self.atualizar_emprestimos(); self.atualizar_livros()
        except Exception as e:
            messagebox.showerror('Erro', str(e))

    def exportar_csv(self):
        path = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV files','*.csv')])
        if not path: return
        try:
            storage.exportar_emprestimos_csv(path)
            messagebox.showinfo('Sucesso', f'Exportado para {path}')
        except Exception as e:
            messagebox.showerror('Erro', str(e))

    # Relatórios
    def build_relatorios_tab(self):
        frame = self.tab_relatorios
        btn_frame = ttk.Frame(frame); btn_frame.pack(fill='x', padx=6, pady=6)
        ttk.Button(btn_frame, text='Empréstimos por Tipo', command=self.relatorio_por_tipo).pack(side='left')
        ttk.Button(btn_frame, text='Atrasados', command=self.relatorio_atrasados).pack(side='left')
        ttk.Button(btn_frame, text='Multas Pendentes', command=self.relatorio_multas).pack(side='left')
        self.txt_rel = tk.Text(frame); self.txt_rel.pack(fill='both', expand=True, padx=6, pady=6)

    def relatorio_por_tipo(self):
        rows = storage.emprestimos_por_tipo_usuario()
        self.txt_rel.delete('1.0', tk.END)
        current = None
        for r in rows:
            tipo, eid, uid, nome, titulo, de, dp, dr = r
            if tipo != current:
                self.txt_rel.insert(tk.END, f'\n=== {tipo} ===\n'); current = tipo
            self.txt_rel.insert(tk.END, f'ID {eid} | {nome}({uid}) | {titulo} | Emp: {de} | Prev: {dp} | Dev: {dr}\n')

    def relatorio_atrasados(self):
        rows = storage.emprestimos_atrasados()
        self.txt_rel.delete('1.0', tk.END)
        if not rows: self.txt_rel.insert(tk.END, 'Nenhum empréstimo atrasado.\n'); return
        for r in rows:
            eid, nome, tipo, titulo, de, dp = r
            self.txt_rel.insert(tk.END, f'ID {eid} | {nome} ({tipo}) | {titulo} | Emp: {de} | Prev: {dp}\n')

    def relatorio_multas(self):
        rows = storage.listar_multas_pendentes()
        self.txt_rel.delete('1.0', tk.END)
        if not rows: self.txt_rel.insert(tk.END, 'Nenhuma multa pendente.\n'); return
        for r in rows:
            mid, uid, nome, eid, valor, data = r
            self.txt_rel.insert(tk.END, f'ID Multa: {mid} | Usuário: {nome}({uid}) | Empr: {eid} | Valor: {valor:.2f} | Gerada: {data}\n')

    # Permissões
    def apply_permissions(self):
        papel = self.current_user.get('papel')
        if papel != 'Admin':
            try: self.btn_remover_usuario.config(state='disabled')
            except Exception: pass
        if papel not in ('Admin','Bibliotecario'):
            try: self.btn_novo_emprestimo.config(state='disabled')
            except Exception: pass

if __name__ == '__main__':
    storage.init_db()
    app = App()
    app.mainloop()