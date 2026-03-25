#app/views/nuevo_editar.py
import flet as ft
from app.components.popup import show_popup, close_popup

def formulario_nuevo_editar_producto(page: ft.Page, on_submit, initial: dict | None = None):
    initial = initial or {}

    titulo = ft.Text("Editar producto" if initial.get("id") else "Nuevo producto")

    name = ft.TextField(label="Nombre", value=initial.get("name", ""))
    quantity = ft.TextField(label="Cantidad", value=str(initial.get("quantity", 0)))
    ingreso_date = ft.TextField(label="Ingreso (YYYY-MM-DD)", value=initial.get("ingreso_date", ""))
    min_stock = ft.TextField(label="Stock mínimo", value=str(initial.get("min_stock", 0)))
    max_stock = ft.TextField(label="Stock máximo", value=str(initial.get("max_stock", 0)))

    dlg = ft.AlertDialog(
        modal=True,
        title=titulo,
        content=ft.Container(
            width=420,
            content=ft.Column(
                tight=True,
                controls=[name, quantity, ingreso_date, min_stock, max_stock],
            ),
        ),
        actions_alignment=ft.MainAxisAlignment.END,
    )

    def close():
        dlg.open = False
        page.update()

    def save(_e):
        # Validación
        if not name.value.strip():
            name.error_text = "El nombre es obligatorio"
            page.update()
            return
        name.error_text = None

        try:
            data = {
                "name": name.value.strip(),
                "quantity": int(quantity.value),
                "ingreso_date": ingreso_date.value.strip(),
                "min_stock": int(min_stock.value),
                "max_stock": int(max_stock.value),
            }
        except ValueError:
            quantity.error_text = "Deben ser números enteros"
            page.update()
            return

        on_submit(data)
        close()

    dlg.actions = [
        ft.TextButton("Cancelar", on_click=lambda e: close()),
        ft.ElevatedButton("Guardar", on_click=save),
    ]

    def open_():
        if dlg not in page.overlay:
            page.overlay.append(dlg)
        dlg.open = True
        page.update()

    return dlg, open_, close
