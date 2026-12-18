"""
Aplicación principal del sistema SC504
Inicio de sesión con Oracle y selección del módulo a usar.
Grupo 10: Britany Mercedes Campos Aguilar
"""

import tkinter as tk
from tkinter import ttk, messagebox

import oracledb

from conexion_oracle import autenticar_usuario


# Relaciona los roles de Oracle con los nombres que se muestran en la app.
NOMBRES_PERFILES = {
    "R_FIELD_GROUND": "Bienvenidos Field Support Ground",
    "R_FIELD_ADMIN": "Bienvenidas Field Support Administrativo",
    "R_AUDITORIA_LECTURA": "Bienvenidas jefaturas de auditoría",
    "R_CBI": "Bienvenido equipo CBI",
    "R_DESARROLLADOR": "Bienvenido desarrollador",
}

# Paleta compartida con el menú principal.
COLOR_FONDO = "#F3F6FA"
COLOR_PANEL = "#E6EEF5"
COLOR_PRIMARIO = "#17324D"
COLOR_SECUNDARIO = "#536579"
COLOR_ACENTO = "#147D83"


def _configurar_estilos(ventana):
    """Define colores y tipografías para que el login combine con el menú."""

    ventana.configure(bg=COLOR_FONDO)

    estilo = ttk.Style(ventana)
    try:
        estilo.theme_use("clam")
    except tk.TclError:
        # Si el tema no está disponible, se conserva el tema predeterminado.
        pass

    estilo.configure("Login.TFrame", background=COLOR_FONDO)
    estilo.configure("LoginCard.TFrame", background=COLOR_PANEL)
    estilo.configure(
        "Login.TLabel",
        background=COLOR_PANEL,
        foreground=COLOR_PRIMARIO,
        font=("Arial", 10)
    )
    estilo.configure(
        "LoginTitulo.TLabel",
        background=COLOR_PANEL,
        foreground=COLOR_PRIMARIO,
        font=("Arial", 21, "bold")
    )
    estilo.configure(
        "LoginAyuda.TLabel",
        background=COLOR_PANEL,
        foreground=COLOR_SECUNDARIO,
        font=("Arial", 10)
    )
    estilo.configure(
        "Login.TEntry",
        font=("Arial", 11),
        padding=(8, 7)
    )
    estilo.configure(
        "Login.TButton",
        font=("Arial", 10, "bold"),
        padding=(12, 10),
        background=COLOR_ACENTO,
        foreground="white"
    )
    estilo.map(
        "Login.TButton",
        background=[("active", "#106A70")],
        foreground=[("active", "white")]
    )


def crear_login(ventana, al_autenticar):
    """Dibuja el formulario y llama a ``al_autenticar`` si Oracle acepta.

    Args:
        ventana: Ventana principal de Tkinter creada por app_principal.py.
        al_autenticar: Función que recibe usuario, roles y perfil reconocidos.
    """

    _configurar_estilos(ventana)

    # Permite que el formulario permanezca centrado al cambiar el tamaño.
    contenedor = ttk.Frame(ventana, style="Login.TFrame", padding=24)
    contenedor.pack(fill="both", expand=True)

    tarjeta = ttk.Frame(
        contenedor,
        style="LoginCard.TFrame",
        padding=(38, 30)
    )
    tarjeta.place(relx=0.5, rely=0.5, anchor="center")

    tarjeta.columnconfigure(1, weight=1)

    ttk.Label(
        tarjeta,
        text="Inicio de sesión",
        style="LoginTitulo.TLabel"
    ).grid(row=0, column=0, columnspan=2, pady=(0, 7))

    ttk.Label(
        tarjeta,
        text="Ingrese con su cuenta Administrativa",
        style="LoginAyuda.TLabel"
    ).grid(row=1, column=0, columnspan=2, pady=(0, 22))

    ttk.Label(
        tarjeta,
        text="Usuario:",
        style="Login.TLabel"
    ).grid(row=2, column=0, sticky="e", padx=(0, 12), pady=8)
    campo_usuario = ttk.Entry(tarjeta, width=30, style="Login.TEntry")
    campo_usuario.grid(row=2, column=1, sticky="ew", pady=8)

    ttk.Label(
        tarjeta,
        text="Contraseña:",
        style="Login.TLabel"
    ).grid(row=3, column=0, sticky="e", padx=(0, 12), pady=8)
    campo_clave = ttk.Entry(
        tarjeta,
        width=30,
        show="*",
        style="Login.TEntry"
    )
    campo_clave.grid(row=3, column=1, sticky="ew", pady=8)

    # La casilla permite mostrar temporalmente la clave mientras se escribe.
    mostrar_clave = tk.BooleanVar(value=False)

    def alternar_visibilidad():
        """Muestra u oculta la contraseña sin cambiar su valor."""
        campo_clave.config(show="" if mostrar_clave.get() else "*")

    ttk.Checkbutton(
        tarjeta,
        text="Mostrar contraseña",
        variable=mostrar_clave,
        command=alternar_visibilidad
    ).grid(row=4, column=1, sticky="w", pady=(2, 8))

    def validar_ingreso():
        """Verifica los datos en Oracle y comunica el resultado al menú."""

        usuario = campo_usuario.get().strip()
        clave = campo_clave.get()

        if not usuario or not clave:
            messagebox.showwarning(
                "Datos incompletos",
                "Escriba el usuario y la contraseña de Oracle.",
                parent=ventana
            )
            return

        try:
            # La base de datos valida la cuenta y entrega los roles habilitados.
            roles = autenticar_usuario(usuario, clave)

            # Toma el primer perfil reconocido entre los roles devueltos.
            perfil = next(
                (
                    NOMBRES_PERFILES[rol]
                    for rol in roles
                    if rol in NOMBRES_PERFILES
                ),
                None
            )

            if perfil is None:
                messagebox.showerror(
                    "Perfil no reconocido",
                    "La cuenta inició sesión, pero no tiene un perfil "
                    "configurado para la aplicación.",
                    parent=ventana
                )
                return

            # Envía al menú el usuario y los permisos activos de la sesión.
            al_autenticar(usuario.upper(), roles, perfil)

        except oracledb.Error as error:
            messagebox.showerror(
                "No se pudo iniciar sesión",
                f"Oracle rechazó el ingreso.\n\nDetalle: {error}",
                parent=ventana
            )
        except RuntimeError as error:
            messagebox.showerror(
                "Error de configuración",
                str(error),
                parent=ventana
            )

    ttk.Button(
        tarjeta,
        text="Iniciar sesión",
        command=validar_ingreso,
        style="Login.TButton"
    ).grid(row=5, column=0, columnspan=2, sticky="ew", pady=(22, 0))

    # Coloca el cursor en el primer campo para agilizar el ingreso.
    campo_usuario.focus_set()
    campo_usuario.bind(
        "<Return>",
        lambda _evento: campo_clave.focus_set()
    )
    campo_clave.bind("<Return>", lambda _evento: validar_ingreso())

    return contenedor


if __name__ == "__main__":
    # Permite probar la pantalla de login de forma independiente.
    ventana_prueba = tk.Tk()
    ventana_prueba.title("SC504 - Inicio de sesión")
    ventana_prueba.geometry("720x560")
    ventana_prueba.minsize(600, 480)

    def mostrar_resultado(usuario, roles, perfil):
        """Muestra los datos de sesión en la prueba independiente."""
        messagebox.showinfo(
            "Inicio correcto",
            f"Usuario: {usuario}\n"
            f"Perfil: {perfil}\n"
            f"Roles activos: {', '.join(roles)}",
            parent=ventana_prueba
        )

    crear_login(ventana_prueba, mostrar_resultado)
    ventana_prueba.mainloop()
