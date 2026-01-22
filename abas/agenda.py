# --- ARQUIVO: abas/agenda.py ---
import flet as ft
import calendar
import datetime

def configurar_aba_agenda(db, page):
    
    # Variáveis de Estado (Mês Atual)
    hoje = datetime.date.today()
    ano_atual = today_year = hoje.year
    mes_atual = today_month = hoje.month

    # Componentes da Interface
    container_calendario = ft.Column()
    lbl_mes_ano = ft.Text(f"{calendar.month_name[mes_atual]} {ano_atual}", size=20, weight="bold", color="white")
    
    # Dropdown para selecionar qual treino foi feito hoje
    dd_treinos = ft.Dropdown(
        label="Qual treino você fez hoje?",
        options=[],
        width=250
    )

    def atualizar_opcoes_treino():
        """Carrega os templates (gavetas) para o dropdown"""
        templates = db.listar_templates() # Retorna [(id, nome), ...]
        dd_treinos.options = [ft.dropdown.Option(t[1]) for t in templates]
        
        # --- CORREÇÃO AQUI ---
        # Só executamos o update se o componente já estiver desenhado na página
        if dd_treinos.page:
            dd_treinos.update()

    def registrar_checkin(e):
        """Salva o check-in no banco"""
        if not dd_treinos.value:
            page.overlay.append(ft.SnackBar(ft.Text("Selecione um treino!"), bgcolor="red", open=True))
            page.update()
            return

        sucesso = db.fazer_checkin(dd_treinos.value)
        
        if sucesso:
            page.overlay.append(ft.SnackBar(ft.Text("Check-in realizado! 💪"), bgcolor="green", open=True))
            renderizar_calendario() # Atualiza as cores
        else:
            page.overlay.append(ft.SnackBar(ft.Text("Você já treinou hoje!"), bgcolor="orange", open=True))
        
        page.update()

    def renderizar_calendario():
        """Desenha a grelha do calendário"""
        container_calendario.controls.clear()
        
        # 1. Cabeçalho dos Dias da Semana
        dias_semana = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
        row_semana = ft.Row(alignment="spaceBetween")
        for d in dias_semana:
            row_semana.controls.append(
                ft.Container(content=ft.Text(d, color="grey", size=12, weight="bold"), width=40, alignment=ft.alignment.center)
            )
        container_calendario.controls.append(row_semana)
        container_calendario.controls.append(ft.Divider(height=10, color="transparent"))

        # 2. Dados do Mês
        cal = calendar.monthcalendar(ano_atual, mes_atual)
        
        # 3. Busca Check-ins deste mês no banco
        dados_checkins = db.ler_checkins_do_mes(mes_atual, ano_atual)
        
        # Transforma em um dicionário: {25: 'Treino A', 26: 'Treino B'}
        dias_treinados = {}
        for item in dados_checkins:
            data_str, nome_treino = item
            dia_int = int(data_str.split("-")[2]) 
            dias_treinados[dia_int] = nome_treino

        # 4. Construção das Linhas (Semanas)
        for semana in cal:
            row = ft.Row(alignment="spaceBetween")
            for dia in semana:
                if dia == 0:
                    # Dia vazio
                    card_dia = ft.Container(width=40, height=40)
                else:
                    treinou = dia in dias_treinados
                    cor_bg = ft.colors.GREEN_700 if treinou else ft.colors.SURFACE_VARIANT
                    texto_dia = str(dia)
                    
                    tooltip_msg = f"Dia {dia}: {dias_treinados[dia]}" if treinou else f"Dia {dia}"

                    conteudo = ft.Column([
                        ft.Text(texto_dia, weight="bold" if treinou else "normal"),
                        ft.Icon(ft.icons.CHECK, size=15, color="white") if treinou else ft.Container()
                    ], alignment="center", spacing=0, horizontal_alignment="center")

                    card_dia = ft.Container(
                        content=conteudo,
                        width=40, height=45,
                        bgcolor=cor_bg,
                        border_radius=8,
                        alignment=ft.alignment.center,
                        tooltip=tooltip_msg,
                        border=ft.border.all(1, "green") if treinou else None
                    )
                
                row.controls.append(card_dia)
            container_calendario.controls.append(row)
            container_calendario.controls.append(ft.Divider(height=5, color="transparent"))

        # --- CORREÇÃO AQUI TAMBÉM ---
        if container_calendario.page:
            container_calendario.update()

    # Layout Principal
    layout = ft.Container(
        padding=20,
        content=ft.Column([
            ft.Text("Check-in de Treinos", size=24, weight="bold"),
            
            # Área de Ação
            ft.Container(
                padding=15,
                bgcolor=ft.colors.SURFACE_VARIANT,
                border_radius=10,
                content=ft.Column([
                    ft.Text("Marcar treino de hoje:", size=16),
                    dd_treinos,
                    ft.ElevatedButton(
                        "Confirmar Treino Concluído", 
                        icon=ft.icons.CHECK_CIRCLE, 
                        bgcolor="green", color="white",
                        on_click=registrar_checkin,
                        width=300
                    )
                ], horizontal_alignment="center")
            ),
            
            ft.Divider(),
            
            # Área do Calendário
            ft.Container(
                padding=10,
                border=ft.border.all(1, ft.colors.GREY_800),
                border_radius=10,
                content=ft.Column([
                    ft.Row([lbl_mes_ano], alignment="center"),
                    ft.Divider(),
                    container_calendario
                ])
            )
        ], scroll="auto")
    )

    # Inicialização (Agora segura porque não força o update se não tiver página)
    atualizar_opcoes_treino()
    renderizar_calendario()

    # Função wrapper para permitir recarregar quando voltar à aba
    def carregar_agenda_wrapper():
        atualizar_opcoes_treino()
        renderizar_calendario()

    return layout, carregar_agenda_wrapper