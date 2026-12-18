"""Ejecuta la prueba inicial de conexión para SC504."""

from conexion_oracle import probar_conexion
import oracledb


if __name__ == "__main__":
    try:
        probar_conexion()
    except oracledb.Error as error:
        print("La prueba de conexión falló. Verifique .env y los datos de Oracle Cloud.")
        print(f"Detalle de Oracle: {error}")
    except RuntimeError as error:
        print(error)
