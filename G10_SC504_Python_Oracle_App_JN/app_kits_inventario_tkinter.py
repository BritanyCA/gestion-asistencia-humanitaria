"""
Ventana gráfica para administrar kits de ayuda y sus existencias.
Grupo 10: Britany Mercedes Campos Aguilar

"""

# tkinter permite crear la ventana y los controles gráficos.
import tkinter as tk

# messagebox muestra avisos y confirmaciones.
# ttk ofrece controles con un estilo visual más uniforme.
from tkinter import messagebox, ttk

from controles_interfaz import agregar_busqueda, agregar_boton_atras

# oracledb permite reconocer los errores enviados por Oracle.
import oracledb

# abrir_conexion utiliza la cuenta Oracle que inició sesión.
from conexion_oracle import abrir_conexion


# Indica el esquema propietario de las tablas y procedimientos del proyecto.
ESQUEMA = "PROY_SC504"


def llamar_lista(nombre):
    """Ejecuta un procedimiento Oracle que devuelve varias filas."""

    # Abre una conexión y la cierra al terminar este bloque.
    with abrir_conexion() as conexion:
        with conexion.cursor() as cursor:
            # Prepara una variable de salida para recibir el cursor de Oracle.
            salida = cursor.var(oracledb.CURSOR)

            # Ejecuta el procedimiento indicado y recibe el cursor.
            cursor.callproc(f"{ESQUEMA}.{nombre}", [salida])
            resultado = salida.getvalue()

            try:
                # Devuelve todas las filas recibidas.
                return resultado.fetchall()
            finally:
                # Cierra el cursor de salida, aunque ocurra un error.
                resultado.close()


def ejecutar_con_out(nombre, parametros, tipo_out=oracledb.NUMBER):
    """Ejecuta un procedimiento de inserción y devuelve el ID generado."""

    # Abre una conexión para realizar el registro.
    with abrir_conexion() as conexion:
        try:
            with conexion.cursor() as cursor:
                # Crea el parámetro de salida que recibirá el ID nuevo.
                salida = cursor.var(tipo_out)

                # Agrega el parámetro de salida al final de los datos.
                cursor.callproc(
                    f"{ESQUEMA}.{nombre}",
                    [*parametros, salida]
                )

                # Guarda el identificador que Oracle devolvió.
                identificador = salida.getvalue()

            # Confirma la transacción cuando la inserción termina bien.
            conexion.commit()
            return identificador

        except Exception:
            # Revierte la transacción si ocurre un error.
            conexion.rollback()
            raise


def ejecutar_cambio(nombre, parametros):
    """Ejecuta una actualización o eliminación y confirma el cambio."""

    # Abre una conexión para realizar el cambio solicitado.
    with abrir_conexion() as conexion:
        try:
            with conexion.cursor() as cursor:
                # Ejecuta el procedimiento con los parámetros recibidos.
                cursor.callproc(f"{ESQUEMA}.{nombre}", parametros)

            # Confirma la transacción si Oracle no reportó errores.
            conexion.commit()

        except Exception:
            # Revierte el cambio si la operación no termina correctamente.
            conexion.rollback()
            raise


class AplicacionKitsInventario:
    """Construye la ventana de kits y, si corresponde, la de inventario."""

    def __init__(
        self,
        ventana,
        mostrar_inventario=True,
        puede_insertar_kits=True,
        puede_modificar_kits=True,
        puede_insertar_inventario=True,
        puede_modificar_inventario=True
    ):
        """Configura la ventana según los permisos del rol conectado."""

        # Guarda la ventana que recibió desde la aplicación principal.
        self.ventana = ventana

        # Guarda qué secciones y acciones autorizó la aplicación principal.
        self.mostrar_inventario = mostrar_inventario
        self.puede_insertar_kits = puede_insertar_kits
        self.puede_modificar_kits = puede_modificar_kits
        self.puede_insertar_inventario = puede_insertar_inventario
        self.puede_modificar_inventario = puede_modificar_inventario

        # Define el título, tamaño inicial y tamaño mínimo de la ventana.
        self.ventana.title("SC504 - Kits e inventario")
        self.ventana.geometry("970x620")
        self.ventana.minsize(820, 520)

        # Guarda los identificadores seleccionados en las tablas.
        self.id_kit_seleccionado = None
        self.id_inventario_seleccionado = None

        # Relaciona el texto de cada kit con su identificador.
        self.kits = {}

        # Variables que almacenan los datos escritos para un kit.
        self.vars_kit = {
            "nombre": tk.StringVar(),
            "tipo": tk.StringVar(),
            "descripcion": tk.StringVar(),
            "estado": tk.StringVar(value="ACTIVO"),
        }

        # Variables usadas por la pestaña de inventario.
        self.vars_inventario = {
            "kit": tk.StringVar(),
            "cantidad": tk.StringVar(value="0"),
        }

        # Crea las pestañas disponibles para el perfil.
        self.crear_componentes()

        # Todos los perfiles que abren esta ventana pueden consultar los kits.
        self.cargar_kits()

        # Solo consulta inventario cuando esa pestaña está disponible.
        if self.mostrar_inventario:
            self.cargar_inventario()

    def crear_componentes(self):
        """Crea el marco principal y las pestañas permitidas."""

        # Agrupa los controles y permite que ocupen la ventana.
        marco = ttk.Frame(self.ventana, padding=14)
        marco.pack(fill="both", expand=True)

        # Muestra el título del módulo.
        ttk.Label(
            marco,
            text="Administración de kits e inventario",
            font=("Arial", 16, "bold")
        ).pack(anchor="w", pady=(0, 10))

        # Regresa al menú principal sin finalizar la aplicación.
        agregar_boton_atras(marco, self.ventana)

        # Crea el contenedor de pestañas.
        self.pestanas = ttk.Notebook(marco)
        self.pestanas.pack(fill="both", expand=True)

        # La pestaña de kits se crea para los perfiles que usan este módulo.
        pagina_kits = ttk.Frame(self.pestanas, padding=12)
        self.pestanas.add(pagina_kits, text="Kits de ayuda")
        self.crear_pagina_kits(pagina_kits)

        # Inventario se agrega únicamente cuando el perfil tiene ese acceso.
        if self.mostrar_inventario:
            pagina_inventario = ttk.Frame(self.pestanas, padding=12)
            self.pestanas.add(pagina_inventario, text="Inventario")
            self.crear_pagina_inventario(pagina_inventario)

    def crear_pagina_kits(self, pagina):
        """Crea el formulario, los botones y la tabla de kits."""

        # Agrupa los campos donde se escriben los datos del kit.
        formulario = ttk.LabelFrame(
            pagina,
            text="Datos del kit",
            padding=10
        )
        formulario.pack(fill="x", pady=(0, 10))

        # Relaciona las etiquetas visibles con las variables del formulario.
        campos = [
            ("Nombre del kit:", "nombre"),
            ("Tipo:", "tipo"),
            ("Descripción:", "descripcion"),
            ("Estado:", "estado"),
        ]

        # Coloca cada etiqueta y su campo en una fila.
        for fila, (etiqueta, clave) in enumerate(campos):
            ttk.Label(
                formulario,
                text=etiqueta
            ).grid(row=fila, column=0, sticky="w", padx=5, pady=4)

            ttk.Entry(
                formulario,
                textvariable=self.vars_kit[clave],
                width=65,
                state=(
                    "normal"
                    if self.puede_insertar_kits or self.puede_modificar_kits
                    else "readonly"
                )
            ).grid(row=fila, column=1, sticky="ew", padx=5, pady=4)

        # Permite que los campos se amplíen con la ventana.
        formulario.columnconfigure(1, weight=1)

        # Agrupa los botones relacionados con el catálogo de kits.
        botones = ttk.Frame(pagina)
        botones.pack(fill="x", pady=(0, 10))

        # Solo los roles con permiso de inserción pueden crear kits.
        if self.puede_insertar_kits:
            ttk.Button(
                botones,
                text="Nuevo",
                command=self.nuevo_kit
            ).pack(side="left", padx=4)
            ttk.Button(
                botones,
                text="Guardar kit",
                command=self.guardar_kit
            ).pack(side="left", padx=4)

        # Actualizar y eliminar solo aparecen para los roles autorizados.
        if self.puede_modificar_kits:
            ttk.Button(
                botones,
                text="Actualizar",
                command=self.actualizar_kit
            ).pack(side="left", padx=4)
            ttk.Button(
                botones,
                text="Eliminar",
                command=self.eliminar_kit
            ).pack(side="left", padx=4)

        # Permite recargar el catálogo a todos los perfiles que ven esta pestaña.
        ttk.Button(
            botones,
            text="Recargar",
            command=self.recargar_todo
        ).pack(side="right", padx=4)

        # Agrupa la tabla que muestra los kits registrados.
        marco_tabla = ttk.LabelFrame(
            pagina,
            text="Kits registrados",
            padding=8
        )
        marco_tabla.pack(fill="both", expand=True)

        # Define las columnas de la tabla.
        columnas = ("id", "nombre", "tipo", "descripcion", "estado")

        # Crea la tabla para mostrar los registros.
        self.tabla_kits = ttk.Treeview(
            marco_tabla,
            columns=columnas,
            show="headings"
        )

        # Define los títulos y anchos de las columnas.
        titulos = ("ID", "NOMBRE", "TIPO", "DESCRIPCIÓN", "ESTADO")
        anchos = (55, 190, 130, 350, 90)

        for columna, titulo, ancho in zip(columnas, titulos, anchos):
            self.tabla_kits.heading(columna, text=titulo)
            self.tabla_kits.column(
                columna,
                width=ancho,
                anchor="center" if columna == "id" else "w"
            )

        # Agrega una búsqueda por cualquier dato visible del kit.
        agregar_busqueda(marco_tabla, self.tabla_kits)

        # Muestra la tabla y permite seleccionar una fila.
        self.tabla_kits.pack(fill="both", expand=True)
        self.tabla_kits.bind(
            "<<TreeviewSelect>>",
            self.seleccionar_kit
        )

        # Informa una regla del catálogo de kits.
        self.mensaje_kits = ttk.Label(
            pagina,
            text="Los kits utilizados en entregas no se pueden eliminar."
        )
        self.mensaje_kits.pack(anchor="w", pady=(7, 0))

    def crear_pagina_inventario(self, pagina):
        """Crea el formulario, los botones y la tabla de inventario."""

        # Agrupa los campos para registrar las existencias de un kit.
        formulario = ttk.LabelFrame(
            pagina,
            text="Existencias del kit",
            padding=10
        )
        formulario.pack(fill="x", pady=(0, 10))

        # Muestra el campo para seleccionar el kit relacionado.
        ttk.Label(
            formulario,
            text="Kit:"
        ).grid(row=0, column=0, sticky="w", padx=5, pady=5)

        self.combo_kit = ttk.Combobox(
            formulario,
            textvariable=self.vars_inventario["kit"],
            state=(
                "readonly"
                if self.puede_insertar_inventario or self.puede_modificar_inventario
                else "disabled"
            ),
            width=55
        )
        self.combo_kit.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=5,
            pady=5
        )

        # Muestra el campo para escribir las existencias disponibles.
        ttk.Label(
            formulario,
            text="Cantidad disponible:"
        ).grid(row=1, column=0, sticky="w", padx=5, pady=5)

        ttk.Entry(
            formulario,
            textvariable=self.vars_inventario["cantidad"],
            width=18,
            state=(
                "normal"
                if self.puede_insertar_inventario or self.puede_modificar_inventario
                else "readonly"
            )
        ).grid(row=1, column=1, sticky="w", padx=5, pady=5)

        # Permite que el selector de kits se amplíe con la ventana.
        formulario.columnconfigure(1, weight=1)

        # Agrupa los botones para administrar el inventario.
        botones = ttk.Frame(pagina)
        botones.pack(fill="x", pady=(0, 10))

        # Solo los roles con permiso de inserción pueden registrar existencias.
        if self.puede_insertar_inventario:
            ttk.Button(
                botones,
                text="Nuevo registro",
                command=self.nuevo_inventario
            ).pack(side="left", padx=4)
            ttk.Button(
                botones,
                text="Guardar existencias",
                command=self.guardar_inventario
            ).pack(side="left", padx=4)

        # Los botones de cambio solo aparecen para roles con permiso de modificación.
        if self.puede_modificar_inventario:
            ttk.Button(
                botones,
                text="Actualizar",
                command=self.actualizar_inventario
            ).pack(side="left", padx=4)
            ttk.Button(
                botones,
                text="Eliminar",
                command=self.eliminar_inventario
            ).pack(side="left", padx=4)

        # Todos los perfiles que ven esta pestaña pueden actualizar la consulta.
        ttk.Button(
            botones,
            text="Recargar",
            command=self.recargar_todo
        ).pack(side="right", padx=4)

        # Agrupa la tabla con los registros de inventario.
        marco_tabla = ttk.LabelFrame(
            pagina,
            text="Inventario registrado",
            padding=8
        )
        marco_tabla.pack(fill="both", expand=True)

        # Define las columnas de la tabla de inventario.
        columnas = (
            "id",
            "id_kit",
            "kit",
            "cantidad",
            "fecha",
            "estado",
        )

        # Crea la tabla para mostrar las existencias.
        self.tabla_inventario = ttk.Treeview(
            marco_tabla,
            columns=columnas,
            show="headings"
        )

        # Define los títulos y anchos de las columnas.
        titulos = (
            "ID INVENTARIO",
            "ID KIT",
            "KIT",
            "CANTIDAD",
            "ÚLTIMA ACTUALIZACIÓN",
            "ESTADO",
        )
        anchos = (105, 70, 210, 90, 180, 110)

        for columna, titulo, ancho in zip(columnas, titulos, anchos):
            self.tabla_inventario.heading(columna, text=titulo)
            self.tabla_inventario.column(
                columna,
                width=ancho,
                anchor="center"
            )

        # Agrega una búsqueda por kit, cantidad, estado u otro dato visible.
        agregar_busqueda(marco_tabla, self.tabla_inventario)

        # Muestra la tabla y permite seleccionar una fila.
        self.tabla_inventario.pack(fill="both", expand=True)
        self.tabla_inventario.bind(
            "<<TreeviewSelect>>",
            self.seleccionar_inventario
        )

        # Informa una regla del inventario.
        self.mensaje_inventario = ttk.Label(
            pagina,
            text="Cada kit puede tener un solo registro de inventario."
        )
        self.mensaje_inventario.pack(anchor="w", pady=(7, 0))

    def cargar_kits(self):
        """Consulta los kits en Oracle y actualiza la tabla."""

        try:
            # Ejecuta el procedimiento de consulta de kits.
            filas = llamar_lista("SP_KIT_AYUDA_LISTAR")

            # Limpia la tabla antes de agregar los datos actualizados.
            for elemento in self.tabla_kits.get_children():
                self.tabla_kits.delete(elemento)

            # Limpia el diccionario que relaciona nombres e identificadores.
            self.kits = {}

            # Agrega cada kit a la tabla y al diccionario.
            for fila in filas:
                identificador = int(fila[0])
                nombre = str(fila[1])

                self.tabla_kits.insert("", "end", values=fila)
                self.kits[f"{identificador} - {nombre}"] = identificador

            # El selector solo existe si la pestaña de inventario está visible.
            if self.mostrar_inventario:
                self.combo_kit["values"] = list(self.kits)

                # Limpia el selector si el kit guardado ya no está disponible.
                if self.vars_inventario["kit"].get() not in self.kits:
                    self.vars_inventario["kit"].set("")

            # Muestra cuántos kits se consultaron.
            self.mensaje_kits.config(
                text=f"Se cargaron {len(filas)} kits desde Oracle."
            )

        except (oracledb.Error, RuntimeError) as error:
            # Informa si Oracle no permite consultar los kits.
            messagebox.showerror("Error al consultar kits", str(error))

    def cargar_inventario(self):
        """Consulta en Oracle las existencias registradas."""

        # Evita intentar cargar datos si el perfil no tiene esta pestaña.
        if not self.mostrar_inventario:
            return

        try:
            # Ejecuta el procedimiento de consulta de inventario.
            filas = llamar_lista("SP_INVENTARIO_LISTAR")

            # Limpia la tabla antes de agregar los datos actualizados.
            for elemento in self.tabla_inventario.get_children():
                self.tabla_inventario.delete(elemento)

            # Agrega cada registro a la tabla y presenta la fecha legible.
            for fila in filas:
                fecha = (
                    fila[4].strftime("%d/%m/%Y %H:%M")
                    if fila[4]
                    else ""
                )

                self.tabla_inventario.insert(
                    "",
                    "end",
                    values=(
                        fila[0],
                        fila[1],
                        fila[2],
                        fila[3],
                        fecha,
                        fila[5],
                    )
                )

            # Muestra cuántos registros se consultaron.
            self.mensaje_inventario.config(
                text=f"Se cargaron {len(filas)} registros de inventario."
            )

        except (oracledb.Error, RuntimeError) as error:
            # Informa si Oracle no permite consultar el inventario.
            messagebox.showerror(
                "Error al consultar inventario",
                str(error)
            )

    def recargar_todo(self):
        """Actualiza las listas que están disponibles para el perfil."""

        # Recarga siempre el catálogo de kits.
        self.cargar_kits()

        # Recarga el inventario solo cuando se muestra esa pestaña.
        if self.mostrar_inventario:
            self.cargar_inventario()

    def obtener_kit(self):
        """Valida y devuelve los datos escritos para un kit."""

        # Lee y limpia los campos de texto.
        nombre = self.vars_kit["nombre"].get().strip()
        tipo = self.vars_kit["tipo"].get().strip()
        estado = self.vars_kit["estado"].get().strip().upper()
        descripcion = self.vars_kit["descripcion"].get().strip() or None

        # El nombre, el tipo y el estado son datos obligatorios.
        if not nombre or not tipo or not estado:
            raise ValueError("Complete el nombre, tipo y estado del kit.")

        # Devuelve los datos en el orden esperado por el procedimiento.
        return [nombre, tipo, descripcion, estado]

    def seleccionar_kit(self, _evento=None):
        """Carga en el formulario el kit seleccionado en la tabla."""

        # Obtiene la fila seleccionada.
        seleccion = self.tabla_kits.selection()
        if not seleccion:
            return

        fila = self.tabla_kits.item(seleccion[0], "values")

        # Guarda el identificador del kit seleccionado.
        self.id_kit_seleccionado = int(fila[0])

        # Coloca los valores de la fila en los campos del formulario.
        for clave, valor in zip(self.vars_kit, fila[1:]):
            self.vars_kit[clave].set(valor or "")

        # Informa cuál kit se seleccionó.
        self.mensaje_kits.config(
            text=f"Kit {self.id_kit_seleccionado} seleccionado."
        )

    def nuevo_kit(self):
        """Limpia el formulario para registrar un kit nuevo."""

        self.id_kit_seleccionado = None

        # Limpia cada campo y deja el estado inicial en ACTIVO.
        for clave in self.vars_kit:
            self.vars_kit[clave].set(
                "ACTIVO" if clave == "estado" else ""
            )

        # Quita la selección actual de la tabla.
        self.tabla_kits.selection_remove(
            *self.tabla_kits.selection()
        )

        self.mensaje_kits.config(
            text="Complete los datos para registrar un kit."
        )

    def guardar_kit(self):
        """Valida e inserta un kit nuevo en Oracle."""

        try:
            # Ejecuta el procedimiento de inserción y recibe el ID creado.
            identificador = ejecutar_con_out(
                "SP_KIT_AYUDA_INSERTAR",
                self.obtener_kit()
            )

            messagebox.showinfo(
                "Kit registrado",
                f"Se registró el kit {int(identificador)}."
            )

            # Limpia el formulario y actualiza las tablas visibles.
            self.nuevo_kit()
            self.recargar_todo()

        except ValueError as error:
            # Informa si falta algún dato del formulario.
            messagebox.showwarning("Revise los datos", str(error))

        except (oracledb.Error, RuntimeError) as error:
            # Informa si Oracle rechazó el registro.
            messagebox.showerror("No se pudo guardar el kit", str(error))

    def actualizar_kit(self):
        """Actualiza en Oracle el kit seleccionado."""

        # Solicita una selección antes de intentar actualizar.
        if self.id_kit_seleccionado is None:
            messagebox.showwarning(
                "Seleccione un kit",
                "Seleccione un kit de la lista para actualizarlo."
            )
            return

        try:
            # Envía el ID y los datos nuevos al procedimiento de actualización.
            ejecutar_cambio(
                "SP_KIT_AYUDA_ACTUALIZAR",
                [self.id_kit_seleccionado, *self.obtener_kit()]
            )

            messagebox.showinfo(
                "Kit actualizado",
                "Los cambios se guardaron correctamente."
            )

            # Actualiza las tablas para mostrar los datos recientes.
            self.recargar_todo()

        except ValueError as error:
            messagebox.showwarning("Revise los datos", str(error))

        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("No se pudo actualizar", str(error))

    def eliminar_kit(self):
        """Solicita confirmación y elimina el kit seleccionado."""

        # Solicita una selección antes de intentar eliminar.
        if self.id_kit_seleccionado is None:
            messagebox.showwarning(
                "Seleccione un kit",
                "Seleccione un kit de la lista para eliminarlo."
            )
            return

        # Confirma la eliminación antes de llamar a Oracle.
        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Desea eliminar el kit {self.id_kit_seleccionado}?"
        )
        if not confirmar:
            return

        try:
            # Ejecuta el procedimiento para eliminar el kit.
            ejecutar_cambio(
                "SP_KIT_AYUDA_ELIMINAR",
                [self.id_kit_seleccionado]
            )

            messagebox.showinfo(
                "Kit eliminado",
                "El kit se eliminó correctamente."
            )

            # Limpia la selección y recarga la información.
            self.nuevo_kit()
            self.recargar_todo()

        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("No se pudo eliminar", str(error))

    def obtener_inventario(self):
        """Valida y devuelve el ID del kit y la cantidad ingresada."""

        # Busca el ID del kit correspondiente a la opción seleccionada.
        id_kit = self.kits.get(self.vars_inventario["kit"].get())

        if id_kit is None:
            raise ValueError("Seleccione un kit.")

        # La cantidad debe ser un número entero.
        try:
            cantidad = int(
                self.vars_inventario["cantidad"].get().strip()
            )
        except ValueError as error:
            raise ValueError(
                "La cantidad debe ser un número entero igual o mayor que cero."
            ) from error

        # No se permite registrar una cantidad negativa.
        if cantidad < 0:
            raise ValueError(
                "La cantidad disponible no puede ser negativa."
            )

        return id_kit, cantidad

    def seleccionar_inventario(self, _evento=None):
        """Carga en el formulario el registro de inventario seleccionado."""

        # Obtiene la fila seleccionada en la tabla de inventario.
        seleccion = self.tabla_inventario.selection()
        if not seleccion:
            return

        valores = self.tabla_inventario.item(
            seleccion[0],
            "values"
        )

        # Guarda los identificadores del registro y del kit.
        self.id_inventario_seleccionado = int(valores[0])
        id_kit = int(valores[1])

        # Encuentra el texto del kit asociado al registro seleccionado.
        opcion = next(
            (
                texto
                for texto, identificador in self.kits.items()
                if identificador == id_kit
            ),
            ""
        )

        # Coloca los valores seleccionados en el formulario.
        self.vars_inventario["kit"].set(opcion)
        self.vars_inventario["cantidad"].set(str(valores[3]))

        self.mensaje_inventario.config(
            text=f"Registro {self.id_inventario_seleccionado} seleccionado."
        )

    def nuevo_inventario(self):
        """Limpia el formulario para registrar existencias nuevas."""

        self.id_inventario_seleccionado = None
        self.vars_inventario["kit"].set("")
        self.vars_inventario["cantidad"].set("0")

        # Quita la selección actual de la tabla.
        self.tabla_inventario.selection_remove(
            *self.tabla_inventario.selection()
        )

        self.mensaje_inventario.config(
            text="Seleccione un kit y escriba la cantidad inicial."
        )

    def guardar_inventario(self):
        """Valida e inserta un registro de inventario en Oracle."""

        try:
            # Obtiene el ID del kit y la cantidad inicial.
            id_kit, cantidad = self.obtener_inventario()

            # Inserta el registro y recibe el identificador creado.
            identificador = ejecutar_con_out(
                "SP_INVENTARIO_INSERTAR",
                [id_kit, cantidad]
            )

            messagebox.showinfo(
                "Inventario registrado",
                f"Se registró el inventario {int(identificador)}."
            )

            # Limpia el formulario y actualiza las tablas visibles.
            self.nuevo_inventario()
            self.recargar_todo()

        except ValueError as error:
            messagebox.showwarning("Revise los datos", str(error))

        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("No se pudo guardar", str(error))

    def actualizar_inventario(self):
        """Actualiza las existencias del registro seleccionado."""

        # Solicita seleccionar una fila antes de actualizar.
        if self.id_inventario_seleccionado is None:
            messagebox.showwarning(
                "Seleccione un registro",
                "Seleccione una fila de inventario para actualizarla."
            )
            return

        try:
            # Obtiene el nuevo kit y la cantidad para el registro.
            id_kit, cantidad = self.obtener_inventario()

            # Envía los datos al procedimiento de actualización.
            ejecutar_cambio(
                "SP_INVENTARIO_ACTUALIZAR",
                [
                    self.id_inventario_seleccionado,
                    id_kit,
                    cantidad,
                ]
            )

            messagebox.showinfo(
                "Inventario actualizado",
                "Las existencias se actualizaron correctamente."
            )

            self.recargar_todo()

        except ValueError as error:
            messagebox.showwarning("Revise los datos", str(error))

        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("No se pudo actualizar", str(error))

    def eliminar_inventario(self):
        """Solicita confirmación y elimina el registro seleccionado."""

        # Solicita seleccionar una fila antes de eliminar.
        if self.id_inventario_seleccionado is None:
            messagebox.showwarning(
                "Seleccione un registro",
                "Seleccione una fila de inventario para eliminarla."
            )
            return

        # Confirma la eliminación antes de llamar a Oracle.
        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            "¿Desea eliminar este registro de inventario?"
        )
        if not confirmar:
            return

        try:
            # Ejecuta el procedimiento para eliminar el inventario.
            ejecutar_cambio(
                "SP_INVENTARIO_ELIMINAR",
                [self.id_inventario_seleccionado]
            )

            messagebox.showinfo(
                "Inventario eliminado",
                "El registro se eliminó correctamente."
            )

            # Limpia el formulario y actualiza la información.
            self.nuevo_inventario()
            self.recargar_todo()

        except (oracledb.Error, RuntimeError) as error:
            messagebox.showerror("No se pudo eliminar", str(error))


# Permite abrir este módulo directamente para probarlo por separado.
if __name__ == "__main__":
    ventana = tk.Tk()

    # Al ejecutarlo de forma independiente, muestra ambas pestañas.
    aplicacion = AplicacionKitsInventario(
        ventana,
        mostrar_inventario=True
    )

    ventana.mainloop()