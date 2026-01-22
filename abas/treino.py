# --- ARQUIVO: abas/treino.py ---
import flet as ft
from api import FitnessAPI

def configurar_aba_treino(db, page, abrir_registro_func, on_exercicio_added):
    
    api = FitnessAPI()
    
    # Área principal que vai alternar entre "Lista de Templates" e "Lista de Exercícios"
    area_conteudo = ft.Column(scroll="auto", expand=True)
    
    # Variável para saber em qual gaveta estamos (None = Tela Inicial)
    estado_atual = {"template_id": None, "template_nome": ""}

    IMG_PADRAO = "https://cdn-icons-png.flaticon.com/512/2548/2548532.png"

    # =================================================================
    # PARTE 1: GESTÃO DE TEMPLATES (AS GAVETAS)
    # =================================================================
    
    def criar_template_click(e):
        if not txt_novo_template.value: return
        db.criar_template(txt_novo_template.value)
        txt_novo_template.value = ""
        carregar_templates()
        page.update()

    def apagar_template_click(e):
        id_template = e.control.data
        db.deletar_template(id_template)
        carregar_templates()
        page.update()

    def abrir_template_click(e):
        # Entra na gaveta
        dados = e.control.data # (id, nome)
        estado_atual["template_id"] = dados[0]
        estado_atual["template_nome"] = dados[1]
        carregar_exercicios_do_template()

    txt_novo_template = ft.TextField(hint_text="Nome do Treino (ex: Peito/Tríceps)", expand=True, text_size=14)
    btn_add_template = ft.IconButton(icon=ft.icons.ADD_BOX, icon_color="blue", tooltip="Criar Gaveta", on_click=criar_template_click)

    def carregar_templates():
        """Renderiza a lista de gavetas (Treino A, Treino B, etc)"""
        area_conteudo.controls.clear()
        
        # Cabeçalho
        area_conteudo.controls.append(
            ft.Container(
                content=ft.Row([txt_novo_template, btn_add_template]),
                padding=10
            )
        )

        lista = db.listar_templates()
        if not lista:
            area_conteudo.controls.append(ft.Text("Nenhum treino criado. Comece criando uma gaveta!", color="grey", text_align="center"))
        
        for item in lista:
            id_t, nome_t = item
            
            card = ft.Card(
                content=ft.Container(
                    padding=15,
                    content=ft.Row([
                        ft.Icon(ft.icons.ASSIGNMENT, color=ft.colors.CYAN_700, size=30),
                        ft.Text(nome_t, size=18, weight="bold", expand=True),
                        ft.IconButton(icon=ft.icons.ARROW_FORWARD, data=(id_t, nome_t), on_click=abrir_template_click),
                        ft.IconButton(icon=ft.icons.DELETE_FOREVER, icon_color="red", data=id_t, on_click=apagar_template_click)
                    ], alignment="spaceBetween"),
                    on_click=abrir_template_click, # Clicar no card também abre
                    data=(id_t, nome_t)
                )
            )
            area_conteudo.controls.append(card)
        
        page.update()

    # =================================================================
    # PARTE 2: GESTÃO DE EXERCÍCIOS (DENTRO DA GAVETA)
    # =================================================================

    def voltar_para_templates(e):
        estado_atual["template_id"] = None
        carregar_templates()

    # --- DIALOG DO CATÁLOGO (Reaproveitado e Adaptado) ---
    coluna_resultados_api = ft.Column(scroll="auto", height=300)
    txt_busca_api = ft.TextField(hint_text="Ex: curl, press", expand=True, on_submit=lambda e: buscar_na_api_click(e))
    
    dlg_catalogo = ft.AlertDialog(
        title=ft.Text("Catálogo Online"),
        content=ft.Column([
            ft.Text("Use o olho 👁️ para ver a imagem antes de baixar.", size=12, color="grey"),
            ft.Row([txt_busca_api, ft.IconButton(icon=ft.icons.SEARCH, on_click=lambda e: buscar_na_api_click(e))]),
            ft.Divider(),
            coluna_resultados_api
        ], tight=True, width=550),
    )
    page.overlay.append(dlg_catalogo)

    def carregar_imagem_detalhe(e):
        """Lazy Loading da imagem"""
        dados = e.control.data
        ex_id = dados['id']
        img_control = dados['img_control']
        btn_control = e.control 

        btn_control.icon = ft.icons.DOWNLOADING
        btn_control.disabled = True
        btn_control.update()

        b64_img = api.obter_imagem_por_id(ex_id)

        if b64_img:
            img_control.src = "" 
            img_control.src_base64 = b64_img
            img_control.data = b64_img 
            img_control.update()
        
        btn_control.visible = False
        btn_control.update()

    def importar_exercicio_click(e):
        """Salva o exercício DENTRO DO TEMPLATE ATUAL"""
        if estado_atual["template_id"] is None: return # Segurança

        dados_btn = e.control.data
        nome = dados_btn['nome']
        ex_id = dados_btn['id']
        img_control = dados_btn['img_control']
        
        img_base64 = img_control.data 

        if not img_base64:
            snack = ft.SnackBar(ft.Text("Baixando imagem..."), duration=1000)
            page.overlay.append(snack)
            snack.open = True
            page.update()
            img_base64 = api.obter_imagem_por_id(ex_id)

        # AQUI ESTÁ A MUDANÇA: Passamos o template_id
        db.adicionar_exercicio(nome, img_base64, estado_atual["template_id"])
        
        page.overlay.append(ft.SnackBar(ft.Text(f"Adicionado ao treino '{estado_atual['template_nome']}'!"), bgcolor="green"))
        dlg_catalogo.open = False
        page.update()
        carregar_exercicios_do_template() # Recarrega a lista interna
        on_exercicio_added()

    def buscar_na_api_click(e):
        termo = txt_busca_api.value
        if not termo: return
        
        coluna_resultados_api.controls.clear()
        coluna_resultados_api.controls.append(ft.ProgressBar())
        dlg_catalogo.update()

        resultados = api.buscar_exercicios(termo)
        coluna_resultados_api.controls.clear()
        
        if not resultados:
            coluna_resultados_api.controls.append(ft.Text("Nada encontrado."))
        else:
            for item in resultados:
                nome = item['nome']
                ex_id = item['id']
                musculo = item['musculo']

                img_display = ft.Image(src=IMG_PADRAO, width=70, height=70, fit=ft.ImageFit.CONTAIN, data=None)

                btn_ver_img = ft.IconButton(
                    icon=ft.icons.VISIBILITY, tooltip="Ver Imagem", icon_color="blue",
                    data={'id': ex_id, 'img_control': img_display}, on_click=carregar_imagem_detalhe
                )

                coluna_resultados_api.controls.append(
                    ft.Container(
                        padding=10, border=ft.border.all(1, "grey300"), border_radius=8,
                        content=ft.Row([
                            ft.Stack([ft.Container(content=img_display, width=70, height=70)]),
                            ft.Column([
                                ft.Text(nome, weight="bold", size=14, width=200, no_wrap=False),
                                ft.Text(f"Alvo: {musculo}", size=12, italic=True),
                            ], spacing=2, expand=True),
                            ft.Row([
                                btn_ver_img,
                                ft.IconButton(
                                    icon=ft.icons.DOWNLOAD, tooltip="Importar", icon_color="green",
                                    data={'nome': nome, 'id': ex_id, 'img_control': img_display}, 
                                    on_click=importar_exercicio_click
                                )
                            ], spacing=0)
                        ], alignment="spaceBetween")
                    )
                )
        dlg_catalogo.update()

    # --- LISTAGEM DE EXERCÍCIOS DENTRO DO TEMPLATE ---
    
    txt_novo_manual = ft.TextField(hint_text="Adicionar manual...", expand=True, text_size=14)

    def add_manual_click(e):
        if txt_novo_manual.value and estado_atual["template_id"]:
            db.adicionar_exercicio(txt_novo_manual.value, None, estado_atual["template_id"])
            txt_novo_manual.value = ""
            carregar_exercicios_do_template()
            on_exercicio_added()
            page.update()

    def deletar_exercicio_interno(e):
        nome = e.control.data
        if estado_atual["template_id"]:
            db.deletar_exercicio(nome, estado_atual["template_id"])
            carregar_exercicios_do_template()
            on_exercicio_added()
            page.update()

    def carregar_exercicios_do_template():
        area_conteudo.controls.clear()
        
        # Cabeçalho do Treino
        area_conteudo.controls.append(
            ft.Container(
                bgcolor="blue50", padding=10, border_radius=5,
                content=ft.Row([
                    ft.IconButton(icon=ft.icons.ARROW_BACK, on_click=voltar_para_templates),
                    ft.Text(f"Treino: {estado_atual['template_nome']}", size=20, weight="bold", color="blue"),
                ])
            )
        )

        # Barra de Adição
        area_conteudo.controls.append(
            ft.Row([
                txt_novo_manual,
                ft.IconButton(icon=ft.icons.ADD_CIRCLE, icon_color="blue", on_click=add_manual_click),
                ft.ElevatedButton("Catálogo Online", icon=ft.icons.SEARCH, on_click=lambda e: [setattr(dlg_catalogo, 'open', True), page.update()])
            ])
        )

        # Lista
        exercicios = db.ler_exercicios(estado_atual["template_id"])
        
        if not exercicios:
            area_conteudo.controls.append(ft.Text("Gaveta vazia. Adicione exercícios!", italic=True))
        
        for item in exercicios:
            nome_ex = item[0]
            dado_img = item[1]

            if dado_img and dado_img.startswith("http"):
                conteudo_img = ft.Image(src=dado_img, fit=ft.ImageFit.COVER)
            elif dado_img:
                conteudo_img = ft.Image(src_base64=dado_img, fit=ft.ImageFit.COVER)
            else:
                conteudo_img = ft.Icon(ft.icons.FITNESS_CENTER, color="white")

            avatar = ft.Container(
                content=conteudo_img, width=50, height=50, 
                bgcolor="blue" if not dado_img else None, 
                border_radius=5, clip_behavior=ft.ClipBehavior.HARD_EDGE, alignment=ft.alignment.center
            )

            area_conteudo.controls.append(
                ft.Container(
                    padding=10, border=ft.border.only(bottom=ft.border.BorderSide(1, "grey300")),
                    content=ft.Row([
                        avatar,
                        ft.Text(nome_ex, size=16, expand=True, weight="w500"),
                        ft.Row([
                            ft.IconButton(icon=ft.icons.ADD_TASK, icon_color="blue", data=nome_ex, on_click=abrir_registro_func),
                            ft.IconButton(icon=ft.icons.DELETE_OUTLINE, icon_color="red200", data=nome_ex, on_click=deletar_exercicio_interno)
                        ], spacing=0)
                    ], alignment="spaceBetween")
                )
            )
        
        page.update()

    # --- INICIALIZAÇÃO ---
    carregar_templates()
    
    # Layout retornado é apenas a área de conteúdo dinâmica
    return ft.Container(padding=15, content=area_conteudo), carregar_templates