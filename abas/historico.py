import flet as ft
import datetime

def configurar_aba_historico(db, page):
    lista_historico = ft.Column(scroll="auto", expand=True)

    def deletar_historico_click(e):
        id_item = e.control.data
        db.deletar_item_historico(id_item)
        page.overlay.append(ft.SnackBar(ft.Text("Registro apagado."), bgcolor="red", open=True))
        page.update()
        carregar_historico()

    def carregar_historico():
        lista_historico.controls.clear()
        dados = db.ler_historico()
        if not dados:
            lista_historico.controls.append(ft.Container(padding=20, content=ft.Text("Nenhum treino registrado ainda.", color="grey")))
        else:
            for item in dados:
                id_db, nome, peso, reps, data_hora = item
                try:
                    data_formatada = datetime.datetime.strptime(data_hora, "%Y-%m-%d %H:%M").strftime("%d/%m %H:%M")
                except: data_formatada = data_hora

                card = ft.Card(
                    elevation=2,
                    content=ft.Container(
                        padding=10,
                        content=ft.Row([
                            ft.Icon(ft.Icons.FITNESS_CENTER, color="bluegrey"),
                            ft.Column([
                                ft.Text(nome, weight="bold", size=16),
                                ft.Text(f"{peso}kg × {reps} reps", size=14, color="bluegrey")
                            ], spacing=2, expand=True),
                            ft.Column([
                                ft.Text(data_formatada, size=11, color="grey"),
                                ft.IconButton(icon=ft.Icons.DELETE_OUTLINE, icon_color="red300", icon_size=18, data=id_db, on_click=deletar_historico_click)
                            ], alignment="center", horizontal_alignment="end")
                        ], alignment="spaceBetween")
                    )
                )
                lista_historico.controls.append(card)
        try:
            lista_historico.update()
        except:
            pass  # Controle ainda não foi adicionado à página

    layout = ft.Container(
        padding=10, bgcolor=ft.Colors.SURFACE_BRIGHT,
        content=ft.Column([lista_historico]),
        expand=True
    )
    
    return layout, carregar_historico