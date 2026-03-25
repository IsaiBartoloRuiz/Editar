import flet as ft
from typing import Any
from app.services.transacciones_api_productos import list_products, create_product, update_product
from app.styles.estilos import Colors, Textos_estilos, Card
from app.components.popup import show_popup, show_snackbar
from app.components.error import ApiError, api_error_to_text
from app.views.nuevo_editar import formulario_nuevo_editar_producto

def products_view(page: ft.Page) -> ft.Control:
    ########### Nuevo producto ###########
    def inicio_nuevo_producto(_e):
        def crear_nuevo_producto(data: dict):
            try:
                create_product(data)
                cargar_datos()
                show_snackbar(page, "Producto creado.", bgcolor=Colors.SUCCESS)
            except ApiError as ex:
                show_popup(page, "Error", api_error_to_text(ex))
            except Exception as ex:
                show_popup(page, "Error", str(ex))

        dlg, open_, close = formulario_nuevo_editar_producto(
            page,
            on_submit=crear_nuevo_producto,
            initial=None
        )
        open_()
    ########### FIN nuevo producto ###########

    ########### Editar producto ###########
    def inicio_editar_producto(p: dict[str, Any]):
        def editar_producto(data: dict):
            try:
                update_product(p["id"], data)
                cargar_datos()
                show_snackbar(page, "Producto actualizado.", bgcolor=Colors.SUCCESS)
            except ApiError as ex:
                show_popup(page, "Error", api_error_to_text(ex))
            except Exception as ex:
                show_popup(page, "Error", str(ex))

        dlg, open_, close = formulario_nuevo_editar_producto(
            page,
            on_submit=editar_producto,
            initial=p
        )
        open_()
    ########### FIN editar producto ###########

    btn_nuevo = ft.ElevatedButton(
        "Nuevo producto",
        icon=ft.Icons.ADD,
        on_click=inicio_nuevo_producto
    )

    rows_data: list[dict[str, Any]] = []
    total_text = ft.Text("Total de productos: (cargando...)", style=Textos_estilos.H4)

    columnas = [
        ft.DataColumn(label=ft.Text("Nombre", style=Textos_estilos.H4)),
        ft.DataColumn(label=ft.Text("Cantidad", style=Textos_estilos.H4)),
        ft.DataColumn(label=ft.Text("Fecha Ingreso", style=Textos_estilos.H4)),
        ft.DataColumn(label=ft.Text("Stock Min", style=Textos_estilos.H4)),
        ft.DataColumn(label=ft.Text("Stock Max", style=Textos_estilos.H4)),
        ft.DataColumn(label=ft.Text("Acciones", style=Textos_estilos.H4)),
    ]

    # Se definen las filas de la tabla
    # Cada data.append agrega una fila
    data = []
    data.append(
        ft.DataRow(
            cells=[
                ft.DataCell(ft.Text("nombre1...")),
                ft.DataCell(ft.Text("cantidad1...")),
                ft.DataCell(ft.Text("ingreso1...")),
                ft.DataCell(ft.Text("min1...")),
                ft.DataCell(ft.Text("max1...")),
                #### Se agrega para editar producto ###
                ft.DataCell(ft.Text("..."))
            ]
        )
    )

    tabla = ft.DataTable(
        columns=columnas,
        rows=data,
        width=1000,
        heading_row_height=60,
        heading_row_color=Colors.BG,
        data_row_max_height=60,
        data_row_min_height=48,
    )

    def cargar_datos(e=None):
        try:
            result = list_products()
            if "items" in result:
                products = result["items"]
                total_items = result.get("total", len(products))
                total_text.value = f"Total de productos: {total_items}"
                nuevas_filas = []
                # Toda la tabla de la BD está en rows_data
                # De rows_data se deposita cada registro en p
                for p in products:
                    # Cada registro se agrega al final de la lista
                    nuevas_filas.append(
                        # Se crea una fila de flet
                        ft.DataRow(
                            # A la fila se le agregan celdas
                            cells=[
                                # A cada celda se le agrega la información de la BD (p)
                                ft.DataCell(ft.Text(p.get("name", ""))),
                                ft.DataCell(ft.Text(str(p.get("quantity", "")))),
                                ft.DataCell(ft.Text(p.get("ingreso_date", "") or "")),
                                ft.DataCell(ft.Text(str(p.get("min_stock", "")))),
                                ft.DataCell(ft.Text(str(p.get("max_stock", "")))),
                                ### Se agrega para editar producto ###
                                ft.DataCell(
                                    ft.Row(
                                        controls=[
                                            ft.IconButton(
                                                icon=ft.Icons.EDIT,
                                                tooltip="Editar",
                                                on_click=lambda e, p=p: inicio_editar_producto(p)
                                            ),
                                            # ft.IconButton(
                                            #     icon=ft.Icons.DELETE,
                                            #     tooltip="Borrar",
                                            #     on_click=lambda e, p=p: inicio_borrar_producto(p)
                                            # )
                                        ]
                                    )
                                )
                            ]
                        )
                    )
                # A la tabla de flet se le agrega toda la lista nuevas_filas
                tabla.rows = nuevas_filas
                # El agregar esas filas a la tabla, no actualiza la vista, es necesario actualizar
                page.update()
            else:
                total_text.value = "Error: No se pudieron cargar los datos"
                page.update()
        except Exception as e:
            total_text.value = f"Error al cargar datos: {str(e)}"
            page.update()

    btn_recargar = ft.ElevatedButton("Recargar datos", on_click=cargar_datos)
    cargar_datos()
    contenido = ft.Column([btn_nuevo, total_text, ft.Container(content=tabla)])
    # return contenido
    tarjeta = ft.Container(content=contenido, **Card.tarjeta)
    return tarjeta
