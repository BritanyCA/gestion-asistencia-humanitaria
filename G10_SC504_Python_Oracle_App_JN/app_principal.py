"""
Aplicación principal del sistema SC504.
Grupo10: Britany Mercedes Campos Aguilar

Inicio de sesión y, cuando Oracle valida el acceso,
presenta únicamente los módulos autorizados para el rol de la persona usuaria.
"""
import tkinter as tk
from tkinter import ttk

# Importa las clases que construyen las ventanas de cada módulo.
from app_casos_tkinter import VentanaCasos
from app_beneficiarios_tkinter import VentanaBeneficiarios
from app_entregas_tkinter import VentanaEntregas
from app_kits_inventario_tkinter import AplicacionKitsInventario
from app_usuarios_auditoria_tkinter import AplicacionUsuariosAuditoria

# Importa la pantalla de login y la función que borra las credenciales.
from login_tkinter import crear_login
from conexion_oracle import cerrar_sesion


# Define qué módulos puede abrir cada rol de Oracle.
# Los nombres deben coincidir exactamente con los roles que devuelve el login.
MODULOS_POR_ROL = {
    "R_FIELD_GROUND": {
        "casos",
        "beneficiarios",
        "entregas",
        "kits_inventario",
        "usuarios_vulnerabilidades",
    },
    "R_FIELD_ADMIN": {
        "casos",
        "beneficiarios",
        "entregas",
        "kits_inventario",
        "usuarios_vulnerabilidades",
    },
    "R_AUDITORIA_LECTURA": {
        "auditoria",
    },
    "R_CBI": {
        "kits",
        "vulnerabilidades",
    },
    "R_DESARROLLADOR": {
        "casos",
        "beneficiarios",
        "entregas",
        "kits_inventario",
        "usuarios_vulnerabilidades",
        "auditoria",
    },
}


# Guarda los datos del usuario conectado para usarlos al abrir los módulos.
usuario_actual = ""
roles_actuales = []
perfil_actual = ""


def modulos_autorizados(roles):
    """Devuelve los módulos permitidos según los roles activos en Oracle."""

    # Une los permisos de todos los roles activos que tenga la cuenta.
    permisos = set()

    for rol in roles:
        permisos.update(MODULOS_POR_ROL.get(rol.upper(), set()))

    return permisos


# MODULO CASOS
def abrir_casos():
    """Abre el módulo de gestión de casos en una ventana secundaria."""

    # Crea una ventana secundaria relacionada con la ventana principal.
    ventana_casos = tk.Toplevel(raiz)

    # Coloca en ella la interfaz del módulo de casos.
    VentanaCasos(ventana_casos)


# MODULO BENEFICIARIOS
def abrir_beneficiarios():
    """Abre el módulo de gestión de beneficiarios en una ventana secundaria."""

    # Crea una ventana secundaria relacionada con la ventana principal.
    ventana_beneficiarios = tk.Toplevel(raiz)

    # Coloca en ella la interfaz del módulo de beneficiarios.
    VentanaBeneficiarios(ventana_beneficiarios)


# MODULO ENTREGAS
def abrir_entregas():
    """Abre el módulo de gestión de entregas en una ventana secundaria."""

    # Crea una ventana secundaria relacionada con la ventana principal.
    ventana_entregas = tk.Toplevel(raiz)

    # Coloca en ella la interfaz del módulo de entregas.
    VentanaEntregas(ventana_entregas)


# MODULO KITS E INVENTARIO
def abrir_kits_inventario():
    """Abre kits e inventario según los permisos del rol activo."""

    # Crea una ventana secundaria relacionada con la ventana principal.
    ventana_kits_inventario = tk.Toplevel(raiz)

    # Normaliza los roles recibidos de Oracle para compararlos.
    roles_activos = {rol.upper() for rol in roles_actuales}

    # Ground, administrativo y desarrollador pueden consultar inventario.
    mostrar_inventario = bool(
        roles_activos
        & {"R_FIELD_GROUND", "R_FIELD_ADMIN", "R_DESARROLLADOR"}
    )

    # CBI puede insertar kits; Ground solo puede consultarlos.
    puede_insertar_kits = bool(
        roles_activos
        & {"R_FIELD_ADMIN", "R_CBI", "R_DESARROLLADOR"}
    )

    # Solo administrativo y desarrollador pueden actualizar o eliminar kits.
    puede_modificar_kits = bool(
        roles_activos
        & {"R_FIELD_ADMIN", "R_DESARROLLADOR"}
    )

    # Ground puede consultar el inventario; administrativo y desarrollador
    # también pueden insertar, actualizar y eliminar sus registros.
    puede_insertar_inventario = bool(
        roles_activos & {"R_FIELD_ADMIN", "R_DESARROLLADOR"}
    )
    puede_modificar_inventario = bool(
        roles_activos & {"R_FIELD_ADMIN", "R_DESARROLLADOR"}
    )

    # Carga el módulo con las secciones y acciones autorizadas.
    AplicacionKitsInventario(
        ventana_kits_inventario,
        mostrar_inventario=mostrar_inventario,
        puede_insertar_kits=puede_insertar_kits,
        puede_modificar_kits=puede_modificar_kits,
        puede_insertar_inventario=puede_insertar_inventario,
        puede_modificar_inventario=puede_modificar_inventario
    )


# MODULO USUARIOS Y AUDITORIA
def abrir_usuarios_auditoria():
    """Abre las secciones de usuarios, vulnerabilidades o auditoría autorizadas."""

    # Crea una ventana secundaria relacionada con la ventana principal.
    ventana_usuarios = tk.Toplevel(raiz)

    # Determina qué secciones puede abrir el perfil activo.
    permisos = modulos_autorizados(roles_actuales)

    # Convierte los roles a mayúsculas para compararlos con los nombres de Oracle.
    roles_activos = {rol.upper() for rol in roles_actuales}

    mostrar_usuarios = "usuarios_vulnerabilidades" in permisos
    mostrar_vulnerabilidades = (
        "usuarios_vulnerabilidades" in permisos
        or "vulnerabilidades" in permisos
    )
    mostrar_auditoria = "auditoria" in permisos

    # Define qué acciones puede realizar la persona en cada sección.
    # Field Support Ground solo consulta; Field Support Administrativo
    # y Desarrollador pueden modificar usuarios y vulnerabilidades.
    puede_modificar_usuarios = bool(
        roles_activos & {"R_FIELD_ADMIN", "R_DESARROLLADOR"}
    )

    # CBI puede consultar e insertar vulnerabilidades.
    puede_insertar_vulnerabilidades = bool(
        roles_activos & {"R_FIELD_ADMIN", "R_CBI", "R_DESARROLLADOR"}
    )

    # CBI no puede actualizar ni eliminar vulnerabilidades.
    puede_modificar_vulnerabilidades = bool(
        roles_activos & {"R_FIELD_ADMIN", "R_DESARROLLADOR"}
    )

    # Carga únicamente las secciones y acciones autorizadas para el perfil.
    AplicacionUsuariosAuditoria(
        ventana_usuarios,
        mostrar_usuarios=mostrar_usuarios,
        mostrar_vulnerabilidades=mostrar_vulnerabilidades,
        mostrar_auditoria=mostrar_auditoria,
        puede_modificar_usuarios=puede_modificar_usuarios,
        puede_insertar_vulnerabilidades=puede_insertar_vulnerabilidades,
        puede_modificar_vulnerabilidades=puede_modificar_vulnerabilidades
    )


def mostrar_menu(usuario, roles, perfil):
    """Construye un menú claro con los módulos autorizados para la sesión."""

    global usuario_actual, roles_actuales, perfil_actual

    # Guarda los datos recibidos del login para validar los módulos al abrirlos.
    usuario_actual = usuario
    roles_actuales = [rol.upper() for rol in roles]
    perfil_actual = perfil

    # Calcula los módulos disponibles para los roles activos.
    permisos = modulos_autorizados(roles_actuales)

    # Elimina de la ventana los campos del login antes de dibujar el menú.
    for elemento in raiz.winfo_children():
        elemento.destroy()

    # Aplica un estilo sencillo para mantener una apariencia uniforme.
    estilo = ttk.Style(raiz)
    try:
        estilo.theme_use("clam")
    except tk.TclError:
        # Conserva el tema disponible si el equipo no incluye "clam".
        pass

    color_fondo = "#F3F6FA"
    color_primario = "#17324D"
    color_acento = "#147D83"
    raiz.configure(bg=color_fondo)

    estilo.configure(
        "Menu.TFrame",
        background=color_fondo
    )
    estilo.configure(
        "Titulo.TLabel",
        background=color_fondo,
        foreground=color_primario,
        font=("Arial", 20, "bold")
    )
    estilo.configure(
        "Subtitulo.TLabel",
        background=color_fondo,
        foreground="#536579",
        font=("Arial", 10)
    )
    estilo.configure(
        "Seccion.TLabel",
        background=color_fondo,
        foreground=color_primario,
        font=("Arial", 11, "bold")
    )
    estilo.configure(
        "Sesion.TLabel",
        background="#E6EEF5",
        foreground=color_primario,
        font=("Arial", 10),
        padding=(14, 10)
    )
    estilo.configure(
        "Modulo.TButton",
        font=("Arial", 10, "bold"),
        padding=(12, 14),
        background="white",
        foreground=color_primario
    )
    estilo.map(
        "Modulo.TButton",
        background=[("active", "#DDEBF1")],
        foreground=[("disabled", "#8795A3")]
    )
    estilo.configure(
        "Salir.TButton",
        font=("Arial", 10, "bold"),
        padding=(12, 10),
        background=color_acento,
        foreground="white"
    )
    estilo.map(
        "Salir.TButton",
        background=[("active", "#106A70")],
        foreground=[("active", "white")]
    )

    # Muestra en el título el perfil que inició sesión.
    raiz.title(f"SC504 - Operaciones Field Support - {perfil}")
    raiz.geometry("720x590")
    raiz.minsize(650, 540)
    raiz.resizable(True, True)

    # Centra la ventana en la pantalla para que abra en una posición cómoda.
    raiz.update_idletasks()
    x = max((raiz.winfo_screenwidth() - 720) // 2, 0)
    y = max((raiz.winfo_screenheight() - 590) // 2, 0)
    raiz.geometry(f"720x590+{x}+{y}")

    # El contenedor mantiene alineados el encabezado, la sesión y los módulos.
    contenido = ttk.Frame(raiz, style="Menu.TFrame", padding=(34, 26))
    contenido.pack(fill="both", expand=True)
    contenido.columnconfigure(0, weight=1)
    contenido.columnconfigure(1, weight=1)

    ttk.Label(
        contenido,
        text="Sistema de Gestión de Asistencia Humanitaria UN Agency",
        style="Titulo.TLabel"
    ).grid(row=0, column=0, columnspan=2, sticky="w")
    ttk.Label(
        contenido,
        text="Operaciones Field Support · SC504",
        style="Subtitulo.TLabel"
    ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(5, 18))

    # Resume quién inició sesión y los roles activos reconocidos por Oracle.
    informacion_sesion = ttk.Label(
        contenido,
        text=f"Usuario: {usuario}    |    Perfil: {perfil}\n"
             f"Rol de Oracle: {', '.join(roles_actuales)}",
        style="Sesion.TLabel",
        justify="left",
        anchor="w"
    )
    informacion_sesion.grid(
        row=2, column=0, columnspan=2, sticky="ew", pady=(0, 24)
    )

    ttk.Label(
        contenido,
        text="Seleccione el módulo que desea utilizar",
        style="Seccion.TLabel"
    ).grid(row=3, column=0, columnspan=2, sticky="w", pady=(0, 10))

    # Define los botones de los módulos generales.
    # Solo se dibujan los botones autorizados para el rol.
    botones = [
        ("casos", "Gestión de casos", abrir_casos),
        ("beneficiarios", "Gestión de beneficiarios", abrir_beneficiarios),
        ("entregas", "Gestión de entregas", abrir_entregas),
        (
            "kits_inventario",
            "Gestión de kits e inventario",
            abrir_kits_inventario
        ),
        (
            "usuarios_vulnerabilidades",
            "Usuarios y vulnerabilidades",
            abrir_usuarios_auditoria
        ),
        ("kits", "Gestión de kits de ayuda", abrir_kits_inventario),
        (
            "vulnerabilidades",
            "Gestión de vulnerabilidades",
            abrir_usuarios_auditoria
        ),
        ("auditoria", "Consulta de auditoría", abrir_usuarios_auditoria),
    ]

    # Evita crear dos veces el botón de kits o vulnerabilidades cuando
    # una cuenta tiene más de un rol activo.
    modulos_mostrados = set()

    fila_modulo = 0
    for modulo, texto, funcion in botones:
        if modulo in permisos and modulo not in modulos_mostrados:
            # Dos columnas con botones del mismo tamaño facilitan encontrar
            # cada área sin hacer el menú más complejo.
            columna = fila_modulo % 2
            fila = 4 + fila_modulo // 2
            ttk.Button(
                contenido,
                text=texto,
                command=funcion,
                style="Modulo.TButton"
            ).grid(
                row=fila,
                column=columna,
                sticky="ew",
                padx=(0, 8) if columna == 0 else (8, 0),
                pady=7
            )

            modulos_mostrados.add(modulo)
            fila_modulo += 1

    # Si Oracle autenticó al usuario, pero sus roles no están en la lista,
    # informa que todavía no tiene módulos configurados.
    if not permisos:
        ttk.Label(
            contenido,
            text="Este perfil no tiene módulos configurados.",
            style="Subtitulo.TLabel"
        ).grid(row=4, column=0, columnspan=2, sticky="w", pady=12)

    def cerrar_aplicacion():
        """Cierra la sesión actual y vuelve a mostrar el inicio de sesión."""

        global usuario_actual, roles_actuales, perfil_actual

        # Quita de memoria las credenciales Oracle del usuario conectado.
        cerrar_sesion()

        # Limpia los datos de la sesión que se muestran en el menú.
        usuario_actual = ""
        roles_actuales = []
        perfil_actual = ""

        # Cierra los módulos abiertos y elimina los controles del menú.
        for elemento in raiz.winfo_children():
            elemento.destroy()

        # Vuelve a preparar la ventana principal para un nuevo ingreso.
        raiz.title("SC504 - Inicio de sesión")
        raiz.geometry("450x280")
        crear_login(raiz, mostrar_menu)

    # Agrega un botón para salir de forma controlada.
    boton_cerrar = ttk.Button(
        contenido,
        text="Cerrar sesión",
        command=cerrar_aplicacion,
        style="Salir.TButton"
    )
    fila_salida = (
        5 if not permisos else 4 + (fila_modulo + 1) // 2
    )
    boton_cerrar.grid(
        row=fila_salida,
        column=0,
        columnspan=2,
        sticky="ew",
        pady=(24, 0)
    )


# Crea la ventana principal del sistema.
raiz = tk.Tk()

# Define el título y el tamaño inicial de la pantalla de login.
raiz.title("SC504 - Inicio de sesión")
raiz.geometry("450x280")


def cerrar_ventana_principal():
    """Limpia la sesión y cierra la ventana principal."""

    # Borra las credenciales de Oracle antes de cerrar la aplicación.
    cerrar_sesion()

    # Cierra la ventana principal.
    raiz.destroy()


# Si se cierra la ventana con la X, también se borran las credenciales.
raiz.protocol("WM_DELETE_WINDOW", cerrar_ventana_principal)

# Carga la ventana de login.
# Si Oracle acepta el acceso, crear_login llama a mostrar_menu.
crear_login(raiz, mostrar_menu)

# Mantiene la aplicación abierta y atenta a las acciones de la persona usuaria.
raiz.mainloop()
