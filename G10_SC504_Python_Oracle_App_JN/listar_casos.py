"""Lista los casos mediante el procedimiento almacenado SP_CASO_LISTAR."""

import oracledb

from conexion_oracle import abrir_conexion


def obtener_casos():
    """Solicita los casos a Oracle y devuelve las filas recibidas."""
    with abrir_conexion() as conexion:
        with conexion.cursor() as cursor:
            # El procedimiento devuelve las filas por medio de un SYS_REFCURSOR.
            resultado = cursor.var(oracledb.CURSOR)
            cursor.callproc("PROY_SC504.SP_CASO_LISTAR", [resultado])

            cursor_salida = resultado.getvalue()
            try:
                return cursor_salida.fetchall()
            finally:
                cursor_salida.close()


def mostrar_casos():
    """Muestra en pantalla la lista que devuelve el procedimiento."""
    try:
        casos = obtener_casos()

        if not casos:
            print("No hay casos registrados.")
            return

        print("NUM_CASO   FECHA DE INGRESO   ESTADO")
        print("-" * 45)
        for _numero, numero_mostrar, fecha_ingreso, estado in casos:
            print(f"{numero_mostrar:<10} {fecha_ingreso:%d/%m/%Y}        {estado}")

    except oracledb.Error as error:
        print("No se pudieron listar los casos mediante SP_CASO_LISTAR.")
        print(f"Detalle de Oracle: {error}")
    except RuntimeError as error:
        print(error)


if __name__ == "__main__":
    mostrar_casos()
