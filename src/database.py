# --- ARQUIVO: database.py ---
import sqlite3
import datetime

class Database:
    def __init__(self):
        self.conn = sqlite3.connect("gymtracker.db", check_same_thread=False)
        self.criar_tabelas()

    def criar_tabelas(self):
        c = self.conn.cursor()
        
        # Tabelas de Template e Exercícios (Mantidas)
        c.execute("""
            CREATE TABLE IF NOT EXISTS templates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS exercicios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                imagem TEXT,
                template_id INTEGER,
                FOREIGN KEY(template_id) REFERENCES templates(id) ON DELETE CASCADE
            )
        """)
        
        # Histórico de Cargas (Mantido)
        c.execute("""
            CREATE TABLE IF NOT EXISTS historico (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                exercicio_nome TEXT,
                peso REAL,
                reps INTEGER,
                data_hora TEXT
            )
        """)

        # --- NOVA TABELA: CHECKINS (Calendário) ---
        # Guarda: "2023-10-25" e "Treino A"
        c.execute("""
            CREATE TABLE IF NOT EXISTS checkins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data TEXT NOT NULL, 
                template_nome TEXT
            )
        """)
        
        self.conn.commit()

    # --- MÉTODOS DE CHECK-IN (NOVO) ---
    def fazer_checkin(self, nome_treino):
        """Marca o dia de HOJE como treinado"""
        hoje = datetime.date.today().strftime("%Y-%m-%d")
        c = self.conn.cursor()
        
        # Verifica se já tem checkin hoje para não duplicar (opcional)
        # Se quiseres permitir 2 treinos no dia, remove este IF
        c.execute("SELECT id FROM checkins WHERE data = ?", (hoje,))
        if c.fetchone():
            return False # Já treinou hoje

        c.execute("INSERT INTO checkins (data, template_nome) VALUES (?, ?)", (hoje, nome_treino))
        self.conn.commit()
        return True

    def ler_checkins_do_mes(self, mes, ano):
        """Retorna todos os dias treinados naquele mês"""
        # Formato da busca: "2023-10-%"
        busca = f"{ano}-{mes:02d}-%" 
        c = self.conn.cursor()
        c.execute("SELECT data, template_nome FROM checkins WHERE data LIKE ?", (busca,))
        return c.fetchall()

    def remover_checkin(self, data):
        c = self.conn.cursor()
        c.execute("DELETE FROM checkins WHERE data = ?", (data,))
        self.conn.commit()

    # --- MÉTODOS DE TEMPLATE ---
    def criar_template(self, nome):
        c = self.conn.cursor()
        c.execute("INSERT INTO templates (nome) VALUES (?)", (nome,))
        self.conn.commit()

    def listar_templates(self):
        c = self.conn.cursor()
        c.execute("SELECT id, nome FROM templates")
        return c.fetchall()

    def deletar_template(self, template_id):
        c = self.conn.cursor()
        c.execute("DELETE FROM templates WHERE id = ?", (template_id,))
        c.execute("DELETE FROM exercicios WHERE template_id = ?", (template_id,))
        self.conn.commit()

    def adicionar_exercicio(self, nome, imagem, template_id):
        c = self.conn.cursor()
        c.execute("INSERT INTO exercicios (nome, imagem, template_id) VALUES (?, ?, ?)", 
                  (nome, imagem, template_id))
        self.conn.commit()

    def ler_exercicios(self, template_id):
        c = self.conn.cursor()
        c.execute("SELECT nome, imagem FROM exercicios WHERE template_id = ?", (template_id,))
        return c.fetchall()

    def deletar_exercicio(self, nome, template_id):
        c = self.conn.cursor()
        c.execute("DELETE FROM exercicios WHERE nome = ? AND template_id = ?", (nome, template_id))
        self.conn.commit()

    def ler_nomes_exercicios(self):
        c = self.conn.cursor()
        c.execute("SELECT DISTINCT nome FROM exercicios UNION SELECT DISTINCT exercicio_nome FROM historico")
        dados = c.fetchall()
        return [item[0] for item in dados]

    # --- HISTÓRICO ---
    def salvar_progresso(self, exercicio, peso, reps):
        data_atual = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        c = self.conn.cursor()
        c.execute("INSERT INTO historico (exercicio_nome, peso, reps, data_hora) VALUES (?, ?, ?, ?)",
                  (exercicio, peso, reps, data_atual))
        self.conn.commit()

    def ler_historico(self):
        c = self.conn.cursor()
        c.execute("SELECT id, exercicio_nome, peso, reps, data_hora FROM historico ORDER BY id DESC")
        return c.fetchall()

    def deletar_item_historico(self, id_item):
        c = self.conn.cursor()
        c.execute("DELETE FROM historico WHERE id = ?", (id_item,))
        self.conn.commit()

    def ler_dados_grafico(self, nome_exercicio):
        c = self.conn.cursor()
        c.execute("""
            SELECT data_hora, peso, reps 
            FROM historico 
            WHERE exercicio_nome = ? 
            ORDER BY data_hora ASC
        """, (nome_exercicio,))
        return c.fetchall()

    def fechar(self):
        self.conn.close()

    # --- NOVO MÉTODO PARA O POP-UP ---
    def ler_historico_por_data(self, data_alvo):
        """
        Busca exercícios feitos numa data específica (formato YYYY-MM-DD).
        Retorna: [(Exercicio, Peso, Reps), ...]
        """
        # O LIKE '2023-10-25%' serve para ignorar a hora (HH:MM) e pegar tudo daquele dia
        busca = f"{data_alvo}%"
        c = self.conn.cursor()
        c.execute("""
            SELECT exercicio_nome, peso, reps 
            FROM historico 
            WHERE data_hora LIKE ?
        """, (busca,))
        return c.fetchall()