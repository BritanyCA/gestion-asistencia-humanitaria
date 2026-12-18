/* =====================================================================
   SC504 G10 · Script 07: concurrencia de inventario con dos sesiones
   Estudiante: Britany Mercedes Campos Aguilar

   OBJETIVO
   Confirmar que dos entregas simultáneas del mismo kit no descuentan más
   unidades que las disponibles. La prueba usa dos casos distintos para que
   las sesiones compitan por la fila de INVENTARIO del mismo kit.

   IMPORTANTE
   - Conéctese como PROY_SC504 en DOS hojas/sesiones de SQL Developer.
   ===================================================================== */
SET SERVEROUTPUT ON;

/* 1. Elija dos filas con el MISMO ID_KIT y NUM_CASO diferentes. */
SELECT *
FROM (
    SELECT C.NUM_CASO,
           B.ID_BENEFICIARIO,
           B.NOMBRE,
           B.APELLIDO,
           I.ID_KIT,
           K.NOMBRE_KIT,
           I.CANTIDAD_DISPONIBLE
    FROM CASO C
    JOIN BENEFICIARIO B ON B.NUM_CASO = C.NUM_CASO
    JOIN INVENTARIO I ON I.CANTIDAD_DISPONIBLE > 0
    JOIN KIT_AYUDA K ON K.ID_KIT = I.ID_KIT AND K.ESTADO = 'ACTIVO'
    WHERE C.ESTADO = 'ACTIVO'
      AND B.ESTADO = 'ACTIVO'
    ORDER BY I.CANTIDAD_DISPONIBLE DESC, I.ID_KIT, C.NUM_CASO
)
WHERE ROWNUM <= 20;

SELECT ID_USER, NOMBRE
FROM USUARIO
WHERE ESTADO = 'ACTIVO'
ORDER BY ID_USER;

/* 2. En CADA hoja, ejecute estas DEFINE. */
DEFINE NUM_CASO_1 = 31
DEFINE ID_BENEFICIARIO_1 = 32
DEFINE NUM_CASO_2 = 30
DEFINE ID_BENEFICIARIO_2 = 30
DEFINE ID_KIT_CONCURRENCIA = 21
DEFINE ID_USER_CONCURRENCIA = 25

/* 3. SESIÓN 1: ejecute primero la declaración del bind y luego el bloque.
      No haga COMMIT hasta que la sesión 2 esté esperando en SP_ENTREGA_INSERTAR.
*/
VARIABLE B_ID_ENTREGA NUMBER;

DECLARE
    V_STOCK     INVENTARIO.CANTIDAD_DISPONIBLE%TYPE;
    V_CANTIDAD  ENTREGA.CANTIDAD%TYPE;
    V_ID        ENTREGA.ID_ENTREGA%TYPE;
BEGIN
    SELECT CANTIDAD_DISPONIBLE
    INTO V_STOCK
    FROM INVENTARIO
    WHERE ID_KIT = &ID_KIT_CONCURRENCIA;

    V_CANTIDAD := TRUNC(V_STOCK / 2) + 1;

    SP_ENTREGA_INSERTAR(
        P_NUM_CASO        => &NUM_CASO_1,
        P_ID_BENEFICIARIO => &ID_BENEFICIARIO_1,
        P_ID_KIT          => &ID_KIT_CONCURRENCIA,
        P_ID_USER         => &ID_USER_CONCURRENCIA,
        P_CANTIDAD        => V_CANTIDAD,
        P_ID_ENTREGA      => V_ID
    );

    :B_ID_ENTREGA := V_ID;
    DBMS_OUTPUT.PUT_LINE('Sesión 1: entrega pendiente ' || V_ID);
    DBMS_OUTPUT.PUT_LINE('Cantidad solicitada: ' || V_CANTIDAD);
    DBMS_OUTPUT.PUT_LINE('Existencias tras la operación: ' ||
                         FN_EXISTENCIAS_KIT(&ID_KIT_CONCURRENCIA));
END;
-- COMMIT; Ejecutar cuando la sesion 2 este esperando
/

/* 4. SESIÓN 2: ejecute mientras la sesión 1 sigue sin COMMIT.
      Esta hoja espera. Después del COMMIT de la sesión 1, debe imprimir -20013.
*/
DECLARE
    V_STOCK       INVENTARIO.CANTIDAD_DISPONIBLE%TYPE;
    V_CANTIDAD    ENTREGA.CANTIDAD%TYPE;
    V_ID          ENTREGA.ID_ENTREGA%TYPE;
    V_RECHAZADO   BOOLEAN := FALSE;
BEGIN
    SELECT CANTIDAD_DISPONIBLE
    INTO V_STOCK
    FROM INVENTARIO
    WHERE ID_KIT = &ID_KIT_CONCURRENCIA;

    V_CANTIDAD := TRUNC(V_STOCK / 2) + 1;

    BEGIN
        SP_ENTREGA_INSERTAR(
            P_NUM_CASO        => &NUM_CASO_2,
            P_ID_BENEFICIARIO => &ID_BENEFICIARIO_2,
            P_ID_KIT          => &ID_KIT_CONCURRENCIA,
            P_ID_USER         => &ID_USER_CONCURRENCIA,
            P_CANTIDAD        => V_CANTIDAD,
            P_ID_ENTREGA      => V_ID
        );
    EXCEPTION
        WHEN OTHERS THEN
            IF SQLCODE = -20013 THEN
                V_RECHAZADO := TRUE;
                DBMS_OUTPUT.PUT_LINE(
                    'Correcto: sesión 2 rechazada por existencias insuficientes (-20013).'
                );
            ELSE
                RAISE;
            END IF;
    END;

    IF NOT V_RECHAZADO THEN
        ROLLBACK;
        RAISE_APPLICATION_ERROR(-20993,
            'La sesión 2 fue aceptada; revise los IDs y el inventario.');
    END IF;

    ROLLBACK; -- libera los bloqueos que obtuvo esta sesión
EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK;
        RAISE;
END;
/

/* 5. Vuelva a la SESIÓN 1 y ejecute COMMIT después de iniciar el bloque E2.
      Cuando E2 finalice con -20013, ejecute esta limpieza en la sesión 1.
      Usa el ID guardado en :B_ID_ENTREGA; restaura el inventario mediante el
      procedimiento y deja evidencia de INSERTAR y ELIMINAR en AUDITORIA.
*/
BEGIN
    SP_ENTREGA_ELIMINAR(:B_ID_ENTREGA);
    COMMIT;
    DBMS_OUTPUT.PUT_LINE('Limpieza completada; inventario restaurado.');
END;
/

/* 6. Verifique el saldo y las dos acciones más recientes de auditoría. */
SELECT ID_KIT, CANTIDAD_DISPONIBLE, FECHA_ACTUALIZACION
FROM INVENTARIO
WHERE ID_KIT = &ID_KIT_CONCURRENCIA;

SELECT *
FROM (
    SELECT ID_AUDITORIA, ID_REGISTRO, ACCION, FECHA, DESCRIPCION
    FROM AUDITORIA
    ORDER BY ID_AUDITORIA DESC
)
WHERE ROWNUM <= 10;


--Validación de que haya quedado la entrega realizada
SELECT id_entrega, num_caso, id_beneficiario, id_kit, cantidad
FROM entrega
WHERE id_entrega = 290; --cambiar segun el resultado del script

--Cantidad en inventario
SELECT id_kit, cantidad_disponible
FROM inventario
WHERE id_kit = 21;


--Validacion que no haya generado la entrega EJECUTAR en sesion 2
SELECT id_entrega, num_caso, id_beneficiario, id_kit, cantidad
FROM entrega
WHERE num_caso = 30
  AND id_beneficiario = 30
  AND id_kit = 21;
  
--Eliminar la entrega creada
BEGIN
    SP_ENTREGA_ELIMINAR(290);--validar que sea el numero de entrega correcto
    COMMIT;
    DBMS_OUTPUT.PUT_LINE('Entrega de prueba eliminada.');
END;
/

--Valida inventario
SELECT id_kit, cantidad_disponible
FROM inventario
WHERE id_kit = 21;

--validar si existe la entrega
SELECT id_entrega
FROM entrega
WHERE id_entrega = 290;--validar numero de entrega

/
/* FIN DEL SCRIPT 07 */