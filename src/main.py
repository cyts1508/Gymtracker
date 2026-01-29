import flet as ft
from database import Database
from abas.treino import configurar_aba_treino
from abas.historico import configurar_aba_historico
from abas.graficos import configurar_aba_graficos
# --- NOVO IMPORT ---
from abas.agenda import configurar_aba_agenda
from components.celebration import CelebrationManager # <--- Novo Import

def main(page: ft.Page):
    # --- CONFIGURAÇÃO VISUAL (UI/UX) ---
    page.title = "GymTracker Pro"
    page.theme_mode = ft.ThemeMode.DARK # Modo escuro chique
    page.padding = 0 # Remove bordas brancas laterais
    
    # Configuração de Janela (estilo Mobile)
    page.window.width = 390
    page.window.height = 800
    page.window.resizable = False # Impede que estiquem e quebrem o layout
    
    # Paleta de Cores Personalizada
    page.theme = ft.Theme(
        color_scheme_seed=ft.Colors.INDIGO, # Cor principal
        visual_density=ft.VisualDensity.COMFORTABLE,
    )

    db = Database()
    
    # Instancia o gerenciador de celebração (GLOBAL)
    celebration_manager = CelebrationManager(page)

    # --- POP-UP DE REGISTRO (GLOBAL) ---
    txt_peso = ft.TextField(label="Peso (kg)", width=100, text_align="center", keyboard_type=ft.KeyboardType.NUMBER)
    txt_reps = ft.TextField(label="Reps", width=100, text_align="center", keyboard_type=ft.KeyboardType.NUMBER)
    exercicio_atual_label = ft.Text("", weight="bold", size=18)
    
    dlg_treino = ft.AlertDialog(
        title=ft.Text("Registrar Série", text_align="center"),
        content=ft.Column([
            ft.Container(content=exercicio_atual_label, alignment=ft.Alignment.CENTER),
            ft.Row([txt_peso, txt_reps], alignment="center")
        ], height=110, tight=True),
        actions=[], 
        actions_alignment="center",
    )
    page.overlay.append(dlg_treino)

    def fechar_registro(e):
        dlg_treino.open = False
        page.update()

    def salvar_serie(e):
        if txt_peso.value and txt_reps.value:
            db.salvar_progresso(exercicio_atual_label.value, txt_peso.value, txt_reps.value)
            
            # snack = ft.SnackBar(ft.Text("Série Salva!"), bgcolor="green")
            # page.overlay.append(snack)
            # snack.open = True
            
            # --- MOSTRA CELEBRAÇÃO ---
            celebration_manager.mostrar_celebracao()
            
            dlg_treino.open = False
            txt_peso.value = ""
            txt_reps.value = ""
            
            atualizar_historico_func() 
            page.update()

    dlg_treino.actions = [
        ft.TextButton("Cancelar", on_click=fechar_registro),
        ft.Button("Salvar", on_click=salvar_serie, bgcolor="blue", color="white")
    ]

    def abrir_popup_registro(e):
        exercicio_atual_label.value = e.control.data
        dlg_treino.open = True
        page.update()

    # --- CONFIGURAÇÃO DAS ABAS ---
    layout_graficos, atualizar_dropdown_func = configurar_aba_graficos(db)
    
    layout_treino, carregar_treino_func = configurar_aba_treino(
        db, page, abrir_popup_registro, atualizar_dropdown_func
    )
    
    layout_historico, atualizar_historico_func = configurar_aba_historico(db, page)
    
    # --- NOVA ABA AGENDA ---
    layout_agenda, carregar_agenda_func = configurar_aba_agenda(db, page)

    # --- FUNÇÃO DE CONTROLE DE ABAS (FLET 0.80+) ---
    # Lista de funções de atualização para cada aba
    funcoes_atualizacao = [
        carregar_treino_func,
        carregar_agenda_func,
        atualizar_historico_func,
        atualizar_dropdown_func,
    ]

    def mudanca_aba(e):
        index = e.control.selected_index
        # Pega a função correspondente ao índice
        if 0 <= index < len(funcoes_atualizacao):
            funcao = funcoes_atualizacao[index]
            if funcao:
                funcao()
        page.update()

    # --- MONTAGEM DA TELA (NOVA API FLET 0.80+) ---
    tabs = ft.Tabs(
        selected_index=0,
        length=4,
        expand=True,
        on_change=mudanca_aba,
        content=ft.Column(
            expand=True,
            controls=[
                ft.TabBar(
                    adaptive=True,
                    tabs=[
                        ft.Tab(label="Treinar", icon=ft.Icons.FITNESS_CENTER_SHARP, expand=2),
                        ft.Tab(label="Agenda", icon=ft.Icons.CALENDAR_MONTH, expand=1),
                        ft.Tab(label="Histórico", icon=ft.Icons.HISTORY, expand=1),
                        ft.Tab(label="Gráficos", icon=ft.Icons.INSERT_CHART, expand=2),
                    ]
                ),
                ft.TabBarView(
                    expand=True,
                    controls=[
                        layout_treino,
                        layout_agenda,
                        layout_historico,
                        layout_graficos,
                    ],
                ),
            ],
        ),
    )

    page.add(tabs)

    # Inicializa todos os dados
    carregar_treino_func()
    atualizar_historico_func()
    atualizar_dropdown_func()
    carregar_agenda_func() # Inicia a agenda

# No final do arquivo main.py
if __name__ == "__main__":
    # Adicionamos assets_dir="assets" aqui:
    ft.run(main, assets_dir="assets")
