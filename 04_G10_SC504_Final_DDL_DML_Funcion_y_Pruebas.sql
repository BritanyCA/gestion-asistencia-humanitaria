/* ============================================================
Proyecto Final SC504 LENGUAJES DE BASE DE DATOS 
GRUPO 10: Britany Mercedes Campos Aguilar
Facultad de Ingenieria en Sistemas de Computación
Propósito: Probar el registro, actualización y eliminación de una entrega usando
los procedimientos almacenados del proyecto. El trigger TR_ENTREGA_AUDITORIA 
debe registrar automáticamente las tres acciones.
SCRIPT 04
============================================================ */
CREATE OR REPLACE FUNCTION FN_EXISTENCIAS_KIT (
    P_ID_KIT IN INVENTARIO.ID_KIT%TYPE
)
RETURN NUMBER
IS
    V_CANTIDAD INVENTARIO.CANTIDAD_DISPONIBLE%TYPE;
BEGIN
    -- Busca la cantidad disponible para el kit indicado.
    SELECT CANTIDAD_DISPONIBLE
    INTO V_CANTIDAD
    FROM INVENTARIO
    WHERE ID_KIT = P_ID_KIT;

    RETURN V_CANTIDAD;
EXCEPTION
    -- Si todavía no hay inventario para el kit, devuelve cero.
    WHEN NO_DATA_FOUND THEN
        RETURN 0;
END;
/

/* Prueba la función antes de ejecutar las operaciones de entrega. */
SELECT FN_EXISTENCIAS_KIT(1) AS EXISTENCIAS
FROM DUAL;


SET SERVEROUTPUT ON;

/* datos de prueba*/
DECLARE
    V_NUM_CASO        CASO.NUM_CASO%TYPE;
    V_ID_USER         USUARIO.ID_USER%TYPE;
    V_ID_KIT          KIT_AYUDA.ID_KIT%TYPE;
BEGIN
    INSERT INTO CASO (ESTADO)
    VALUES ('ACTIVO')
    RETURNING NUM_CASO INTO V_NUM_CASO;

    INSERT INTO USUARIO (NOMBRE, ROL_SISTEMA, ESTADO)
    VALUES ('Usuario de prueba', 'DESARROLLADOR', 'ACTIVO')
    RETURNING ID_USER INTO V_ID_USER;

    INSERT INTO KIT_AYUDA (NOMBRE_KIT, TIPO, DESCRIPCION, ESTADO)
    VALUES ('Kit de prueba', 'ALIMENTACION', 'Registro para probar entregas', 'ACTIVO')
    RETURNING ID_KIT INTO V_ID_KIT;

    INSERT INTO INVENTARIO (ID_KIT, CANTIDAD_DISPONIBLE)
    VALUES (V_ID_KIT, 5);

    INSERT INTO BENEFICIARIO (NUM_CASO, CEDULA, NOMBRE, APELLIDO, ESTADO)
    VALUES (V_NUM_CASO, 'PRUEBA-FN-001', 'Beneficiario', 'Prueba', 'ACTIVO');

    COMMIT;
END;
/
/*
Bloque de prueba:
- Inserta una entrega por 1 unidad.
- Actualiza esa misma entrega a 2 unidades.
- Elimina la entrega.
- Comprueba que el inventario regrese a su cantidad inicial.
*/
DECLARE
    V_NUM_CASO           BENEFICIARIO.NUM_CASO%TYPE;
    V_ID_BENEFICIARIO    BENEFICIARIO.ID_BENEFICIARIO%TYPE;
    V_ID_KIT             INVENTARIO.ID_KIT%TYPE;
    V_ID_USER            USUARIO.ID_USER%TYPE;
    V_EXISTENCIA_INICIAL INVENTARIO.CANTIDAD_DISPONIBLE%TYPE;
    V_EXISTENCIA_ACTUAL  INVENTARIO.CANTIDAD_DISPONIBLE%TYPE;
    V_ID_ENTREGA         ENTREGA.ID_ENTREGA%TYPE;
BEGIN
     SELECT B.NUM_CASO,
           B.ID_BENEFICIARIO,
           I.ID_KIT,
           U.ID_USER,
           I.CANTIDAD_DISPONIBLE
    INTO   V_NUM_CASO,
           V_ID_BENEFICIARIO,
           V_ID_KIT,
           V_ID_USER,
           V_EXISTENCIA_INICIAL
    FROM BENEFICIARIO B
    JOIN INVENTARIO I
      ON I.CANTIDAD_DISPONIBLE >= 2
    JOIN KIT_AYUDA K
      ON K.ID_KIT = I.ID_KIT
    JOIN USUARIO U
      ON U.ID_USER = (SELECT MIN(ID_USER) FROM USUARIO)
    WHERE ROWNUM = 1;
  DBMS_OUTPUT.PUT_LINE('Existencia inicial: ' || V_EXISTENCIA_INICIAL);
    DBMS_OUTPUT.PUT_LINE('Kit utilizado: ' || V_ID_KIT);

    -- Registra una entrega de 1 unidad.
    SP_ENTREGA_INSERTAR(
        P_NUM_CASO        => V_NUM_CASO,
        P_ID_BENEFICIARIO => V_ID_BENEFICIARIO,
        P_ID_KIT          => V_ID_KIT,
        P_ID_USER         => V_ID_USER,
        P_CANTIDAD        => 1,
        P_ID_ENTREGA      => V_ID_ENTREGA
    );

    SELECT CANTIDAD_DISPONIBLE
    INTO V_EXISTENCIA_ACTUAL
    FROM INVENTARIO
    WHERE ID_KIT = V_ID_KIT;

    IF V_EXISTENCIA_ACTUAL <> V_EXISTENCIA_INICIAL - 1 THEN
        RAISE_APPLICATION_ERROR(-20031,
            'La existencia no disminuyó correctamente después de insertar.');
    END IF;
   DBMS_OUTPUT.PUT_LINE('INSERTAR: entrega ' || V_ID_ENTREGA ||
                         ', inventario actual ' || V_EXISTENCIA_ACTUAL);

    -- Actualiza la entrega de 1 a 2 unidades.
    SP_ENTREGA_ACTUALIZAR(
        P_ID_ENTREGA       => V_ID_ENTREGA,
        P_NUM_CASO         => V_NUM_CASO,
        P_ID_BENEFICIARIO  => V_ID_BENEFICIARIO,
        P_ID_KIT           => V_ID_KIT,
        P_ID_USER          => V_ID_USER,
        P_CANTIDAD         => 2
    );

    SELECT CANTIDAD_DISPONIBLE
    INTO V_EXISTENCIA_ACTUAL
    FROM INVENTARIO
    WHERE ID_KIT = V_ID_KIT;

    IF V_EXISTENCIA_ACTUAL <> V_EXISTENCIA_INICIAL - 2 THEN
        RAISE_APPLICATION_ERROR(-20032,
            'La existencia no se ajustó correctamente después de actualizar.');
    END IF;
     DBMS_OUTPUT.PUT_LINE('ACTUALIZAR: entrega ' || V_ID_ENTREGA ||
                         ', inventario actual ' || V_EXISTENCIA_ACTUAL);

    -- Elimina la entrega; el procedimiento devuelve las 2 unidades.
    SP_ENTREGA_ELIMINAR(V_ID_ENTREGA);

    SELECT CANTIDAD_DISPONIBLE
    INTO V_EXISTENCIA_ACTUAL
    FROM INVENTARIO
    WHERE ID_KIT = V_ID_KIT;

    IF V_EXISTENCIA_ACTUAL <> V_EXISTENCIA_INICIAL THEN
        RAISE_APPLICATION_ERROR(-20033,
            'El inventario no regresó a su cantidad inicial después de eliminar.');
    END IF;
    DBMS_OUTPUT.PUT_LINE('ELIMINAR: entrega ' || V_ID_ENTREGA);
    DBMS_OUTPUT.PUT_LINE('Existencia final: ' || V_EXISTENCIA_ACTUAL);
    DBMS_OUTPUT.PUT_LINE('Prueba completada correctamente.');

    -- Guarda el resultado: la entrega queda eliminada y la auditoría permanece.
    COMMIT;
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        ROLLBACK;
        RAISE_APPLICATION_ERROR(-20034,
            'Faltan datos relacionados o no hay un kit con al menos 2 unidades.');
    WHEN OTHERS THEN
        ROLLBACK;
        RAISE;
END;

/
/*
Consulta de verificación 1:
Debe mostrar el inventario del kit con la cantidad inicial restaurada.
*/
SELECT K.ID_KIT,
       K.NOMBRE_KIT,
       I.CANTIDAD_DISPONIBLE,
       I.FECHA_ACTUALIZACION
FROM INVENTARIO I
JOIN KIT_AYUDA K
  ON K.ID_KIT = I.ID_KIT
ORDER BY K.ID_KIT;

/*
Consulta de verificación 2:
Las últimas tres acciones deben mostrar INSERTAR, ACTUALIZAR y ELIMINAR.
DECODE agrega una descripción corta para cada acción. El trigger registra
estas acciones en AUDITORIA.
*/
SELECT ID_AUDITORIA,
       ID_REGISTRO,
       ACCION,
       DECODE(ACCION,
              'INSERTAR', 'Registro nuevo',
              'ACTUALIZAR', 'Cambio realizado',
              'ELIMINAR', 'Entrega eliminada',
              'Otra acción') AS TIPO_ACCION,
       FECHA,
       DESCRIPCION
FROM (
    SELECT ID_AUDITORIA,
           ID_REGISTRO,
           ACCION,
           FECHA,
           DESCRIPCION
    FROM AUDITORIA
    ORDER BY ID_AUDITORIA DESC
)
WHERE ROWNUM <= 3
ORDER BY ID_AUDITORIA;

SELECT COUNT(*) AS BENEFICIARIOS FROM BENEFICIARIO;
SELECT COUNT(*) AS INVENTARIO_CON_2_O_MAS
FROM INVENTARIO
WHERE CANTIDAD_DISPONIBLE >= 2;
SELECT COUNT(*) AS USUARIOS FROM USUARIO;

/* ============================================================
   PRUEBAS DE VALIDACIÓN DE ESTADOS EN LAS ENTREGAS

   Se comprueba que SP_ENTREGA_INSERTAR y SP_ENTREGA_ACTUALIZAR
   rechacen operaciones cuando el caso o el beneficiario están
   inactivos.

   También se verifica que los intentos rechazados no cambien
   el inventario ni agreguen entregas. El bloque termina con
   ROLLBACK para deshacer los datos temporales de la prueba.

   Resultado esperado:
   - Caso inactivo: se bloquean la inserción y la actualización.
   - Beneficiario inactivo: se bloquean ambas operaciones y se
     indica que debe contactar a ACNUR.
   - Inventario y entregas: sin cambios por los intentos rechazados.
   ============================================================ */
SET SERVEROUTPUT ON;

DECLARE
    V_NUM_CASO        CASO.NUM_CASO%TYPE;
    V_ID_BENEFICIARIO BENEFICIARIO.ID_BENEFICIARIO%TYPE;
    V_ID_KIT          INVENTARIO.ID_KIT%TYPE;
    V_ID_USER         USUARIO.ID_USER%TYPE;
    V_EXISTENCIA_INI  INVENTARIO.CANTIDAD_DISPONIBLE%TYPE;
    V_EXISTENCIA_FIN  INVENTARIO.CANTIDAD_DISPONIBLE%TYPE;
    V_ID_ENTREGA      ENTREGA.ID_ENTREGA%TYPE;
    V_ENTREGAS_INI    NUMBER;
    V_ENTREGAS_FIN    NUMBER;
    V_CANTIDAD_FINAL  ENTREGA.CANTIDAD%TYPE;
BEGIN
    SAVEPOINT PRUEBA_ESTADOS;

    -- Busca datos activos y un kit con unidades suficientes.
    SELECT C.NUM_CASO,
           B.ID_BENEFICIARIO,
           I.ID_KIT,
           U.ID_USER,
           I.CANTIDAD_DISPONIBLE
    INTO   V_NUM_CASO,
           V_ID_BENEFICIARIO,
           V_ID_KIT,
           V_ID_USER,
           V_EXISTENCIA_INI
    FROM CASO C
    JOIN BENEFICIARIO B
      ON B.NUM_CASO = C.NUM_CASO
    JOIN INVENTARIO I
      ON I.CANTIDAD_DISPONIBLE >= 2
    JOIN USUARIO U
      ON U.ESTADO = 'ACTIVO'
    WHERE C.ESTADO = 'ACTIVO'
      AND B.ESTADO = 'ACTIVO'
      AND ROWNUM = 1;

    SELECT COUNT(*)
    INTO V_ENTREGAS_INI
    FROM ENTREGA;

    -- Crea una entrega válida temporal para probar las actualizaciones.
    SP_ENTREGA_INSERTAR(
        V_NUM_CASO,
        V_ID_BENEFICIARIO,
        V_ID_KIT,
        V_ID_USER,
        1,
        V_ID_ENTREGA
    );

    -- Caso inactivo: deben fallar INSERTAR y ACTUALIZAR.
    UPDATE CASO
    SET ESTADO = 'INACTIVO'
    WHERE NUM_CASO = V_NUM_CASO;

    BEGIN
        SP_ENTREGA_INSERTAR(
            V_NUM_CASO, V_ID_BENEFICIARIO, V_ID_KIT, V_ID_USER, 1, V_ID_ENTREGA
        );
        RAISE_APPLICATION_ERROR(-20041, 'No se bloqueó la inserción con caso inactivo.');
    EXCEPTION
        WHEN OTHERS THEN
            IF SQLCODE = -20015 THEN
                DBMS_OUTPUT.PUT_LINE('Correcto: inserción bloqueada por caso inactivo.');
            ELSE
                RAISE;
            END IF;
    END;

    BEGIN
        SP_ENTREGA_ACTUALIZAR(
            V_ID_ENTREGA, V_NUM_CASO, V_ID_BENEFICIARIO,
            V_ID_KIT, V_ID_USER, 2
        );
        RAISE_APPLICATION_ERROR(-20042, 'No se bloqueó la actualización con caso inactivo.');
    EXCEPTION
        WHEN OTHERS THEN
            IF SQLCODE = -20028 THEN
                DBMS_OUTPUT.PUT_LINE('Correcto: actualización bloqueada por caso inactivo.');
            ELSE
                RAISE;
            END IF;
    END;

    -- Reactiva el caso y desactiva el beneficiario.
    UPDATE CASO
    SET ESTADO = 'ACTIVO'
    WHERE NUM_CASO = V_NUM_CASO;

    UPDATE BENEFICIARIO
    SET ESTADO = 'INACTIVO'
    WHERE ID_BENEFICIARIO = V_ID_BENEFICIARIO;

    -- Beneficiario inactivo: deben fallar INSERTAR y ACTUALIZAR.
    BEGIN
        SP_ENTREGA_INSERTAR(
            V_NUM_CASO, V_ID_BENEFICIARIO, V_ID_KIT, V_ID_USER, 1, V_ID_ENTREGA
        );
        RAISE_APPLICATION_ERROR(-20043, 'No se bloqueó la inserción con beneficiario inactivo.');
    EXCEPTION
        WHEN OTHERS THEN
            IF SQLCODE = -20016 THEN
                DBMS_OUTPUT.PUT_LINE(
                    'Correcto: inserción bloqueada; el beneficiario debe contactar a ACNUR.'
                );
            ELSE
                RAISE;
            END IF;
    END;

    BEGIN
        SP_ENTREGA_ACTUALIZAR(
            V_ID_ENTREGA, V_NUM_CASO, V_ID_BENEFICIARIO,
            V_ID_KIT, V_ID_USER, 2
        );
        RAISE_APPLICATION_ERROR(-20044, 'No se bloqueó la actualización con beneficiario inactivo.');
    EXCEPTION
        WHEN OTHERS THEN
            IF SQLCODE = -20029 THEN
                DBMS_OUTPUT.PUT_LINE(
                    'Correcto: actualización bloqueada; el beneficiario debe contactar a ACNUR.'
                );
            ELSE
                RAISE;
            END IF;
    END;

    -- Confirma que los intentos rechazados no alteraron el inventario
    -- ni agregaron entregas. Solo queda la entrega temporal válida.
    SELECT CANTIDAD_DISPONIBLE
    INTO V_EXISTENCIA_FIN
    FROM INVENTARIO
    WHERE ID_KIT = V_ID_KIT;

    SELECT COUNT(*)
    INTO V_ENTREGAS_FIN
    FROM ENTREGA;

    SELECT CANTIDAD
    INTO V_CANTIDAD_FINAL
    FROM ENTREGA
    WHERE ID_ENTREGA = V_ID_ENTREGA;

    IF V_EXISTENCIA_FIN <> V_EXISTENCIA_INI - 1
       OR V_ENTREGAS_FIN <> V_ENTREGAS_INI + 1
       OR V_CANTIDAD_FINAL <> 1 THEN
        RAISE_APPLICATION_ERROR(-20045, 'La prueba detectó un cambio inesperado en inventario o entrega.');
    END IF;

    DBMS_OUTPUT.PUT_LINE('Correcto: inventario y entrega no cambiaron por los intentos rechazados.');
    DBMS_OUTPUT.PUT_LINE('Pruebas de estados completadas.');

    -- Deshace también la entrega temporal y los cambios de estado.
    ROLLBACK TO PRUEBA_ESTADOS;

EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK TO PRUEBA_ESTADOS;
        RAISE;
END;
/

/*Final del script*/