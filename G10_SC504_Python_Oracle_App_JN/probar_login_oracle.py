"""Prueba el inicio de sesión con una cuenta de Oracle del proyecto SC504.
GRUPO10: Britany Mercedes Campos Aguilar"""

# getpass permite escribir la clave sin mostrarla en la terminal.
from getpass import getpass

# oracledb permite reconocer los errores que devuelve Oracle.
import oracledb

# Importa la función que valida la cuenta y obtiene sus roles activos.
# También importa la función que borra las credenciales de la sesión.
from conexion_oracle import autenticar_usuario, cerrar_sesion


# Solicita el nombre de la cuenta Oracle que se va a probar.
usuario = input("Usuario de Oracle: ").strip()

# Solicita la clave de forma oculta para no mostrarla en pantalla.
clave = getpass("Clave de Oracle: ")

try:
    # Intenta iniciar sesión y recibe los roles activos de Oracle.
    roles = autenticar_usuario(usuario, clave)

    # Muestra un mensaje para confirmar que Oracle aceptó las credenciales.
    print("\nInicio de sesión correcto.")

    # Informa cuáles roles encontró Oracle para esa cuenta.
    if roles:
        print("Roles activos:", ", ".join(roles))
    else:
        print("La cuenta inició sesión, pero no tiene roles activos.")

except oracledb.Error as error:
    # Informa si Oracle rechazó la cuenta, la clave o la conexión.
    print("\nOracle rechazó el inicio de sesión.")
    print(f"Detalle: {error}")

except RuntimeError as error:
    # Informa si faltan datos de conexión, como el DSN.
    print("\nNo se pudo completar la prueba.")
    print(error)

finally:
    # Borra las credenciales de memoria al terminar la prueba.
    cerrar_sesion()