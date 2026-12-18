"""Administración de usuarios de aplicación, vulnerabilidades y auditoría.
Grupo 10: Britany Mercedes Campos Aguilar
Este módulo permite a los roles autorizados de Oracle:
- Administrar los usuarios de la aplicación SC504.
- Administrar las vulnerabilidades que se asignan a los beneficiarios.
- Consultar los movimientos de auditoría que se generan al registrar, actualizar o eliminar entregas
en la base de datos Oracle.
El sistema utiliza procedimientos almacenados de Oracle para realizar las operaciones.
El esquema de Oracle que contiene los procedimientos es PROY_SC504."""

import tkinter as tk
from tkinter import messagebox, ttk

from controles_interfaz import agregar_busqueda, agregar_boton_atras

import oracledb

from conexion_oracle import abrir_conexion

ESQUEMA = "PROY_SC504"


def listar(nombre):
    """Llama a un procedimiento Oracle que devuelve un cursor."""
    with abrir_conexion() as conexion:
        with conexion.cursor() as cursor:
            salida = cursor.var(oracledb.CURSOR)
            cursor.callproc(f"{ESQUEMA}.{nombre}", [salida])
            resultado = salida.getvalue()
            try:
                return resultado.fetchall()
            finally:
                resultado.close()


def insertar(nombre, datos):
    """Inserta un registro y devuelve el identificador generado."""
    with abrir_conexion() as conexion:
        try:
            with conexion.cursor() as cursor:
                salida = cursor.var(oracledb.NUMBER)
                cursor.callproc(f"{ESQUEMA}.{nombre}", [*datos, salida])
                identificador = salida.getvalue()
            conexion.commit()
            return identificador
        except Exception:
            conexion.rollback()
            raise


def cambiar(nombre, datos):
    """Actualiza o elimina datos por medio de un procedimiento Oracle."""
    with abrir_conexion() as conexion:
        try:
            with conexion.cursor() as cursor:
                cursor.callproc(f"{ESQUEMA}.{nombre}", datos)
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise


class AplicacionUsuariosAuditoria:
    def __init__(
        self,
        ventana,
        mostrar_usuarios=True,
        mostrar_vulnerabilidades=True,
        mostrar_auditoria=True,
        puede_modificar_usuarios=True,
        puede_insertar_vulnerabilidades=True,
        puede_modificar_vulnerabilidades=True,
    ):
        """Prepara las secciones que el rol activo puede consultar."""

        self.ventana = ventana
        self.mostrar_usuarios = mostrar_usuarios
        self.mostrar_vulnerabilidades = mostrar_vulnerabilidades
        self.mostrar_auditoria = mostrar_auditoria
        self.puede_modificar_usuarios = puede_modificar_usuarios
        self.puede_insertar_vulnerabilidades = puede_insertar_vulnerabilidades
        # CBI puede insertar vulnerabilidades, pero no actualizarlas ni borrarlas.
        self.puede_modificar_vulnerabilidades = puede_modificar_vulnerabilidades

        self.ventana.title("SC504 - Usuarios, vulnerabilidades y auditoría")
        self.ventana.geometry("1080x650")
        self.ventana.minsize(900, 540)

        # Conserva los identificadores de los registros seleccionados.
        self.id_usuario = None
        self.id_vulnerabilidad = None

        # Variables vinculadas con los campos de los formularios.
        self.usuario_vars = {
            "nombre": tk.StringVar(),
            "rol": tk.StringVar(),
            "estado": tk.StringVar(value="ACTIVO")
        }
        self.vulnerabilidad_vars = {
            "tipo": tk.StringVar(),
            "descripcion": tk.StringVar()
        }

        # Crea solo las pestañas autorizadas para el perfil.
        self.crear_componentes()

        # Evita llamar procedimientos de secciones que el rol no puede consultar.
        if self.mostrar_usuarios:
            self.cargar_usuarios()
        if self.mostrar_vulnerabilidades:
            self.cargar_vulnerabilidades()
        if self.mostrar_auditoria:
            self.cargar_auditoria()

    def crear_componentes(self):
        """Construye las pestañas y los controles autorizados."""

        marco = ttk.Frame(self.ventana, padding=14)
        marco.pack(fill="both", expand=True)
        ttk.Label(
            marco,
            text="Administración de catálogos y auditoría",
            font=("Arial", 16, "bold")
        ).pack(anchor="w", pady=(0, 10))

        # Cierra este módulo y deja visible el menú principal.
        agregar_boton_atras(marco, self.ventana)

        self.pestanas = ttk.Notebook(marco)
        self.pestanas.pack(fill="both", expand=True)

        # Crea y carga la pestaña de usuarios únicamente si está autorizada.
        if self.mostrar_usuarios:
            self.pagina_usuarios = ttk.Frame(self.pestanas, padding=12)
            self.pestanas.add(
                self.pagina_usuarios,
                text="Usuarios de la aplicación"
            )
            self.crear_usuarios()

        # CBI entra únicamente a esta sección de la aplicación.
        if self.mostrar_vulnerabilidades:
            self.pagina_vulnerabilidades = ttk.Frame(
                self.pestanas,
                padding=12
            )
            self.pestanas.add(
                self.pagina_vulnerabilidades,
                text="Vulnerabilidades"
            )
            self.crear_vulnerabilidades()

        # Los perfiles de auditoría solo ven la pestaña de auditoría.
        if self.mostrar_auditoria:
            self.pagina_auditoria = ttk.Frame(self.pestanas, padding=12)
            self.pestanas.add(self.pagina_auditoria, text="Auditoría")
            self.crear_auditoria()

    def crear_usuarios(self):
        formulario = ttk.LabelFrame(self.pagina_usuarios, text="Datos del usuario", padding=10)
        formulario.pack(fill="x", pady=(0, 10))
        campos = [("Nombre:", "nombre"), ("Rol del sistema:", "rol"), ("Estado:", "estado")]
        for fila, (etiqueta, clave) in enumerate(campos):
            ttk.Label(formulario, text=etiqueta).grid(row=fila, column=0, sticky="w", padx=5, pady=4)
            ttk.Entry(
                formulario,
                textvariable=self.usuario_vars[clave],
                width=55,
                state="normal" if self.puede_modificar_usuarios else "readonly"
            ).grid(row=fila, column=1, sticky="ew", padx=5, pady=4)
        formulario.columnconfigure(1, weight=1)
        botones = ttk.Frame(self.pagina_usuarios)
        botones.pack(fill="x", pady=(0, 10))
        # Los perfiles de consulta solo pueden recargar y revisar la lista.
        if self.puede_modificar_usuarios:
            ttk.Button(botones, text="Nuevo", command=self.nuevo_usuario).pack(side="left", padx=4)
            ttk.Button(botones, text="Guardar usuario", command=self.guardar_usuario).pack(side="left", padx=4)
            ttk.Button(botones, text="Actualizar", command=self.actualizar_usuario).pack(side="left", padx=4)
            ttk.Button(botones, text="Eliminar", command=self.eliminar_usuario).pack(side="left", padx=4)
        ttk.Button(botones, text="Recargar", command=self.cargar_usuarios).pack(side="right", padx=4)
        self.tabla_usuarios = self.crear_tabla(
            self.pagina_usuarios, "Usuarios registrados", ("id", "nombre", "rol", "estado"),
            ("ID", "NOMBRE", "ROL DEL SISTEMA", "ESTADO"), (70, 300, 250, 120)
        )
        self.tabla_usuarios.bind("<<TreeviewSelect>>", self.seleccionar_usuario)
        self.mensaje_usuarios = ttk.Label(self.pagina_usuarios, text="Estos son los usuarios registrados en la tabla USUARIO.")
        self.mensaje_usuarios.pack(anchor="w", pady=(7, 0))

    def crear_vulnerabilidades(self):
        formulario = ttk.LabelFrame(self.pagina_vulnerabilidades, text="Datos de la vulnerabilidad", padding=10)
        formulario.pack(fill="x", pady=(0, 10))
        ttk.Label(formulario, text="Tipo:").grid(row=0, column=0, sticky="w", padx=5, pady=4)
        ttk.Entry(
            formulario,
            textvariable=self.vulnerabilidad_vars["tipo"],
            width=55,
            state="normal" if self.puede_insertar_vulnerabilidades else "readonly"
        ).grid(row=0, column=1, sticky="ew", padx=5, pady=4)
        ttk.Label(formulario, text="Descripción:").grid(row=1, column=0, sticky="w", padx=5, pady=4)
        ttk.Entry(
            formulario,
            textvariable=self.vulnerabilidad_vars["descripcion"],
            width=70,
            state="normal" if self.puede_insertar_vulnerabilidades else "readonly"
        ).grid(row=1, column=1, sticky="ew", padx=5, pady=4)
        formulario.columnconfigure(1, weight=1)
        botones = ttk.Frame(self.pagina_vulnerabilidades)
        botones.pack(fill="x", pady=(0, 10))

        # Solo los roles con permiso INSERT pueden crear categorías.
        if self.puede_insertar_vulnerabilidades:
            ttk.Button(
                botones,
                text="Nueva",
                command=self.nueva_vulnerabilidad
            ).pack(side="left", padx=4)
            ttk.Button(
                botones,
                text="Guardar",
                command=self.guardar_vulnerabilidad
            ).pack(side="left", padx=4)

        # Actualizar y eliminar se muestran solo si el rol puede modificarlas.
        if self.puede_modificar_vulnerabilidades:
            ttk.Button(
                botones,
                text="Actualizar",
                command=self.actualizar_vulnerabilidad
            ).pack(side="left", padx=4)
            ttk.Button(
                botones,
                text="Eliminar",
                command=self.eliminar_vulnerabilidad
            ).pack(side="left", padx=4)

        ttk.Button(
            botones,
            text="Recargar",
            command=self.cargar_vulnerabilidades
        ).pack(side="right", padx=4)
        self.tabla_vulnerabilidades = self.crear_tabla(
            self.pagina_vulnerabilidades, "Vulnerabilidades registradas",
            ("id", "tipo", "descripcion"), ("ID", "TIPO", "DESCRIPCIÓN"), (70, 250, 650)
        )
        self.tabla_vulnerabilidades.bind("<<TreeviewSelect>>", self.seleccionar_vulnerabilidad)
        self.mensaje_vulnerabilidades = ttk.Label(self.pagina_vulnerabilidades, text="Las categorías asociadas a beneficiarios no se pueden eliminar.")
        self.mensaje_vulnerabilidades.pack(anchor="w", pady=(7, 0))

    def crear_auditoria(self):
        barra_botones = ttk.Frame(self.pagina_auditoria)
        barra_botones.pack(fill="x", pady=(0, 8))
        ttk.Label(barra_botones, text="Los movimientos se generan automáticamente al registrar, actualizar o eliminar entregas.").pack(side="left")
        ttk.Button(barra_botones, text="Recargar auditoría", command=self.cargar_auditoria).pack(side="right", padx=4)
        columnas = ("id", "id_usuario", "usuario", "caso", "registro", "accion", "fecha", "descripcion", "tipo")
        encabezados = ("ID AUDITORÍA", "ID USER", "USUARIO", "CASO", "ID REGISTRO", "ACCIÓN", "FECHA", "DESCRIPCIÓN", "TIPO")
        anchos = (90, 65, 145, 60, 85, 105, 130, 280, 140)
        # Muestra el resultado de la carga encima de la tabla para que no quede
        # desplazado fuera de la ventana cuando la lista ocupa el espacio restante.
        self.mensaje_auditoria = ttk.Label(self.pagina_auditoria, text="")
        self.mensaje_auditoria.pack(anchor="w", pady=(0, 6))
        self.tabla_auditoria = self.crear_tabla(
            self.pagina_auditoria, "Movimientos de auditoría", columnas, encabezados, anchos
        )

    @staticmethod
    def crear_tabla(padre, titulo, columnas, encabezados, anchos):
        """Construye una lista visible con búsqueda y barras de desplazamiento."""
        marco = ttk.LabelFrame(padre, text=titulo, padding=8)
        marco.pack(fill="both", expand=True)

        # Separa los controles de búsqueda del espacio reservado a la lista.
        zona_tabla = ttk.Frame(marco)
        tabla = ttk.Treeview(
            zona_tabla,
            columns=columnas,
            show="headings",
            height=12
        )
        agregar_busqueda(marco, tabla)
        zona_tabla.pack(fill="both", expand=True)

        for columna, encabezado, ancho in zip(columnas, encabezados, anchos):
            tabla.heading(columna, text=encabezado)
            tabla.column(
                columna,
                width=ancho,
                anchor="center" if columna in {"id", "id_usuario", "caso", "registro"} else "w"
            )

        # Las barras y la lista se acomodan con pack dentro de la zona de tabla.
        # Se empacan primero las barras para reservar su espacio visible.
        vertical = ttk.Scrollbar(zona_tabla, orient="vertical", command=tabla.yview)
        horizontal = ttk.Scrollbar(zona_tabla, orient="horizontal", command=tabla.xview)
        tabla.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        vertical.pack(side="right", fill="y")
        horizontal.pack(side="bottom", fill="x")
        tabla.pack(side="left", fill="both", expand=True)
        return tabla

    def cargar_usuarios(self):
        try:
            filas = listar("SP_USUARIO_LISTAR")
            self.vaciar(self.tabla_usuarios)
            for fila in filas:
                self.tabla_usuarios.insert("", "end", values=fila)
            self.mensaje_usuarios.config(text=f"Se cargaron {len(filas)} usuarios.")
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("Error al consultar usuarios", str(error))

    def seleccionar_usuario(self, _evento=None):
        seleccion = self.tabla_usuarios.selection()
        if not seleccion:
            return
        fila = self.tabla_usuarios.item(seleccion[0], "values")
        self.id_usuario = int(fila[0])
        for clave, valor in zip(self.usuario_vars, fila[1:]):
            self.usuario_vars[clave].set(valor)
        self.mensaje_usuarios.config(text=f"Usuario {self.id_usuario} seleccionado.")

    def nuevo_usuario(self):
        self.id_usuario = None
        for clave in self.usuario_vars:
            self.usuario_vars[clave].set("ACTIVO" if clave == "estado" else "")
        self.tabla_usuarios.selection_remove(*self.tabla_usuarios.selection())
        self.mensaje_usuarios.config(text="Complete los datos para registrar un usuario.")

    def datos_usuario(self):
        datos = [self.usuario_vars["nombre"].get().strip(), self.usuario_vars["rol"].get().strip(), self.usuario_vars["estado"].get().strip().upper()]
        if not all(datos):
            raise ValueError("Complete el nombre, el rol y el estado.")
        return datos

    def guardar_usuario(self):
        try:
            id_usuario = insertar("SP_USUARIO_INSERTAR", self.datos_usuario())
            messagebox.showinfo("Usuario registrado", f"Se registró el usuario {int(id_usuario)}.")
            self.nuevo_usuario()
            self.cargar_usuarios()
        except ValueError as error:
            messagebox.showwarning("Revise los datos", str(error))
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("No se pudo guardar", str(error))

    def actualizar_usuario(self):
        if self.id_usuario is None:
            messagebox.showwarning("Seleccione un usuario", "Seleccione un usuario de la lista.")
            return
        try:
            cambiar("SP_USUARIO_ACTUALIZAR", [self.id_usuario, *self.datos_usuario()])
            messagebox.showinfo("Usuario actualizado", "Los cambios se guardaron correctamente.")
            self.cargar_usuarios()
        except ValueError as error:
            messagebox.showwarning("Revise los datos", str(error))
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("No se pudo actualizar", str(error))

    def eliminar_usuario(self):
        if self.id_usuario is None:
            messagebox.showwarning("Seleccione un usuario", "Seleccione un usuario de la lista.")
            return
        if not messagebox.askyesno("Confirmar eliminación", f"¿Desea eliminar el usuario {self.id_usuario}?"):
            return
        try:
            cambiar("SP_USUARIO_ELIMINAR", [self.id_usuario])
            messagebox.showinfo("Usuario eliminado", "El usuario se eliminó correctamente.")
            self.nuevo_usuario()
            self.cargar_usuarios()
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("No se pudo eliminar", str(error))

    def cargar_vulnerabilidades(self):
        try:
            filas = listar("SP_VULNERABILIDAD_LISTAR")
            self.vaciar(self.tabla_vulnerabilidades)
            for fila in filas:
                self.tabla_vulnerabilidades.insert("", "end", values=(fila[0], fila[1], fila[2] or ""))
            self.mensaje_vulnerabilidades.config(text=f"Se cargaron {len(filas)} categorías.")
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("Error al consultar vulnerabilidades", str(error))

    def seleccionar_vulnerabilidad(self, _evento=None):
        seleccion = self.tabla_vulnerabilidades.selection()
        if not seleccion:
            return
        fila = self.tabla_vulnerabilidades.item(seleccion[0], "values")
        self.id_vulnerabilidad = int(fila[0])
        self.vulnerabilidad_vars["tipo"].set(fila[1])
        self.vulnerabilidad_vars["descripcion"].set(fila[2])
        self.mensaje_vulnerabilidades.config(text=f"Categoría {self.id_vulnerabilidad} seleccionada.")

    def nueva_vulnerabilidad(self):
        self.id_vulnerabilidad = None
        for variable in self.vulnerabilidad_vars.values():
            variable.set("")
        self.tabla_vulnerabilidades.selection_remove(*self.tabla_vulnerabilidades.selection())
        self.mensaje_vulnerabilidades.config(text="Complete los datos para registrar una categoría.")

    def datos_vulnerabilidad(self):
        tipo = self.vulnerabilidad_vars["tipo"].get().strip()
        descripcion = self.vulnerabilidad_vars["descripcion"].get().strip() or None
        if not tipo:
            raise ValueError("Escriba el tipo de vulnerabilidad.")
        return [tipo, descripcion]

    def guardar_vulnerabilidad(self):
        try:
            id_vulnerabilidad = insertar("SP_VULNERABILIDAD_INSERTAR", self.datos_vulnerabilidad())
            messagebox.showinfo("Categoría registrada", f"Se registró la categoría {int(id_vulnerabilidad)}.")
            self.nueva_vulnerabilidad()
            self.cargar_vulnerabilidades()
        except ValueError as error:
            messagebox.showwarning("Revise los datos", str(error))
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("No se pudo guardar", str(error))

    def actualizar_vulnerabilidad(self):
        if self.id_vulnerabilidad is None:
            messagebox.showwarning("Seleccione una categoría", "Seleccione una categoría de la lista.")
            return
        try:
            cambiar("SP_VULNERABILIDAD_ACTUALIZAR", [self.id_vulnerabilidad, *self.datos_vulnerabilidad()])
            messagebox.showinfo("Categoría actualizada", "Los cambios se guardaron correctamente.")
            self.cargar_vulnerabilidades()
        except ValueError as error:
            messagebox.showwarning("Revise los datos", str(error))
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("No se pudo actualizar", str(error))

    def eliminar_vulnerabilidad(self):
        if self.id_vulnerabilidad is None:
            messagebox.showwarning("Seleccione una categoría", "Seleccione una categoría de la lista.")
            return
        if not messagebox.askyesno("Confirmar eliminación", f"¿Desea eliminar la categoría {self.id_vulnerabilidad}?"):
            return
        try:
            cambiar("SP_VULNERABILIDAD_ELIMINAR", [self.id_vulnerabilidad])
            messagebox.showinfo("Categoría eliminada", "La categoría se eliminó correctamente.")
            self.nueva_vulnerabilidad()
            self.cargar_vulnerabilidades()
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("No se pudo eliminar", str(error))

    def cargar_auditoria(self):
        try:
            filas = listar("SP_AUDITORIA_LISTAR")
            self.vaciar(self.tabla_auditoria)
            for fila in filas:
                fecha = fila[6].strftime("%d/%m/%Y %H:%M:%S") if fila[6] else ""
                valores = (fila[0], fila[1], fila[2], fila[3] or "", fila[4] or "", fila[5], fecha, fila[7] or "", fila[8])
                self.tabla_auditoria.insert("", "end", values=valores)
            self.mensaje_auditoria.config(text=f"Se cargaron {len(filas)} movimientos desde Oracle.")
        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("Error al consultar auditoría", str(error))

    @staticmethod
    def vaciar(tabla):
        for elemento in tabla.get_children():
            tabla.delete(elemento)


if __name__ == "__main__":
    ventana = tk.Tk()
    aplicacion = AplicacionUsuariosAuditoria(ventana)
    ventana.mainloop()
