"""Menú de consola para probar el CRUD de CASO mediante Oracle PL/SQL."""

from datetime import datetime

import oracledb

from conexion_oracle import abrir_conexion

ESQUEMA = "PROY_SC504"


def listar_casos():
    """Llama al procedimiento que devuelve la lista de casos."""
    with abrir_conexion() as conexion:
        with conexion.cursor() as cursor:
            salida = cursor.var(oracledb.CURSOR)
            cursor.callproc(f"{ESQUEMA}.SP_CASO_LISTAR", [salida])
            cursor_salida = salida.getvalue()
            try:
                return cursor_salida.fetchall()
            finally:
                cursor_salida.close()


def insertar_caso(fecha_ingreso, estado):
    """Registra un caso y devuelve el número que Oracle le asignó."""
    with abrir_conexion() as conexion:
        try:
            with conexion.cursor() as cursor:
                numero_generado = cursor.var(oracledb.NUMBER)
                cursor.callproc(
                    f"{ESQUEMA}.SP_CASO_INSERTAR",
                    [fecha_ingreso, estado, numero_generado],
                )
                numero = numero_generado.getvalue()
            conexion.commit()
            return numero
        except Exception:
            conexion.rollback()
            raise


def actualizar_caso(numero, fecha_ingreso, estado):
    """Actualiza la fecha y el estado de un caso existente."""
    with abrir_conexion() as conexion:
        try:
            with conexion.cursor() as cursor:
                cursor.callproc(
                    f"{ESQUEMA}.SP_CASO_ACTUALIZAR",
                    [numero, fecha_ingreso, estado],
                )
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise


def eliminar_caso(numero):
    """Elimina un caso si no tiene registros relacionados."""
    with abrir_conexion() as conexion:
        try:
            with conexion.cursor() as cursor:
                cursor.callproc(f"{ESQUEMA}.SP_CASO_ELIMINAR", [numero])
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise


def leer_fecha():
    """Solicita una fecha en formato día/mes/año."""
    texto = input("Fecha de ingreso (DD/MM/AAAA): ").strip()
    return datetime.strptime(texto, "%d/%m/%Y")


def mostrar_lista():
    casos = listar_casos()
    if not casos:
        print("No hay casos registrados.")
        return

    print("\nNUM_CASO   FECHA DE INGRESO   ESTADO")
    print("-" * 45)
    for _numero, numero_mostrar, fecha_ingreso, estado in casos:
        print(f"{numero_mostrar:<10} {fecha_ingreso:%d/%m/%Y}        {estado}")


def mostrar_menu():
    """Presenta las operaciones disponibles para la tabla CASO."""
    print("\n--- Mantenimiento de casos ---")
    print("1. Listar casos")
    print("2. Insertar caso")
    print("3. Actualizar caso")
    print("4. Eliminar caso")
    print("0. Salir")


def ejecutar_menu():
    while True:
        mostrar_menu()
        opcion = input("Seleccione una opción: ").strip()

        try:
            if opcion == "1":
                mostrar_lista()
            elif opcion == "2":
                fecha = leer_fecha()
                estado = input("Estado del caso: ").strip().upper()
                numero = insertar_caso(fecha, estado)
                print(f"Caso {int(numero):03d} registrado correctamente.")
            elif opcion == "3":
                numero = int(input("Número de caso a actualizar: ").strip())
                fecha = leer_fecha()
                estado = input("Nuevo estado: ").strip().upper()
                actualizar_caso(numero, fecha, estado)
                print("Caso actualizado correctamente.")
            elif opcion == "4":
                numero = int(input("Número de caso a eliminar: ").strip())
                confirmar = input("¿Confirma la eliminación? (S/N): ").strip().upper()
                if confirmar == "S":
                    eliminar_caso(numero)
                    print("Caso eliminado correctamente.")
                else:
                    print("Eliminación cancelada.")
            elif opcion == "0":
                print("Programa finalizado.")
                break
            else:
                print("Opción no válida. Elija una opción del menú.")
        except ValueError:
            print("Revise el dato ingresado. La fecha debe usar DD/MM/AAAA y el número debe ser entero.")
        except (oracledb.Error, RuntimeError) as error:
            print("No se pudo completar la operación.")
            print(f"Detalle: {error}")


if __name__ == "__main__":
    ejecutar_menu()
