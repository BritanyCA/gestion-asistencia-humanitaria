/* =====================================================================
   SC504 G10 · Script 06: verificación de la demostración y atomicidad
   Estudiante: Britany Mercedes Campos Aguilar

   Conexión PROY_SC504. Este archivo combina consultas de solo lectura
   con una prueba temporal que se deshace mediante ROLLBACK TO SAVEPOINT.
    ===================================================================== */
SET SERVEROUTPUT ON;

/* 1. Inventario disponible antes de mostrar la aplicación. */
SELECT I.ID_KIT, K.NOMBRE_KIT, I.CANTIDAD_DISPONIBLE
FROM INVENTARIO I
JOIN KIT_AYUDA K ON K.ID_KIT = I.ID_KIT
ORDER BY I.ID_KIT;

/* 2. Opciones para la entrega válida en Tkinter.
      Seleccione un caso y beneficiario activos, un kit activo y saldo > 0. */
SELECT *
FROM (
    SELECT C.NUM_CASO,
           B.ID_BENEFICIARIO,
           B.NOMBRE,
           B.APELLIDO,
           K.ID_KIT,
           K.NOMBRE_KIT,
           I.CANTIDAD_DISPONIBLE,
           U.ID_USER,
           U.NOMBRE AS USUARIO_RESPONSABLE
    FROM CASO C
    JOIN BENEFICIARIO B ON B.NUM_CASO = C.NUM_CASO
    JOIN INVENTARIO I ON I.CANTIDAD_DISPONIBLE > 0
    JOIN KIT_AYUDA K ON K.ID_KIT = I.ID_KIT AND K.ESTADO = 'ACTIVO'
    JOIN USUARIO U ON U.ESTADO = 'ACTIVO'
    WHERE C.ESTADO = 'ACTIVO'
      AND B.ESTADO = 'ACTIVO'
    ORDER BY I.CANTIDAD_DISPONIBLE DESC, C.NUM_CASO, B.ID_BENEFICIARIO
)
WHERE ROWNUM <= 10;

/* 3. Registros para probar los rechazos desde la app. */
SELECT C.NUM_CASO, C.ESTADO AS ESTADO_CASO,
       B.ID_BENEFICIARIO, B.NOMBRE, B.APELLIDO, B.ESTADO AS ESTADO_BENEFICIARIO
FROM CASO C
JOIN BENEFICIARIO B ON B.NUM_CASO = C.NUM_CASO
WHERE C.ESTADO = 'ACTIVO' AND B.ESTADO = 'INACTIVO'
ORDER BY C.NUM_CASO, B.ID_BENEFICIARIO;

SELECT C.NUM_CASO, C.ESTADO AS ESTADO_CASO,
       B.ID_BENEFICIARIO, B.NOMBRE, B.APELLIDO, B.ESTADO AS ESTADO_BENEFICIARIO
FROM CASO C
JOIN BENEFICIARIO B ON B.NUM_CASO = C.NUM_CASO
WHERE C.ESTADO = 'INACTIVO'
ORDER BY C.NUM_CASO, B.ID_BENEFICIARIO;

/* 4. Después de operar en Tkinter, verifique entregas y auditoría recientes. */
SELECT *
FROM (
    SELECT ID_ENTREGA, NUM_CASO, ID_BENEFICIARIO, ID_KIT,
           ID_USER, FECHA_ENTREGA, CANTIDAD
    FROM ENTREGA
    ORDER BY ID_ENTREGA DESC
)
WHERE ROWNUM <= 10;

SELECT *
FROM (
    SELECT ID_AUDITORIA, ID_REGISTRO AS ID_ENTREGA,
           ACCION, FECHA, DESCRIPCION
    FROM AUDITORIA
    ORDER BY ID_AUDITORIA DESC
)
WHERE ROWNUM <= 10;

/* 5. Atomicidad: el bloque crea una entrega temporal, comprueba el descuento,
      ejecuta ROLLBACK y comprueba que la entrega desapareció y el saldo volvió.
      La auditoría también se revierte porque se genera dentro de la transacción.
*/
DECLARE
    V_NUM_CASO           CASO.NUM_CASO%TYPE;
    V_ID_BENEFICIARIO    BENEFICIARIO.ID_BENEFICIARIO%TYPE;
    V_ID_KIT             INVENTARIO.ID_KIT%TYPE;
    V_ID_USER            USUARIO.ID_USER%TYPE;
    V_STOCK_INICIAL      INVENTARIO.CANTIDAD_DISPONIBLE%TYPE;
    V_STOCK_TEMPORAL     INVENTARIO.CANTIDAD_DISPONIBLE%TYPE;
    V_STOCK_FINAL        INVENTARIO.CANTIDAD_DISPONIBLE%TYPE;
    V_ID_ENTREGA         ENTREGA.ID_ENTREGA%TYPE;
    V_CANTIDAD_ENTREGAS  NUMBER;
BEGIN
    SAVEPOINT PRUEBA_ATOMICIDAD_DEFENSA; -- Savepoint es un marcador dentro de una transacción 
                                         --que permite deshacer cambios parcialmente sin cancelar toda la operación

    SELECT NUM_CASO, ID_BENEFICIARIO, ID_KIT, ID_USER, CANTIDAD_DISPONIBLE
    INTO V_NUM_CASO, V_ID_BENEFICIARIO, V_ID_KIT, V_ID_USER, V_STOCK_INICIAL
    FROM (
        SELECT C.NUM_CASO, B.ID_BENEFICIARIO, I.ID_KIT,
               U.ID_USER, I.CANTIDAD_DISPONIBLE
        FROM CASO C
            JOIN BENEFICIARIO B ON B.NUM_CASO = C.NUM_CASO
            JOIN INVENTARIO I ON I.CANTIDAD_DISPONIBLE > 0
            JOIN KIT_AYUDA K ON K.ID_KIT = I.ID_KIT AND K.ESTADO = 'ACTIVO'
            JOIN USUARIO U ON U.ESTADO = 'ACTIVO'
        WHERE C.ESTADO = 'ACTIVO' AND B.ESTADO = 'ACTIVO'
        ORDER BY I.CANTIDAD_DISPONIBLE DESC, C.NUM_CASO, B.ID_BENEFICIARIO
    )
    WHERE ROWNUM = 1;

    SP_ENTREGA_INSERTAR(
        P_NUM_CASO        => V_NUM_CASO,
        P_ID_BENEFICIARIO => V_ID_BENEFICIARIO,
        P_ID_KIT          => V_ID_KIT,
        P_ID_USER         => V_ID_USER,
        P_CANTIDAD        => 5, ---Cantidad a descontar
        P_ID_ENTREGA      => V_ID_ENTREGA
    );

    SELECT CANTIDAD_DISPONIBLE INTO V_STOCK_TEMPORAL
    FROM INVENTARIO WHERE ID_KIT = V_ID_KIT;

    IF V_STOCK_TEMPORAL <> V_STOCK_INICIAL - 1 THEN
        RAISE_APPLICATION_ERROR(-20991, 'No se observó el descuento temporal esperado.');
    END IF;
    DBMS_OUTPUT.PUT_LINE('Antes de ROLLBACK: entrega ' || V_ID_ENTREGA ||
                         '; inventario ' || V_STOCK_TEMPORAL);

    ROLLBACK TO PRUEBA_ATOMICIDAD_DEFENSA;

    SELECT CANTIDAD_DISPONIBLE INTO V_STOCK_FINAL
    FROM INVENTARIO WHERE ID_KIT = V_ID_KIT;
    SELECT COUNT(*) INTO V_CANTIDAD_ENTREGAS
    FROM ENTREGA WHERE ID_ENTREGA = V_ID_ENTREGA;

    IF V_STOCK_FINAL <> V_STOCK_INICIAL OR V_CANTIDAD_ENTREGAS <> 0 THEN
        RAISE_APPLICATION_ERROR(-20992, 'ROLLBACK no restauró entrega e inventario.');
    END IF;

    DBMS_OUTPUT.PUT_LINE('Después de ROLLBACK: la entrega no existe.');
    DBMS_OUTPUT.PUT_LINE('Inventario restaurado: ' || V_STOCK_FINAL);
    DBMS_OUTPUT.PUT_LINE('Prueba de atomicidad completada.');
EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK TO PRUEBA_ATOMICIDAD_DEFENSA;
        RAISE;
END;
/

/* FIN: el bloque de atomicidad deja la base sin cambios por la prueba. */
