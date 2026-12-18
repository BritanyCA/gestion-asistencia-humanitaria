"""Primera ventana gráfica del proyecto: mantenimiento de casos.

Las operaciones usan las funciones de gestionar_casos.py, que llaman a
los procedimientos almacenados del esquema PROY_SC504.
"""

from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk

from controles_interfaz import agregar_busqueda, agregar_boton_atras

import oracledb

from gestionar_casos import (
    actualizar_caso,
    eliminar_caso,
    insertar_caso,
    listar_casos,
)


class VentanaCasos:
    """Presenta una ventana para listar y mantener casos."""

    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("SC504 - Gestión de casos")
        self.ventana.geometry("760x520")
        self.ventana.minsize(680, 440)

        self.numero_seleccionado = None
        self.fecha_var = tk.StringVar(value=datetime.now().strftime("%d/%m/%Y"))
        self.estado_var = tk.StringVar()

        self.crear_componentes()
        self.cargar_casos()

    def crear_componentes(self):
        marco = ttk.Frame(self.ventana, padding=16)
        marco.pack(fill="both", expand=True)

        ttk.Label(
            marco,
            text="Mantenimiento de casos",
            font=("Arial", 16, "bold"),
        ).pack(anchor="w", pady=(0, 12))

        # Cierra esta ventana secundaria para regresar al menú principal.
        agregar_boton_atras(marco, self.ventana)

        formulario = ttk.LabelFrame(marco, text="Datos del caso", padding=12)
        formulario.pack(fill="x", pady=(0, 12))

        ttk.Label(formulario, text="Número:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.numero_texto = ttk.Label(formulario, text="Se asigna automáticamente")
        self.numero_texto.grid(row=0, column=1, sticky="w", padx=5, pady=5)

        ttk.Label(formulario, text="Fecha de ingreso (DD/MM/AAAA):").grid(
            row=1, column=0, sticky="w", padx=5, pady=5
        )
        ttk.Entry(formulario, textvariable=self.fecha_var, width=18).grid(
            row=1, column=1, sticky="w", padx=5, pady=5
        )

        ttk.Label(formulario, text="Estado:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        ttk.Entry(formulario, textvariable=self.estado_var, width=28).grid(
            row=2, column=1, sticky="w", padx=5, pady=5
        )

        botones = ttk.Frame(marco)
        botones.pack(fill="x", pady=(0, 12))
        ttk.Button(botones, text="Nuevo", command=self.nuevo).pack(side="left", padx=4)
        ttk.Button(botones, text="Guardar caso", command=self.guardar).pack(side="left", padx=4)
        ttk.Button(botones, text="Actualizar", command=self.actualizar).pack(side="left", padx=4)
        ttk.Button(botones, text="Eliminar", command=self.eliminar).pack(side="left", padx=4)
        ttk.Button(botones, text="Recargar lista", command=self.cargar_casos).pack(side="right", padx=4)

        tabla_marco = ttk.LabelFrame(marco, text="Casos registrados", padding=8)
        tabla_marco.pack(fill="both", expand=True)

        columnas = ("numero", "fecha", "estado")
        self.tabla = ttk.Treeview(tabla_marco, columns=columnas, show="headings", height=10)
        self.tabla.heading("numero", text="NUM_CASO")
        self.tabla.heading("fecha", text="FECHA DE INGRESO")
        self.tabla.heading("estado", text="ESTADO")
        self.tabla.column("numero", width=110, anchor="center")
        self.tabla.column("fecha", width=190, anchor="center")
        self.tabla.column("estado", width=220, anchor="w")

        # Agrega la búsqueda antes de mostrar la tabla para que quede encima.
        agregar_busqueda(tabla_marco, self.tabla)
        self.tabla.pack(fill="both", expand=True)
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar_caso)

        self.estado_barra = ttk.Label(marco, text="Seleccione un caso para actualizarlo o eliminarlo.")
        self.estado_barra.pack(anchor="w", pady=(8, 0))

    def cargar_casos(self):
        try:
            for fila in self.tabla.get_children():
                self.tabla.delete(fila)

            for _numero, numero_mostrar, fecha, estado in listar_casos():
                fecha_texto = fecha.strftime("%d/%m/%Y")
                self.tabla.insert("", "end", values=(numero_mostrar, fecha_texto, estado))

            self.estado_barra.config(text="Lista actualizada desde Oracle.")
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("Error al consultar", str(error))

    def seleccionar_caso(self, _evento=None):
        seleccion = self.tabla.selection()
        if not seleccion:
            return

        valores = self.tabla.item(seleccion[0], "values")
        self.numero_seleccionado = int(valores[0])
        self.numero_texto.config(text=valores[0])
        self.fecha_var.set(valores[1])
        self.estado_var.set(valores[2])
        self.estado_barra.config(text=f"Caso {valores[0]} seleccionado.")

    def obtener_datos(self):
        fecha = datetime.strptime(self.fecha_var.get().strip(), "%d/%m/%Y")
        estado = self.estado_var.get().strip().upper()
        if not estado:
            raise ValueError("Escriba el estado del caso.")
        return fecha, estado

    def nuevo(self):
        self.numero_seleccionado = None
        self.numero_texto.config(text="Se asigna automáticamente")
        self.fecha_var.set(datetime.now().strftime("%d/%m/%Y"))
        self.estado_var.set("")
        self.tabla.selection_remove(*self.tabla.selection())
        self.estado_barra.config(text="Ingrese la fecha y el estado del nuevo caso.")

    def guardar(self):
        try:
            fecha, estado = self.obtener_datos()
            numero = insertar_caso(fecha, estado)
            messagebox.showinfo("Caso registrado", f"Se registró el caso {int(numero):03d}.")
            self.nuevo()
            self.cargar_casos()
        except ValueError as error:
            messagebox.showwarning("Revise los datos", str(error))
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("No se pudo guardar", str(error))

    def actualizar(self):
        if self.numero_seleccionado is None:
            messagebox.showwarning("Seleccione un caso", "Seleccione un caso de la lista para actualizarlo.")
            return
        try:
            fecha, estado = self.obtener_datos()
            actualizar_caso(self.numero_seleccionado, fecha, estado)
            messagebox.showinfo("Caso actualizado", "Los cambios se guardaron correctamente.")
            self.cargar_casos()
        except ValueError as error:
            messagebox.showwarning("Revise los datos", str(error))
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("No se pudo actualizar", str(error))

    def eliminar(self):
        if self.numero_seleccionado is None:
            messagebox.showwarning("Seleccione un caso", "Seleccione un caso de la lista para eliminarlo.")
            return

        numero = self.numero_seleccionado
        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Desea eliminar el caso {numero:03d}?",
        )
        if not confirmar:
            return

        try:
            eliminar_caso(numero)
            messagebox.showinfo("Caso eliminado", f"Se eliminó el caso {numero:03d}.")
            self.nuevo()
            self.cargar_casos()
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("No se pudo eliminar", str(error))


if __name__ == "__main__":
    ventana = tk.Tk()
    aplicacion = VentanaCasos(ventana)
    ventana.mainloop()
