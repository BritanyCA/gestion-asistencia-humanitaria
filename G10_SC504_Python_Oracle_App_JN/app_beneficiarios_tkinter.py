"""Ventana gráfica sencilla para mantener beneficiarios en Oracle."""

import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from controles_interfaz import agregar_busqueda, agregar_boton_atras

import oracledb

from conexion_oracle import abrir_conexion

ESQUEMA = "PROY_SC504"


def obtener_lista(nombre_procedimiento):
    """Ejecuta un procedimiento de listado y devuelve sus filas."""
    with abrir_conexion() as conexion:
        with conexion.cursor() as cursor:
            salida = cursor.var(oracledb.CURSOR)
            cursor.callproc(f"{ESQUEMA}.{nombre_procedimiento}", [salida])
            cursor_salida = salida.getvalue()
            try:
                return cursor_salida.fetchall()
            finally:
                cursor_salida.close()


def listar_beneficiarios():
    return obtener_lista("SP_BENEFICIARIO_LISTAR")


def listar_casos():
    return obtener_lista("SP_CASO_LISTAR")


def listar_vulnerabilidades():
    return obtener_lista("SP_VULNERABILIDAD_LISTAR")


def guardar_beneficiario(datos, identificador=None):
    """Inserta o actualiza el beneficiario con los procedimientos Oracle."""
    with abrir_conexion() as conexion:
        try:
            with conexion.cursor() as cursor:
                if identificador is None:
                    nuevo_id = cursor.var(oracledb.NUMBER)
                    cursor.callproc(
                        f"{ESQUEMA}.SP_BENEFICIARIO_INSERTAR",
                        [*datos, nuevo_id],
                    )
                    identificador = nuevo_id.getvalue()
                else:
                    cursor.callproc(
                        f"{ESQUEMA}.SP_BENEFICIARIO_ACTUALIZAR",
                        [identificador, *datos],
                    )
            conexion.commit()
            return identificador
        except Exception:
            conexion.rollback()
            raise


def eliminar_beneficiario(identificador):
    with abrir_conexion() as conexion:
        try:
            with conexion.cursor() as cursor:
                cursor.callproc(
                    f"{ESQUEMA}.SP_BENEFICIARIO_ELIMINAR", [identificador]
                )
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise


class VentanaBeneficiarios:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("SC504 - Gestión de beneficiarios")
        self.ventana.geometry("1250x700")
        self.ventana.minsize(1050, 600)
        self.id_seleccionado = None
        self.casos = {}
        self.vulnerabilidades = {}
        self.variables = {
            "caso": tk.StringVar(),
            "vulnerabilidad": tk.StringVar(),
            "cedula": tk.StringVar(),
            "nombre": tk.StringVar(),
            "apellido": tk.StringVar(),
            "direccion": tk.StringVar(),
            "fecha_nacimiento": tk.StringVar(),
            "estado": tk.StringVar(value="ACTIVO"),
        }
        self.crear_componentes()
        self.cargar_catalogos()
        self.cargar_beneficiarios()

    def crear_componentes(self):
        marco = ttk.Frame(self.ventana, padding=14)
        marco.pack(fill="both", expand=True)
        ttk.Label(marco, text="Mantenimiento de beneficiarios", font=("Arial", 16, "bold")).pack(anchor="w", pady=(0, 10))

        # Permite cerrar el módulo y volver al menú sin cerrar la aplicación.
        agregar_boton_atras(marco, self.ventana)

        formulario = ttk.LabelFrame(marco, text="Datos del beneficiario", padding=10)
        formulario.pack(fill="x", pady=(0, 10))
        campos = [
            ("Caso:", "caso", "combo"),
            ("Vulnerabilidad (opcional):", "vulnerabilidad", "combo"),
            ("Cédula:", "cedula", "entry"),
            ("Nombre:", "nombre", "entry"),
            ("Apellido:", "apellido", "entry"),
            ("Dirección:", "direccion", "entry"),
            ("Fecha de nacimiento (AAAA-MM-DD):", "fecha_nacimiento", "entry"),
            ("Estado:", "estado", "entry"),
        ]
        for indice, (etiqueta, clave, tipo) in enumerate(campos):
            fila, columna = divmod(indice, 2)
            base = columna * 2
            ttk.Label(formulario, text=etiqueta).grid(row=fila, column=base, sticky="w", padx=5, pady=5)
            if tipo == "combo":
                entrada = ttk.Combobox(formulario, textvariable=self.variables[clave], state="readonly", width=34)
                entrada.grid(row=fila, column=base + 1, sticky="ew", padx=5, pady=5)
                if clave == "caso":
                    self.combo_caso = entrada
                else:
                    self.combo_vulnerabilidad = entrada
            else:
                ttk.Entry(formulario, textvariable=self.variables[clave], width=37).grid(row=fila, column=base + 1, sticky="ew", padx=5, pady=5)
        formulario.columnconfigure(1, weight=1)
        formulario.columnconfigure(3, weight=1)

        botones = ttk.Frame(marco)
        botones.pack(fill="x", pady=(0, 10))
        ttk.Button(botones, text="Nuevo", command=self.nuevo).pack(side="left", padx=4)
        ttk.Button(botones, text="Guardar beneficiario", command=self.guardar).pack(side="left", padx=4)
        ttk.Button(botones, text="Actualizar", command=self.actualizar).pack(side="left", padx=4)
        ttk.Button(botones, text="Eliminar", command=self.eliminar).pack(side="left", padx=4)
        ttk.Button(botones, text="Recargar lista", command=self.cargar_beneficiarios).pack(side="right", padx=4)

        tabla_marco = ttk.LabelFrame(marco, text="Beneficiarios registrados", padding=8)
        tabla_marco.pack(fill="both", expand=True)
        columnas = ("id", "cedula", "nombre", "apellido", "caso", "vulnerabilidad", "fecha_nacimiento", "edad", "grupo_edad", "estado")
        self.tabla = ttk.Treeview(tabla_marco, columns=columnas, show="headings")
        encabezados = {
            "id": "ID", "cedula": "CÉDULA", "nombre": "NOMBRE", "apellido": "APELLIDO",
            "caso": "CASO", "vulnerabilidad": "VULNERABILIDAD",
            "fecha_nacimiento": "F. NACIMIENTO", "edad": "EDAD",
            "grupo_edad": "GRUPO EDAD", "estado": "ESTADO",
        }
        anchos = {"id": 55, "cedula": 120, "nombre": 130, "apellido": 130, "caso": 70, "vulnerabilidad": 180, "fecha_nacimiento": 110, "edad": 55, "grupo_edad": 95, "estado": 90}
        for columna in columnas:
            self.tabla.heading(columna, text=encabezados[columna])
            self.tabla.column(columna, width=anchos[columna], anchor="center")
        barra = ttk.Scrollbar(tabla_marco, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=barra.set)

        # Busca por cédula, nombre, caso, vulnerabilidad u otra columna visible.
        agregar_busqueda(tabla_marco, self.tabla)
        self.tabla.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar)
        self.mensaje = ttk.Label(marco, text="Seleccione un registro para actualizarlo o eliminarlo.")
        self.mensaje.pack(anchor="w", pady=(7, 0))

    def cargar_catalogos(self):
        try:
            filas_caso = listar_casos()
            self.casos = {str(fila[1]): int(fila[0]) for fila in filas_caso}
            self.combo_caso["values"] = list(self.casos)
            filas_vulnerabilidad = listar_vulnerabilidades()
            self.vulnerabilidades = {f"{fila[0]} - {fila[1]}": int(fila[0]) for fila in filas_vulnerabilidad}
            self.combo_vulnerabilidad["values"] = [""] + list(self.vulnerabilidades)
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("Error al cargar opciones", str(error))

    def cargar_beneficiarios(self):
        try:
            for fila in self.tabla.get_children():
                self.tabla.delete(fila)
            for fila in listar_beneficiarios():
                # El procedimiento también devuelve la fecha de nacimiento, edad calculada y grupo de edad.
                fecha = fila[9].strftime("%Y-%m-%d") if fila[9] else ""
                self.tabla.insert("", "end", values=(fila[0], fila[5], fila[6], fila[7], fila[2], fila[4], fecha, fila[10] if fila[10] is not None else "", fila[11], fila[12]))
            self.mensaje.config(text="Lista actualizada desde Oracle.")
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("Error al consultar", str(error))

    def seleccionar(self, _evento=None):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        fila_tabla = self.tabla.item(seleccion[0], "values")
        self.id_seleccionado = int(fila_tabla[0])
        # Se busca el registro completo para llenar también dirección e IDs internos.
        try:
            fila = next(r for r in listar_beneficiarios() if int(r[0]) == self.id_seleccionado)
            self.variables["caso"].set(str(fila[2]))
            if fila[3] is None:
                self.variables["vulnerabilidad"].set("")
            else:
                self.variables["vulnerabilidad"].set(f"{fila[3]} - {fila[4]}")
            for clave, valor in (("cedula", fila[5]), ("nombre", fila[6]), ("apellido", fila[7]), ("direccion", fila[8] or ""), ("estado", fila[12])):
                self.variables[clave].set(valor or "")
            fecha_nacimiento = fila[9]
            self.variables["fecha_nacimiento"].set(
                fecha_nacimiento.strftime("%Y-%m-%d") if fecha_nacimiento else ""
            )
            self.mensaje.config(text=f"Beneficiario {self.id_seleccionado} seleccionado.")
        except (StopIteration, oracledb.Error, RuntimeError) as error:
            messagebox.showerror("No se pudo cargar el registro", str(error))

    def obtener_datos(self):
        caso_texto = self.variables["caso"].get()
        if caso_texto not in self.casos:
            raise ValueError("Seleccione un caso de la lista.")
        cedula = self.variables["cedula"].get().strip()
        nombre = self.variables["nombre"].get().strip()
        apellido = self.variables["apellido"].get().strip()
        estado = self.variables["estado"].get().strip().upper()
        if not cedula or not nombre or not apellido or not estado:
            raise ValueError("Complete la cédula, el nombre, el apellido y el estado.")
        vulnerabilidad_texto = self.variables["vulnerabilidad"].get()
        vulnerabilidad = self.vulnerabilidades.get(vulnerabilidad_texto) if vulnerabilidad_texto else None
        fecha_texto = self.variables["fecha_nacimiento"].get().strip()
        try:
            fecha_nacimiento = date.fromisoformat(fecha_texto)
        except ValueError as error:
            raise ValueError("Ingrese la fecha de nacimiento con formato AAAA-MM-DD.") from error
        if fecha_nacimiento > date.today():
            raise ValueError("La fecha de nacimiento no puede ser futura.")
        return [self.casos[caso_texto], vulnerabilidad, cedula, nombre, apellido,
                self.variables["direccion"].get().strip() or None,
                fecha_nacimiento, estado]

    def nuevo(self):
        self.id_seleccionado = None
        for clave in self.variables:
            self.variables[clave].set("ACTIVO" if clave == "estado" else "")
        self.tabla.selection_remove(*self.tabla.selection())
        self.mensaje.config(text="Complete los datos para registrar un beneficiario.")

    def guardar(self):
        try:
            identificador = guardar_beneficiario(self.obtener_datos())
            messagebox.showinfo("Beneficiario registrado", f"Se registró el beneficiario {int(identificador)}.")
            self.nuevo()
            self.cargar_beneficiarios()
        except ValueError as error:
            messagebox.showwarning("Revise los datos", str(error))
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("No se pudo guardar", str(error))

    def actualizar(self):
        if self.id_seleccionado is None:
            messagebox.showwarning("Seleccione un registro", "Seleccione un beneficiario de la lista.")
            return
        try:
            guardar_beneficiario(self.obtener_datos(), self.id_seleccionado)
            messagebox.showinfo("Beneficiario actualizado", "Los cambios se guardaron correctamente.")
            self.cargar_beneficiarios()
        except ValueError as error:
            messagebox.showwarning("Revise los datos", str(error))
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("No se pudo actualizar", str(error))

    def eliminar(self):
        if self.id_seleccionado is None:
            messagebox.showwarning("Seleccione un registro", "Seleccione un beneficiario de la lista.")
            return
        if not messagebox.askyesno("Confirmar eliminación", f"¿Desea eliminar el beneficiario {self.id_seleccionado}?"):
            return
        try:
            eliminar_beneficiario(self.id_seleccionado)
            messagebox.showinfo("Beneficiario eliminado", "El registro se eliminó correctamente.")
            self.nuevo()
            self.cargar_beneficiarios()
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("No se pudo eliminar", str(error))


if __name__ == "__main__":
    ventana = tk.Tk()
    app = VentanaBeneficiarios(ventana)
    ventana.mainloop()
