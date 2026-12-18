"""Ventana gráfica para registrar entregas usando los procedimientos Oracle."""

import tkinter as tk
from tkinter import messagebox, ttk

from controles_interfaz import agregar_busqueda, agregar_boton_atras

import oracledb

from conexion_oracle import abrir_conexion

ESQUEMA = "PROY_SC504"


def llamar_lista(nombre):
    """Llama un procedimiento de listado que devuelve SYS_REFCURSOR."""
    with abrir_conexion() as conexion:
        with conexion.cursor() as cursor:
            salida = cursor.var(oracledb.CURSOR)
            cursor.callproc(f"{ESQUEMA}.{nombre}", [salida])
            resultado = salida.getvalue()
            try:
                return resultado.fetchall()
            finally:
                resultado.close()


def guardar_entrega(datos, id_entrega=None):
    """Inserta o actualiza una entrega y confirma la transacción."""
    with abrir_conexion() as conexion:
        try:
            with conexion.cursor() as cursor:
                if id_entrega is None:
                    nuevo_id = cursor.var(oracledb.NUMBER)
                    cursor.callproc(f"{ESQUEMA}.SP_ENTREGA_INSERTAR", [*datos, nuevo_id])
                    id_entrega = nuevo_id.getvalue()
                else:
                    cursor.callproc(f"{ESQUEMA}.SP_ENTREGA_ACTUALIZAR", [id_entrega, *datos])
            conexion.commit()
            return id_entrega
        except Exception:
            conexion.rollback()
            raise


def eliminar_entrega(id_entrega):
    """Elimina una entrega; el procedimiento devuelve las unidades al inventario."""
    with abrir_conexion() as conexion:
        try:
            with conexion.cursor() as cursor:
                cursor.callproc(f"{ESQUEMA}.SP_ENTREGA_ELIMINAR", [id_entrega])
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise


class VentanaEntregas:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("SC504 - Gestión de entregas")
        self.ventana.geometry("1050x650")
        self.ventana.minsize(900, 560)
        self.catalogos = {"casos": {}, "beneficiarios": {}, "kits": {}, "usuarios": {}}
        self.filas_beneficiarios = []
        self.id_seleccionado = None
        self.vars = {
            "caso": tk.StringVar(),
            "beneficiario": tk.StringVar(),
            "kit": tk.StringVar(),
            "usuario": tk.StringVar(),
            "cantidad": tk.StringVar(value="1"),
        }
        self.crear_componentes()
        self.cargar_catalogos()
        self.cargar_entregas()
        self.cargar_inventario()

    def crear_componentes(self):
        marco = ttk.Frame(self.ventana, padding=14)
        marco.pack(fill="both", expand=True)
        ttk.Label(marco, text="Mantenimiento de entregas", font=("Arial", 16, "bold")).pack(anchor="w", pady=(0, 10))

        # Cierra esta ventana secundaria y conserva abierto el menú principal.
        agregar_boton_atras(marco, self.ventana)

        formulario = ttk.LabelFrame(marco, text="Datos de la entrega", padding=10)
        formulario.pack(fill="x", pady=(0, 10))
        campos = [
            ("Caso:", "caso"), ("Beneficiario:", "beneficiario"),
            ("Kit:", "kit"), ("Usuario responsable:", "usuario"),
            ("Cantidad:", "cantidad"),
        ]
        for indice, (etiqueta, clave) in enumerate(campos):
            fila, lado = divmod(indice, 2)
            col = lado * 2
            ttk.Label(formulario, text=etiqueta).grid(row=fila, column=col, sticky="w", padx=5, pady=5)
            if clave == "cantidad":
                ttk.Entry(formulario, textvariable=self.vars[clave], width=18).grid(row=fila, column=col + 1, sticky="w", padx=5, pady=5)
            else:
                combo = ttk.Combobox(formulario, textvariable=self.vars[clave], state="readonly", width=42)
                combo.grid(row=fila, column=col + 1, sticky="ew", padx=5, pady=5)
                setattr(self, f"combo_{clave}", combo)
        formulario.columnconfigure(1, weight=1)
        formulario.columnconfigure(3, weight=1)
        self.combo_caso.bind("<<ComboboxSelected>>", self.cambiar_caso)

        botones = ttk.Frame(marco)
        botones.pack(fill="x", pady=(0, 10))
        ttk.Button(botones, text="Nueva", command=self.nueva).pack(side="left", padx=4)
        ttk.Button(botones, text="Registrar entrega", command=self.guardar).pack(side="left", padx=4)
        ttk.Button(botones, text="Actualizar", command=self.actualizar).pack(side="left", padx=4)
        ttk.Button(botones, text="Eliminar", command=self.eliminar).pack(side="left", padx=4)
        ttk.Button(botones, text="Recargar datos", command=self.recargar).pack(side="right", padx=4)

        tabla_marco = ttk.LabelFrame(marco, text="Entregas registradas", padding=8)
        tabla_marco.pack(fill="both", expand=True)
        columnas = ("id", "caso", "beneficiario", "kit", "usuario", "fecha", "cantidad", "tipo")
        self.tabla = ttk.Treeview(tabla_marco, columns=columnas, show="headings")
        titulos = {
            "id": "ID", "caso": "CASO", "beneficiario": "BENEFICIARIO", "kit": "KIT",
            "usuario": "RESPONSABLE", "fecha": "FECHA", "cantidad": "CANTIDAD", "tipo": "TIPO DE FECHA",
        }
        anchos = {"id": 45, "caso": 60, "beneficiario": 155, "kit": 130, "usuario": 130, "fecha": 130, "cantidad": 80, "tipo": 130}
        for columna in columnas:
            self.tabla.heading(columna, text=titulos[columna])
            self.tabla.column(columna, width=anchos[columna], anchor="center")
        barra = ttk.Scrollbar(tabla_marco, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=barra.set)

        # Permite localizar entregas por los datos que aparecen en la tabla.
        agregar_busqueda(tabla_marco, self.tabla)
        self.tabla.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar)

        inventario_marco = ttk.LabelFrame(marco, text="Existencias actuales", padding=8)
        inventario_marco.pack(fill="x", pady=(10, 0))
        self.inventario_texto = ttk.Label(inventario_marco, text="Presione Recargar datos para consultar el inventario.")
        self.inventario_texto.pack(anchor="w")
        self.mensaje = ttk.Label(marco, text="Las operaciones de entrega actualizan el inventario y generan auditoría en Oracle.")
        self.mensaje.pack(anchor="w", pady=(8, 0))

    def cargar_catalogos(self):
        try:
            casos = llamar_lista("SP_CASO_LISTAR")
            self.catalogos["casos"] = {f"{fila[1]} - {fila[3]}": int(fila[0]) for fila in casos}
            self.combo_caso["values"] = list(self.catalogos["casos"])

            self.filas_beneficiarios = llamar_lista("SP_BENEFICIARIO_LISTAR")
            self.cambiar_caso()

            inventario = llamar_lista("SP_INVENTARIO_LISTAR")
            kits = {}
            for fila in inventario:
                id_kit, nombre, disponibles = int(fila[1]), str(fila[2]), int(fila[3])
                kits[f"{id_kit} - {nombre} (disponibles: {disponibles})"] = id_kit
            self.catalogos["kits"] = kits
            self.combo_kit["values"] = list(kits)

            usuarios = llamar_lista("SP_USUARIO_LISTAR")
            self.catalogos["usuarios"] = {
                f"{int(fila[0])} - {fila[1]} ({fila[2]})": int(fila[0])
                for fila in usuarios
            }
            self.combo_usuario["values"] = list(self.catalogos["usuarios"])
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("Error al cargar opciones", str(error))

    def cambiar_caso(self, _evento=None):
        caso_elegido = self.vars["caso"].get()
        numero = self.catalogos["casos"].get(caso_elegido)
        opciones = {}
        for fila in self.filas_beneficiarios:
            if numero is None or int(fila[1]) == numero:
                nombre = f"{fila[0]} - {fila[6]} {fila[7]} (cédula: {fila[5]})"
                opciones[nombre] = int(fila[0])
        self.catalogos["beneficiarios"] = opciones
        self.combo_beneficiario["values"] = list(opciones)
        if self.vars["beneficiario"].get() not in opciones:
            self.vars["beneficiario"].set("")

    def cargar_entregas(self):
        try:
            for elemento in self.tabla.get_children():
                self.tabla.delete(elemento)
            for fila in llamar_lista("SP_ENTREGA_LISTAR"):
                fecha = fila[5].strftime("%d/%m/%Y %H:%M") if fila[5] else ""
                self.tabla.insert("", "end", values=(fila[0], fila[1], fila[2], fila[3], fila[4], fecha, fila[6], fila[7]))
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("Error al consultar entregas", str(error))

    def cargar_inventario(self):
        try:
            filas = llamar_lista("SP_INVENTARIO_LISTAR")
            if not filas:
                self.inventario_texto.config(text="No hay kits registrados en el inventario.")
                return
            resumen = "     ".join(f"{fila[2]}: {fila[3]} unidades" for fila in filas)
            self.inventario_texto.config(text=resumen)
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("Error al consultar inventario", str(error))

    def recargar(self):
        self.cargar_catalogos()
        self.cargar_entregas()
        self.cargar_inventario()

    def obtener_datos(self):
        caso = self.catalogos["casos"].get(self.vars["caso"].get())
        beneficiario = self.catalogos["beneficiarios"].get(self.vars["beneficiario"].get())
        kit = self.catalogos["kits"].get(self.vars["kit"].get())
        usuario = self.catalogos["usuarios"].get(self.vars["usuario"].get())
        if None in (caso, beneficiario, kit, usuario):
            raise ValueError("Seleccione un caso, un beneficiario, un kit y un usuario responsable.")
        try:
            cantidad = int(self.vars["cantidad"].get().strip())
        except ValueError as error:
            raise ValueError("La cantidad debe ser un número entero mayor que cero.") from error
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero.")
        return [caso, beneficiario, kit, usuario, cantidad]

    def nueva(self):
        self.id_seleccionado = None
        for clave in self.vars:
            self.vars[clave].set("1" if clave == "cantidad" else "")
        self.tabla.selection_remove(*self.tabla.selection())
        self.mensaje.config(text="Seleccione los datos y la cantidad para registrar una entrega.")

    def guardar(self):
        try:
            id_entrega = guardar_entrega(self.obtener_datos())
            messagebox.showinfo("Entrega registrada", f"Se registró la entrega {int(id_entrega)}. El inventario se actualizó.")
            self.nueva()
            self.recargar()
        except ValueError as error:
            messagebox.showwarning("Revise los datos", str(error))
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("No se pudo registrar", str(error))

    def seleccionar(self, _evento=None):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        valores = self.tabla.item(seleccion[0], "values")
        self.id_seleccionado = int(valores[0])
        numero_caso = int(valores[1])
        caso_mostrar = next((nombre for nombre, numero in self.catalogos["casos"].items() if numero == numero_caso), "")
        self.vars["caso"].set(caso_mostrar)
        self.cambiar_caso()

        # El listado muestra nombres legibles; se usa el caso para distinguir
        # beneficiarios y los nombres de catálogo para recuperar sus IDs.
        nombre_beneficiario = str(valores[2])
        beneficiario = next((nombre for nombre in self.catalogos["beneficiarios"] if nombre.split(" - ", 1)[1].split(" (cédula:", 1)[0] == nombre_beneficiario), "")
        self.vars["beneficiario"].set(beneficiario)
        kit = next((nombre for nombre in self.catalogos["kits"] if nombre.split(" - ", 1)[1].rsplit(" (disponibles:", 1)[0] == str(valores[3])), "")
        self.vars["kit"].set(kit)
        usuario = next((nombre for nombre in self.catalogos["usuarios"] if nombre.split(" - ", 1)[1].rsplit(" (", 1)[0] == str(valores[4])), "")
        self.vars["usuario"].set(usuario)
        self.vars["cantidad"].set(str(valores[6]))
        self.mensaje.config(text=f"Entrega {self.id_seleccionado} seleccionada.")

    def actualizar(self):
        if self.id_seleccionado is None:
            messagebox.showwarning("Seleccione una entrega", "Seleccione una entrega de la lista para actualizarla.")
            return
        try:
            guardar_entrega(self.obtener_datos(), self.id_seleccionado)
            messagebox.showinfo("Entrega actualizada", "Se actualizaron la entrega y las existencias del inventario.")
            self.recargar()
        except ValueError as error:
            messagebox.showwarning("Revise los datos", str(error))
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("No se pudo actualizar", str(error))

    def eliminar(self):
        if self.id_seleccionado is None:
            messagebox.showwarning("Seleccione una entrega", "Seleccione una entrega de la lista para eliminarla.")
            return
        if not messagebox.askyesno("Confirmar eliminación", f"¿Desea eliminar la entrega {self.id_seleccionado}? El inventario recuperará esas unidades."):
            return
        try:
            id_entrega = self.id_seleccionado
            eliminar_entrega(id_entrega)
            messagebox.showinfo("Entrega eliminada", "La entrega se eliminó y las unidades regresaron al inventario.")
            self.nueva()
            self.recargar()
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("No se pudo eliminar", str(error))


if __name__ == "__main__":
    ventana = tk.Tk()
    aplicacion = VentanaEntregas(ventana)
    ventana.mainloop()
