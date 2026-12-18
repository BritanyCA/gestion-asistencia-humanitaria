"""Conexión básica del proyecto SC504 con Oracle.
Aplicación principal del sistema SC504.
Grupo10: Britany Mercedes Campos Aguilar
La conexión de prueba utiliza las credenciales del archivo .env.
El login de la aplicación valida las credenciales de cada cuenta
Oracle y mantiene esa sesión en memoria mientras se usa el sistema.
"""

# os permite leer los valores guardados en el archivo .env.
import os

# Path ayuda a ubicar el archivo .env junto a este módulo.
from pathlib import Path

# oracledb es la librería que permite conectarse desde Python a Oracle.
import oracledb

# load_dotenv carga en el programa los valores definidos en el archivo .env.
from dotenv import load_dotenv


# Obtiene la carpeta en la que se encuentra este archivo Python.
CARPETA_PROYECTO = Path(__file__).resolve().parent

# Carga las variables de conexión guardadas junto a este archivo.
load_dotenv(CARPETA_PROYECTO / ".env")


# Estas variables guardan el usuario conectado y su clave durante la ejecución.
# Al cerrar la aplicación, dejan de estar disponibles en la memoria.
_USUARIO_SESION = None
_CLAVE_SESION = None


def _crear_parametros(usuario, clave):
    """Prepara los datos que oracledb necesita para abrir la conexión."""

    # El DSN identifica el servicio de Oracle al que se conectará el sistema.
    dsn = os.getenv("ORACLE_DSN")

    # Si falta un dato esencial, detiene el proceso y explica qué revisar.
    if not usuario or not clave or not dsn:
        raise RuntimeError(
            "Falta el usuario, la clave o ORACLE_DSN en la configuración."
        )

    # Crea el diccionario básico que recibirá oracledb.connect().
    parametros = {
        "user": usuario,
        "password": clave,
        "dsn": dsn,
    }

    # Lee la configuración del wallet, si el proyecto la utiliza con Oracle Cloud.
    config_dir = os.getenv("ORACLE_CONFIG_DIR")
    wallet_location = os.getenv("ORACLE_WALLET_LOCATION")
    wallet_password = os.getenv("ORACLE_WALLET_PASSWORD")

    # Agrega al diccionario solo los datos del wallet que estén configurados.
    if config_dir:
        parametros["config_dir"] = config_dir

    if wallet_location:
        parametros["wallet_location"] = wallet_location

    if wallet_password:
        parametros["wallet_password"] = wallet_password

    # Devuelve los datos listos para abrir la conexión.
    return parametros


def autenticar_usuario(usuario, clave):
    """Valida la cuenta Oracle y devuelve los roles activos del usuario."""

    # Indica que la función actualizará las credenciales globales de sesión.
    global _USUARIO_SESION, _CLAVE_SESION

    # Limpia cualquier sesión anterior antes de intentar un nuevo ingreso.
    _USUARIO_SESION = None
    _CLAVE_SESION = None

    # Oracle normalmente guarda los nombres de usuario en mayúsculas.
    # La clave se conserva tal como fue escrita porque sí distingue mayúsculas.
    usuario_oracle = usuario.strip().upper()

    # Prepara los parámetros con las credenciales que escribió la persona.
    parametros = _crear_parametros(usuario_oracle, clave)

    # Intenta conectarse: Oracle rechazará el ingreso si la cuenta o clave no sirven.
    # Al salir del bloque, la conexión usada para validar se cierra.
    with oracledb.connect(**parametros) as conexion:

        # Abre un cursor para ejecutar una consulta en Oracle.
        with conexion.cursor() as cursor:

            # SESSION_ROLES contiene los roles activos para esta conexión.
            cursor.execute("SELECT ROLE FROM SESSION_ROLES")

            # Guarda los nombres de los roles recibidos en una tupla.
            roles = tuple(fila[0] for fila in cursor.fetchall())

    # Si la conexión fue aceptada, conserva las credenciales para los módulos.
    _USUARIO_SESION = usuario_oracle
    _CLAVE_SESION = clave

    # Devuelve los roles para que la interfaz pueda decidir qué mostrar.
    return roles


def cerrar_sesion():
    """Borra las credenciales guardadas al cerrar la sesión de la aplicación."""

    # Indica que la función actualizará las variables globales de sesión.
    global _USUARIO_SESION, _CLAVE_SESION

    # Quita de memoria el usuario y la clave de la sesión actual.
    _USUARIO_SESION = None
    _CLAVE_SESION = None


def abrir_conexion():
    """Abre una conexión para los módulos usando la sesión o el .env."""

    # Si ya se inició sesión, usa la cuenta Oracle de esa persona.
    if _USUARIO_SESION and _CLAVE_SESION:
        usuario = _USUARIO_SESION
        clave = _CLAVE_SESION

    # Si todavía no hay sesión, usa el .env para pruebas independientes,
    # como probar_conexion.py.
    else:
        usuario = os.getenv("ORACLE_USER")
        clave = os.getenv("ORACLE_PASSWORD")

    # Prepara los parámetros y devuelve la conexión abierta.
    parametros = _crear_parametros(usuario, clave)
    return oracledb.connect(**parametros)


def probar_conexion():
    """Prueba la conexión definida en el .env y luego la cierra."""

    # El bloque with cierra la conexión al terminar la prueba.
    with abrir_conexion():
        print("Conexión establecida correctamente con Oracle.")


# Ejecuta la prueba solo cuando este archivo se inicia directamente.
# Al importarlo desde otro módulo, esta sección no se ejecuta.
if __name__ == "__main__":
    try:
        probar_conexion()

    # Muestra el error que devuelve Oracle si no permite la conexión.
    except oracledb.Error as error:
        print(
            "No se pudo conectar con Oracle. Revise el usuario, "
            "la clave, el DSN y el wallet."
        )
        print(f"Detalle de Oracle: {error}")

    # Muestra errores de configuración, por ejemplo, si falta el DSN.
    except RuntimeError as error:
        print(error)