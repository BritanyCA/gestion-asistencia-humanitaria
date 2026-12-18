/* ============================================================
Proyecto Final SC504 LENGUAJES DE BASE DE DATOS 
GRUPO 10: Britany Mercedes Campos Aguilar
Facultad de Ingenieria en Sistemas de Computación
Propósito: Crear procedimientos almacenados para las operaciones CRUD
SCRIPT 03
============================================================ */


/*Tabla CASO CREACION DE PROCEDIMIENTOS
1. Procedimiento para registrar un caso, se genera el # caso automaticamente*/

CREATE OR REPLACE PROCEDURE SP_CASO_INSERTAR(
--Datos que el programa envia para guardar #caso.
        P_FECHA_INGRESO IN CASO.FECHA_INGRESO%TYPE,
        P_ESTADO        IN CASO.ESTADO%TYPE,
--Salida donde se devolverá el #caso
        P_NUM_CASO      OUT CASO.NUM_CASO%TYPE
)
AS 
BEGIN
--Guarda la fecha y el estado en la tabla CASO.
        INSERT INTO CASO(FECHA_INGRESO, ESTADO)
        VALUES(P_FECHA_INGRESO, P_ESTADO)
        
        --Trae el #caso generado
        RETURNING NUM_CASO INTO P_NUM_CASO;
END;
/
/*2. Procedimiento para listar los casos devuelve todas las filas cuando se 
solicite la información*/

CREATE OR REPLACE PROCEDURE SP_CASO_LISTAR (
        P_RESULTADO OUT SYS_REFCURSOR
)
AS
BEGIN
--Prepara los datos qeue se devolverán al programa.
        OPEN P_RESULTADO FOR
            SELECT 
                NUM_CASO,
                --Agrega el 0 al lado izquierdo para cumplir 
                --el formato del caso "00#"
                LPAD(TO_CHAR(NUM_CASO),3,'0') AS NUM_CASO_MOSTRAR,
                FECHA_INGRESO,
                ESTADO
            FROM CASO
            ORDER BY NUM_CASO;
END;
/

/*3. Procedimiento para actualizar un caso, busca el #caso , sino 
lo encuentra muestra msj de error*/

CREATE OR REPLACE PROCEDURE SP_CASO_ACTUALIZAR(
        P_NUM_CASO       IN CASO.NUM_CASO%TYPE,
        P_FECHA_INGRESO  IN CASO.FECHA_INGRESO%TYPE,
        P_ESTADO         IN CASO.ESTADO%TYPE
)
AS
BEGIN
--Modifica solo la fila que tenga el #caso recibido
        UPDATE CASO
        SET FECHA_INGRESO = P_FECHA_INGRESO,
            ESTADO = P_ESTADO
        WHERE NUM_CASO = P_NUM_CASO;
        
--SQL%ROWCOUNT indica cuántas filas se actualizaron.
-- Si devuelve 0, el # no existe.
        IF SQL%ROWCOUNT = 0 THEN
            RAISE_APPLICATION_ERROR(
                -20001,
            'Número de caso inexistente.'
            );
        END IF;
END;
/

/*4. Procedimiento para eliminar un caso, sino existe muestra un msj, si tiene 
datos de la mano como auditorias o entregas además, algún grupo familiar hacemos 
que no se pueda eliminar.*/

CREATE OR REPLACE PROCEDURE SP_CASO_ELIMINAR(
        P_NUM_CASO IN CASO.NUM_CASO%TYPE
)
AS
BEGIN
        --Intenta eliminar el caso
        DELETE FROM CASO
        WHERE NUM_CASO = P_NUM_CASO;
        
        --Si no se eliminó ninguna fila, el caso no existe.
        IF SQL%ROWCOUNT = 0 THEN
        RAISE_APPLICATION_ERROR(
                -20002,
            'Número de caso inexistente.'
            );
        END IF;
EXCEPTION
--Esta excepción revisa si ocurrió un error durante la eliminación
        WHEN OTHERS THEN
        -- El error -2292 ocurre cuando otra tabla todavía referencia en
        -- este caso mediante una clave foránea.
                IF SQLCODE= -2292 THEN
                    RAISE_APPLICATION_ERROR(
                        -20003,
                        'No se puede eliminar el caso porque tiene registros relacionados.'
                        );
                ELSE
                --Si es otro error, lo vuelve a mostrar sin ocultar
                    RAISE;
                END IF;
END;
/

/*VERIFICACION muestra los procedimientos creados en la tabla CASOS*/
SELECT OBJECT_NAME, STATUS
FROM USER_OBJECTS
WHERE OBJECT_TYPE ='PROCEDURE'
    AND OBJECT_NAME LIKE 'SP_CASO_%'
ORDER BY OBJECT_NAME;

/* ============================================================
   PROCEDIMIENTOS CRUD PARA LA TABLA VULNERABILIDAD

   Permiten registrar, listar, actualizar y eliminar CATEGORIAS
   de la aplicación.
   ============================================================ */
   
--1. Procedimiento para registrar categorias

CREATE OR REPLACE PROCEDURE SP_VULNERABILIDAD_INSERTAR(
        P_TIPO          IN VULNERABILIDAD.TIPO%TYPE,
        P_DESCRIPCION   IN VULNERABILIDAD.DESCRIPCION%TYPE,
        --OUT significa que el procedimiento devuelve ese dato.
        P_ID_VULNERABILIDAD OUT VULNERABILIDAD.ID_VULNERABILIDAD%TYPE
)
AS
BEGIN 
--Guarda el tipo y la descripción recibidos.
--No se incluye el ID porque se genera automáticamente
        INSERT INTO VULNERABILIDAD(TIPO, DESCRIPCION)
        VALUES(P_TIPO, P_DESCRIPCION)
        
--Despues del INSERT guarda el ID creado en el parámetro OUT
        RETURNING ID_VULNERABILIDAD INTO P_ID_VULNERABILIDAD;
END;
/

--2.Procedimiento para listar categorias

CREATE OR REPLACE PROCEDURE SP_VULNERABILIDAD_LISTAR(
--Es un cursor de salida, devuelve los datos varias filas.
      P_RESULTADO OUT SYS_REFCURSOR
)
AS
BEGIN
    --Abre el resultado de la consulta y muestra en P_Resultado
    OPEN P_RESULTADO FOR
            SELECT ID_VULNERABILIDAD,
                   TIPO,
                   DESCRIPCION
            FROM VULNERABILIDAD
            ORDER BY ID_VULNERABILIDAD;
--Este SELECT será llamado por Python más adelante
--para recibir las lista de categorías.
END;
/

--3.Procedimiento para actualizar categorias 

CREATE OR REPLACE PROCEDURE SP_VULNERABILIDAD_ACTUALIZAR (
        P_ID_VULNERABILIDAD IN VULNERABILIDAD.ID_VULNERABILIDAD%TYPE,
        P_TIPO              IN VULNERABILIDAD.TIPO%TYPE,
        P_DESCRIPCION       IN VULNERABILIDAD.DESCRIPCION%TYPE
)
AS
BEGIN
--Cambia solo la fila cuyo ID coincide con el recibido.
        UPDATE VULNERABILIDAD
        SET TIPO= P_TIPO,
            DESCRIPCION = P_DESCRIPCION
        WHERE ID_VULNERABILIDAD = P_ID_VULNERABILIDAD;

        --SQL%ROWCOUNT indica cuántas filas afectó el UPDATE.
        --Si es 0, significa que no se encontró ese ID
        IF SQL%ROWCOUNT = 0 THEN
            --Muestra el error 
            RAISE_APPLICATION_ERROR(
                -20011,
                'No existe la categoría indicada'
                );
        END IF;
END;
/
--3. Procedimiento de borrar categoría, valida que exista y si tiene alguna relación
--con otras tablas.

CREATE OR REPLACE PROCEDURE SP_VULNERABILIDAD_ELIMINAR(
        P_ID_VULNERABILIDAD IN VULNERABILIDAD.ID_VULNERABILIDAD%TYPE
)
AS
BEGIN
        --Intenta eliminar la categoría recibida
        DELETE FROM VULNERABILIDAD
        WHERE ID_VULNERABILIDAD = P_ID_VULNERABILIDAD;
        --Si no se borra la fila no existe el ID
        IF SQL%ROWCOUNT = 0 THEN
            --Muestra el error 
            RAISE_APPLICATION_ERROR(
                -20012,
                'No existe la categoría indicada'
                );
        END IF;
EXCEPTION
        --Excepción mientras se intenta el Delete
        WHEN OTHERS THEN
        --SQLCODE contiene el numero de error de Oracle
        --2292 significa que otra tabla todavía utiliza esta categoría.
        IF SQLCODE= -2292 THEN
            RAISE_APPLICATION_ERROR(
                -20013,
                'No se puede eliminar: La categoría está asignada a casos existentes'
                );
        ELSE
         -- Si el error es distinto, se vuelve a mostrar para revisarlo.
            RAISE;
        END IF;
END;
/

/*VERIFICACION muestra los procedimientos creados en la tabla VULNERABILIDAD*/
SELECT OBJECT_NAME, STATUS
FROM USER_OBJECTS
WHERE OBJECT_TYPE = 'PROCEDURE'
    AND OBJECT_NAME LIKE 'SP_VULNERABILIDAD_%'
ORDER BY OBJECT_NAME;
            
/* ============================================================
   PROCEDIMIENTOS CRUD PARA LA TABLA USUARIO

   Permiten registrar, listar, actualizar y eliminar usuarios
   de la aplicación.
   ============================================================ */

--1. Procedimiento para registrar un ususario 

CREATE OR REPLACE PROCEDURE SP_USUARIO_INSERTAR(
        P_NOMBRE      IN USUARIO.NOMBRE%TYPE,
        P_ROL_SISTEMA IN USUARIO.ROL_SISTEMA%TYPE,
        P_ESTADO      IN USUARIO.ESTADO%TYPE,
        P_ID_USER OUT USUARIO.ID_USER%TYPE
)
AS
BEGIN
--Guarda los datos recibidos.
--ID_User se omite porque se genera automáticamente
        INSERT INTO USUARIO (NOMBRE, ROL_SISTEMA, ESTADO)
        VALUES(P_NOMBRE, P_ROL_SISTEMA, P_ESTADO)
        
        --Devuelve el identificador generado
        RETURNING ID_USER INTO P_ID_USER;
END;
/

--2. Procedimiento Listar Usuarios devuelve los datos para que la app los muestre
CREATE OR REPLACE PROCEDURE SP_USUARIO_LISTAR(

    P_RESULTADO OUT SYS_REFCURSOR
--SYS_REFCURSOR permite entregar varias filas como resultado.
)
AS
BEGIN
    OPEN P_RESULTADO FOR
        SELECT ID_USER,
               NOMBRE,
               ROL_SISTEMA,
               ESTADO
        FROM USUARIO
        ORDER BY ID_USER;
END;
/

--3. Procedimiento para actualizar usuario

CREATE OR REPLACE PROCEDURE SP_USUARIO_ACTUALIZAR(

    P_ID_USER      IN USUARIO.ID_USER%TYPE,
    P_NOMBRE       IN USUARIO.NOMBRE%TYPE,
    P_ROL_SISTEMA  IN USUARIO.ROL_SISTEMA%TYPE,
    P_ESTADO       IN USUARIO.ESTADO%TYPE
)
AS
BEGIN
  -- Modifica solo el usuario cuyo ID coincide con el recibido.
      UPDATE USUARIO
      SET NOMBRE = P_NOMBRE,
          ROL_SISTEMA = P_ROL_SISTEMA,
          ESTADO = P_ESTADO
      WHERE ID_USER = P_ID_USER;
      
       -- SQL%ROWCOUNT indica cuántas filas modificó el UPDATE.
        -- Si es 0, no se encontró el usuario.
        IF SQL%ROWCOUNT = 0 THEN
            RAISE_APPLICATION_ERROR(
                -20021,
                'No existe el usuario indicado.'
            );
        END IF;
END;

/
--4.Procedimiento para eliminar ususarios

CREATE OR REPLACE PROCEDURE SP_USUARIO_ELIMINAR(
    P_ID_USER IN USUARIO.ID_USER%TYPE
)
AS
BEGIN
--Intenta eliminar el usuario indicado
    DELETE FROM USUARIO
    WHERE ID_USER = P_ID_USER;

--Si no se elimina el usuario no existe
    IF SQL%ROWCOUNT = 0 THEN
        RAISE_APPLICATION_ERROR(
            -20022,
            'El usuario no existe'
    );
    END IF;

EXCEPTION
    WHEN OTHERS THEN
    -- El error -2292 significa que otra tabla aún utiliza
    -- este usuario como referencia.
        IF SQLCODE = -2292 THEN
            RAISE_APPLICATION_ERROR(
                -20023,
                'No se puede eliminar el usuario'
        );
        ELSE
        --Muestra cualquier otro error para poder revisarlo
            RAISE;
        END IF;
END;
/
/*VERIFICACION muestra los procedimientos creados en la tabla USUARIO*/
    
SELECT OBJECT_NAME, STATUS
FROM USER_OBJECTS
WHERE OBJECT_TYPE = 'PROCEDURE'
    AND OBJECT_NAME LIKE 'SP_USUARIO_%'
ORDER BY OBJECT_NAME;       

/* ============================================================
   PROCEDIMIENTOS CRUD PARA LA TABLA KIT_AYUDA
    
    Permiten registrar, listar, actualizar y eliminar de la aplicación.
    
   ============================================================ */
   
--1. Registrar Tipo de Kit

CREATE OR REPLACE PROCEDURE SP_KIT_AYUDA_INSERTAR(
        P_NOMBRE_KIT       IN KIT_AYUDA.NOMBRE_KIT%TYPE,
        P_TIPO             IN KIT_AYUDA.TIPO%TYPE,
        P_DESCRIPCION      IN KIT_AYUDA.DESCRIPCION%TYPE,
        P_ESTADO           IN KIT_AYUDA.ESTADO%TYPE,
        P_ID_KIT           OUT KIT_AYUDA.ID_KIT%TYPE
)
AS
BEGIN
    --Guarda los datos del kit
    --Id no se incluye se genera automáticamente.
    
    INSERT INTO KIT_AYUDA(
            NOMBRE_KIT,
            TIPO,
            DESCRIPCION,
            ESTADO
            )
    VALUES(
            P_NOMBRE_KIT,
            P_TIPO,
            P_DESCRIPCION,
            P_ESTADO
    )
    RETURNING ID_KIT INTO P_ID_KIT;
END;
/

--2. Procedimiento para listar los tipos de kit
CREATE OR REPLACE PROCEDURE SP_KIT_AYUDA_LISTAR(
    P_RESULTADO OUT SYS_REFCURSOR
)
AS
BEGIN
--Abre el resultado de la consulta y lo entrega en P_Resultado
    OPEN P_RESULTADO FOR
        SELECT ID_KIT,
               NOMBRE_KIT,
               TIPO,
               DESCRIPCION,
               ESTADO
        FROM KIT_AYUDA
        ORDER BY ID_KIT;
END;
/

--3. Procedimiento para actualizar el tipo de kit

CREATE OR REPLACE PROCEDURE SP_KIT_AYUDA_ACTUALIZAR(

    P_ID_KIT        IN KIT_AYUDA.ID_KIT%TYPE,
    P_NOMBRE_KIT        IN KIT_AYUDA.NOMBRE_KIT%TYPE,
    P_TIPO          IN KIT_AYUDA.TIPO%TYPE,
    P_DESCRIPCION   IN KIT_AYUDA.DESCRIPCION%TYPE,
    P_ESTADO        IN KIT_AYUDA.ESTADO%TYPE
)
AS
BEGIN
--Modifica únicamente el registro cuyo Id coincide
    UPDATE KIT_AYUDA
    SET NOMBRE_KIT = P_NOMBRE_KIT,
        TIPO= P_TIPO,
        DESCRIPCION = P_DESCRIPCION,
        ESTADO = P_ESTADO
    WHERE ID_KIT = P_ID_KIT;
     -- SQL%ROWCOUNT indica cuántas filas modificó el UPDATE.
     -- Si es 0, no se encontró el ID indicado.
     IF SQL%ROWCOUNT = 0 THEN
        RAISE_APPLICATION_ERROR(
            -20031,
            'No existe el Kit indicado'
            );
    END IF;
END;
/

--4. Procedimiento de Eliminar kit
CREATE OR REPLACE PROCEDURE SP_KIT_AYUDA_ELIMINAR(
    P_ID_KIT IN KIT_AYUDA.ID_KIT%TYPE
)
AS
BEGIN
    --Intenta borrar el kit indicado
    DELETE FROM KIT_AYUDA
    WHERE ID_KIT = P_ID_KIT;
    --Si no se eliminó, el ID no existe
    IF SQL%ROWCOUNT = 0 THEN
        RAISE_APPLICATION_ERROR(
            -20032,
            'No existe el tipo de kit indicado.'
            );
    END IF;

EXCEPTION
    WHEN OTHERS THEN
        --El error -2292 ocurre si Inventario o Entrega tienen referencia al kit
        IF SQLCODE = -2292 THEN
            RAISE_APPLICATION_ERROR(
                -20033,
                'No se puede eliminar, hay datos relacionados con otras tablas'
                );
        ELSE
            --Vuelve a mostrar cualquier otro error
            RAISE;
        END IF;
END;
/

 /*VERIFICACION muestra los procedimientos creados en la tabla KIT_AYUDA*/   
 SELECT OBJECT_NAME, STATUS
FROM USER_OBJECTS
WHERE OBJECT_TYPE = 'PROCEDURE'
  AND REGEXP_LIKE(OBJECT_NAME, '^SP_KIT_AYUDA_')
ORDER BY OBJECT_NAME;

/* ============================================================
   PROCEDIMIENTOS CRUD PARA LA TABLA BENEFICIARIOS
    
 Depende de CASO y VULNERABILIDAD.
   ID_VULNERABILIDAD puede quedar vacío, según el modelo físico.
    
   ============================================================ */

CREATE OR REPLACE PROCEDURE SP_BENEFICIARIO_INSERTAR (
    P_NUM_CASO          IN BENEFICIARIO.NUM_CASO%TYPE,
    P_ID_VULNERABILIDAD IN BENEFICIARIO.ID_VULNERABILIDAD%TYPE,
    P_CEDULA            IN BENEFICIARIO.CEDULA%TYPE,
    P_NOMBRE            IN BENEFICIARIO.NOMBRE%TYPE,
    P_APELLIDO          IN BENEFICIARIO.APELLIDO%TYPE,
    P_DIRECCION         IN BENEFICIARIO.DIRECCION%TYPE,
    P_FECHA_NACIMIENTO  IN BENEFICIARIO.FECHA_NACIMIENTO%TYPE,
    P_ESTADO            IN BENEFICIARIO.ESTADO%TYPE,
    P_ID_BENEFICIARIO   OUT BENEFICIARIO.ID_BENEFICIARIO%TYPE
)
AS
BEGIN
    IF P_FECHA_NACIMIENTO IS NULL THEN
        RAISE_APPLICATION_ERROR(-20046, 'La fecha de nacimiento es obligatoria.');
    ELSIF TRUNC(P_FECHA_NACIMIENTO) > TRUNC(SYSDATE) THEN
        RAISE_APPLICATION_ERROR(-20047, 'La fecha de nacimiento no puede ser futura.');
    END IF;

    -- TRIM elimina espacios al inicio y al final.
    -- También evita registrar nombres compuestos solo por espacios.
    IF TRIM(P_NOMBRE) IS NULL OR TRIM(P_APELLIDO) IS NULL THEN
        RAISE_APPLICATION_ERROR(
            -20041,
            'El nombre y el apellido son obligatorios.'
        );
    END IF;
    
       -- Guarda los datos recibidos.
    -- ID_BENEFICIARIO se omite porque Oracle lo genera.
    INSERT INTO BENEFICIARIO (
        NUM_CASO,
        ID_VULNERABILIDAD,
        CEDULA,
        NOMBRE,
        APELLIDO,
        DIRECCION,
        FECHA_NACIMIENTO,
        ESTADO
    )
    VALUES (
        P_NUM_CASO,
        P_ID_VULNERABILIDAD,
        P_CEDULA,
        P_NOMBRE,
        P_APELLIDO,
        P_DIRECCION,
        P_FECHA_NACIMIENTO,
        P_ESTADO
    )
    RETURNING ID_BENEFICIARIO INTO P_ID_BENEFICIARIO;
EXCEPTION
    -- CEDULA tiene una regla UNIQUE. Este mensaje aparece
    -- cuando se intenta registrar una cédula ya existente.
    WHEN DUP_VAL_ON_INDEX THEN
        RAISE_APPLICATION_ERROR(
            -20042,
            'Ya existe un beneficiario con esa identificación.'
        );
END;
/
--2. Procedimiento listar beneficiarios

CREATE OR REPLACE PROCEDURE SP_BENEFICIARIO_LISTAR (
    P_RESULTADO OUT SYS_REFCURSOR
)
AS
BEGIN
    -- Abre una consulta y devuelve sus filas mediante P_RESULTADO.
    OPEN P_RESULTADO FOR
        SELECT
        B.ID_BENEFICIARIO,
            B.NUM_CASO,
            LPAD(TO_CHAR(B.NUM_CASO), 3, '0') AS NUM_CASO_MOSTRAR,
            B.ID_VULNERABILIDAD,

            -- Si no hay vulnerabilidad asignada, muestra ese mensaje.
            CASE
                WHEN B.ID_VULNERABILIDAD IS NULL
                    THEN 'No clasificado'
                ELSE V.TIPO
            END AS TIPO_VULNERABILIDAD,
            B.CEDULA,
            B.NOMBRE,
            B.APELLIDO,
            B.DIRECCION,
            B.FECHA_NACIMIENTO,
            CASE
                WHEN B.FECHA_NACIMIENTO IS NULL THEN NULL
                ELSE TRUNC(MONTHS_BETWEEN(TRUNC(SYSDATE), B.FECHA_NACIMIENTO) / 12)
            END AS EDAD,
            CASE
                WHEN B.FECHA_NACIMIENTO IS NULL THEN 'PENDIENTE'
                WHEN TRUNC(MONTHS_BETWEEN(TRUNC(SYSDATE), B.FECHA_NACIMIENTO) / 12) < 18
                    THEN 'MENOR'
                ELSE 'ADULTO'
            END AS GRUPO_EDAD,
            B.ESTADO AS ESTADO_BENEFICIARIO,
            C.ESTADO AS ESTADO_CASO
        FROM BENEFICIARIO B
              -- Une cada beneficiario con su caso.
        JOIN CASO C
            ON C.NUM_CASO = B.NUM_CASO
             -- La vulnerabilidad es opcional, por eso se usa LEFT JOIN.
        LEFT JOIN VULNERABILIDAD V
            ON V.ID_VULNERABILIDAD = B.ID_VULNERABILIDAD

        ORDER BY B.ID_BENEFICIARIO;
END;
/
--3. Procedmiento actualizar beneficiario

CREATE OR REPLACE PROCEDURE SP_BENEFICIARIO_ACTUALIZAR (
    P_ID_BENEFICIARIO   IN BENEFICIARIO.ID_BENEFICIARIO%TYPE,
    P_NUM_CASO          IN BENEFICIARIO.NUM_CASO%TYPE,
    P_ID_VULNERABILIDAD IN BENEFICIARIO.ID_VULNERABILIDAD%TYPE,
    P_CEDULA            IN BENEFICIARIO.CEDULA%TYPE,
    P_NOMBRE            IN BENEFICIARIO.NOMBRE%TYPE,
    P_APELLIDO          IN BENEFICIARIO.APELLIDO%TYPE,
    P_DIRECCION         IN BENEFICIARIO.DIRECCION%TYPE,
    P_FECHA_NACIMIENTO  IN BENEFICIARIO.FECHA_NACIMIENTO%TYPE,
    P_ESTADO            IN BENEFICIARIO.ESTADO%TYPE
)
AS
BEGIN
    IF P_FECHA_NACIMIENTO IS NULL THEN
        RAISE_APPLICATION_ERROR(-20046, 'La fecha de nacimiento es obligatoria.');
    ELSIF TRUNC(P_FECHA_NACIMIENTO) > TRUNC(SYSDATE) THEN
        RAISE_APPLICATION_ERROR(-20047, 'La fecha de nacimiento no puede ser futura.');
    END IF;

    -- Evita guardar un nombre o apellido vacío o con solo espacios.
    IF TRIM(P_NOMBRE) IS NULL OR TRIM(P_APELLIDO) IS NULL THEN
        RAISE_APPLICATION_ERROR(
            -20043,
            'El nombre y el apellido son obligatorios.'
        );
    END IF;
    
        -- Modifica únicamente la persona cuyo ID fue recibido.
    UPDATE BENEFICIARIO
    SET NUM_CASO = P_NUM_CASO,
        ID_VULNERABILIDAD = P_ID_VULNERABILIDAD,
        CEDULA = P_CEDULA,
        NOMBRE = P_NOMBRE,
        APELLIDO = P_APELLIDO,
        DIRECCION = P_DIRECCION,
        FECHA_NACIMIENTO = P_FECHA_NACIMIENTO,
        ESTADO = P_ESTADO
    WHERE ID_BENEFICIARIO = P_ID_BENEFICIARIO;
    -- SQL%ROWCOUNT indica cuántas filas modificó el UPDATE.
    -- Si devuelve 0, no se encontró el ID indicado.
    IF SQL%ROWCOUNT = 0 THEN
        RAISE_APPLICATION_ERROR(
            -20044,
            'Beneficiario no existe.'
        );
    END IF;
EXCEPTION
    -- También aplica la regla UNIQUE si se cambia la cédula.
    WHEN DUP_VAL_ON_INDEX THEN
        RAISE_APPLICATION_ERROR(
            -20045,
            'Ya existe otro beneficiario con esa identificación.'
        );
END;
/

--4.Procedimiento eliminar beneficiarios
CREATE OR REPLACE PROCEDURE SP_BENEFICIARIO_ELIMINAR (

    P_ID_BENEFICIARIO IN BENEFICIARIO.ID_BENEFICIARIO%TYPE
)
AS
BEGIN
    -- Intenta eliminar el beneficiario indicado.
    DELETE FROM BENEFICIARIO
    WHERE ID_BENEFICIARIO = P_ID_BENEFICIARIO;

    -- Si no se eliminó ninguna fila, ese ID no existe.
    IF SQL%ROWCOUNT = 0 THEN
        RAISE_APPLICATION_ERROR(
            -20046,
            'Beneficiario no existe.'
        );
    END IF;
EXCEPTION
    WHEN OTHERS THEN
        -- -2292 significa que otra tabla aún referencia
        -- a este beneficiario, por ejemplo, ENTREGA.
        IF SQLCODE = -2292 THEN
            RAISE_APPLICATION_ERROR(
                -20047,
                'No se puede eliminar: el beneficiario tiene entregas registradas.'
            );
        ELSE
            -- Muestra cualquier otro error para poder revisarlo.
            RAISE;
        END IF;
END;
/    

 /*VERIFICACION muestra los procedimientos creados en la tabla Beneficiario*/
SELECT OBJECT_NAME, STATUS
FROM USER_OBJECTS
WHERE OBJECT_TYPE = 'PROCEDURE'
  AND REGEXP_LIKE(OBJECT_NAME, '^SP_BENEFICIARIO_')
ORDER BY OBJECT_NAME;

/* ============================================================
   PROCEDIMIENTOS CRUD PARA LA TABLA INVENTARIO
    
   Permiten administrar las existencias de los kits de ayuda.
    
   ============================================================ */

--1. Procedimiento para insertar 
CREATE OR REPLACE PROCEDURE SP_INVENTARIO_INSERTAR (
    P_ID_KIT                IN  INVENTARIO.ID_KIT%TYPE,
    P_CANTIDAD_DISPONIBLE   IN  INVENTARIO.CANTIDAD_DISPONIBLE%TYPE,
    P_ID_INVENTARIO         OUT INVENTARIO.ID_INVENTARIO%TYPE
)
AS
BEGIN
    -- La cantidad disponible no puede ser negativa.
    IF P_CANTIDAD_DISPONIBLE IS NULL OR P_CANTIDAD_DISPONIBLE < 0 THEN
        RAISE_APPLICATION_ERROR(
            -20001,
            'La cantidad disponible debe ser cero o mayor.'
        );
    END IF;
     -- Inserta el kit, la cantidad y la fecha del registro.
    -- ID_INVENTARIO se genera automáticamente por la identidad.
    INSERT INTO INVENTARIO (
        ID_KIT,
        CANTIDAD_DISPONIBLE,
        FECHA_ACTUALIZACION
    )
    VALUES (
        P_ID_KIT,
        P_CANTIDAD_DISPONIBLE,
        SYSDATE
    )
    RETURNING ID_INVENTARIO INTO P_ID_INVENTARIO;
EXCEPTION
    -- ID_KIT es único en INVENTARIO, por eso no se repite un kit.
    WHEN DUP_VAL_ON_INDEX THEN
        RAISE_APPLICATION_ERROR(
            -20002,
            'Ese kit ya tiene un registro en el inventario.'
        );
END;
/
--2. Procedimiento para listar el inventario  JOIN relaciona INVENTARIO con KIT_AYUDA.
CREATE OR REPLACE PROCEDURE SP_INVENTARIO_LISTAR (
    P_RESULTADO OUT SYS_REFCURSOR
)
AS
BEGIN
    OPEN P_RESULTADO FOR
        SELECT
            I.ID_INVENTARIO,
            I.ID_KIT,
            K.NOMBRE_KIT,
            I.CANTIDAD_DISPONIBLE,
            I.FECHA_ACTUALIZACION,

            -- Clasifica el inventario según la cantidad registrada.
            CASE
                WHEN I.CANTIDAD_DISPONIBLE = 0 THEN 'AGOTADO'
                ELSE 'DISPONIBLE'
            END AS ESTADO_INVENTARIO

        FROM INVENTARIO I
        JOIN KIT_AYUDA K
            ON I.ID_KIT = K.ID_KIT
        ORDER BY I.ID_INVENTARIO;
END;
/

--3.Procedimiento para actualizar la cantidad disponible

CREATE OR REPLACE PROCEDURE SP_INVENTARIO_ACTUALIZAR (
    P_ID_INVENTARIO        IN INVENTARIO.ID_INVENTARIO%TYPE,
    P_ID_KIT               IN INVENTARIO.ID_KIT%TYPE,
    P_CANTIDAD_DISPONIBLE  IN INVENTARIO.CANTIDAD_DISPONIBLE%TYPE
)
AS
BEGIN
    -- La cantidad disponible no puede ser negativa.
    IF P_CANTIDAD_DISPONIBLE IS NULL OR P_CANTIDAD_DISPONIBLE < 0 THEN
        RAISE_APPLICATION_ERROR(
            -20003,
            'La cantidad disponible debe ser cero o mayor.'
        );
    END IF;

    -- Actualiza los datos del registro y su fecha de modificación.
    UPDATE INVENTARIO
    SET ID_KIT = P_ID_KIT,
        CANTIDAD_DISPONIBLE = P_CANTIDAD_DISPONIBLE,
        FECHA_ACTUALIZACION = SYSDATE
    WHERE ID_INVENTARIO = P_ID_INVENTARIO;

    -- Avisa si el identificador no corresponde a un registro.
    IF SQL%ROWCOUNT = 0 THEN
        RAISE_APPLICATION_ERROR(
            -20004,
            'No se encontró el registro indicado.'
        );
    END IF;

EXCEPTION
    -- Evita que un kit quede asociado a dos registros de inventario.
    WHEN DUP_VAL_ON_INDEX THEN
        RAISE_APPLICATION_ERROR(
            -20005,
            'Ese kit ya tiene existe en el inventario.'
        );
END;
/

--4. Procedimiento para eliminar datos de inventario
CREATE OR REPLACE PROCEDURE SP_INVENTARIO_ELIMINAR (
    P_ID_INVENTARIO IN INVENTARIO.ID_INVENTARIO%TYPE
)
AS
    -- Guarda cuántas entregas están asociadas con este kit.
    V_CANTIDAD_ENTREGAS NUMBER;
BEGIN
    -- Cuenta entregas del kit asociado al registro que se eliminaría.
    SELECT COUNT(*)
    INTO V_CANTIDAD_ENTREGAS
    FROM ENTREGA E
    JOIN INVENTARIO I
        ON E.ID_KIT = I.ID_KIT
    WHERE I.ID_INVENTARIO = P_ID_INVENTARIO;

    -- No permite eliminarlo si ya forma parte del historial de entregas.
    IF V_CANTIDAD_ENTREGAS > 0 THEN
        RAISE_APPLICATION_ERROR(
            -20006,
            'No se puede eliminar: el kit ya aparece en una entrega.'
        );
    END IF;

    -- Elimina el registro de inventario solicitado.
    DELETE FROM INVENTARIO
    WHERE ID_INVENTARIO = P_ID_INVENTARIO;

    -- Avisa si el identificador no correspondía a ningún registro.
    IF SQL%ROWCOUNT = 0 THEN
        RAISE_APPLICATION_ERROR(
            -20007,
            'No se encontró el registro de inventario indicado.'
        );
    END IF;
END;
/

 /*VERIFICACION muestra los procedimientos creados en la tabla Inventario*/
SELECT OBJECT_NAME, STATUS
FROM USER_OBJECTS
WHERE OBJECT_TYPE = 'PROCEDURE'
  AND REGEXP_LIKE(OBJECT_NAME, '^SP_INVENTARIO_')
ORDER BY OBJECT_NAME;

/* ============================================================
   PROCEDIMIENTOS CRUD PARA LA TABLA ENTREGA
   Registran y consultan las entregas de kits de ayuda.
   Al insertar, actualizar o eliminar, también ajustan
   la cantidad disponible en INVENTARIO.
   ============================================================ */
   
--1. Procedimiento de insertar datos
CREATE OR REPLACE PROCEDURE SP_ENTREGA_INSERTAR (
    P_NUM_CASO          IN  ENTREGA.NUM_CASO%TYPE,
    P_ID_BENEFICIARIO   IN  ENTREGA.ID_BENEFICIARIO%TYPE,
    P_ID_KIT            IN  ENTREGA.ID_KIT%TYPE,
    P_ID_USER           IN  ENTREGA.ID_USER%TYPE,
    P_CANTIDAD          IN  ENTREGA.CANTIDAD%TYPE,
    P_ID_ENTREGA        OUT ENTREGA.ID_ENTREGA%TYPE
)
AS
    -- Guarda la cantidad disponible antes de registrar la entrega.
    V_EXISTENCIAS INVENTARIO.CANTIDAD_DISPONIBLE%TYPE;
    
    -- Conservan los estados leídos mientras se valida la operación.
    V_ESTADO_CASO CASO.ESTADO%TYPE;
    V_ESTADO_BENEFICIARIO BENEFICIARIO.ESTADO%TYPE;
BEGIN
    -- La cantidad entregada debe ser mayor que cero.
    IF P_CANTIDAD IS NULL OR P_CANTIDAD <= 0 THEN
        RAISE_APPLICATION_ERROR(
            -20011,
            'La cantidad de la entrega debe ser mayor que cero.'
        );
    END IF;

    -- Lee y bloquea el caso para que no cambie a inactivo
    -- mientras se registra la entrega.
    BEGIN
        SELECT ESTADO
        INTO V_ESTADO_CASO
        FROM CASO
        WHERE NUM_CASO = P_NUM_CASO
        FOR UPDATE;
    EXCEPTION
        WHEN NO_DATA_FOUND THEN
            RAISE_APPLICATION_ERROR(-20012, 'El caso indicado no existe.');
    END;

    IF V_ESTADO_CASO <> 'ACTIVO' THEN
        RAISE_APPLICATION_ERROR(
            -20015,
            'El caso está inactivo; no se puede registrar la entrega.'
        );
    END IF;

    -- Verifica que el beneficiario pertenezca al caso y bloquea
    -- su registro durante la validación de estado.
    BEGIN
        SELECT ESTADO
        INTO V_ESTADO_BENEFICIARIO
        FROM BENEFICIARIO
        WHERE ID_BENEFICIARIO = P_ID_BENEFICIARIO
          AND NUM_CASO = P_NUM_CASO
        FOR UPDATE;
    EXCEPTION
        WHEN NO_DATA_FOUND THEN
            RAISE_APPLICATION_ERROR(
                -20012,
                'El beneficiario no está asociado con el caso indicado.'
            );
    END;

    IF V_ESTADO_BENEFICIARIO <> 'ACTIVO' THEN
        RAISE_APPLICATION_ERROR(
            -20016,
            'El beneficiario debe contactar a ACNUR.'
        );
    END IF;

    -- Busca la existencia del kit y bloquea su registro
    -- durante esta operación para evitar descontar stock inexistente.
    SELECT CANTIDAD_DISPONIBLE
    INTO V_EXISTENCIAS
    FROM INVENTARIO
    WHERE ID_KIT = P_ID_KIT
    FOR UPDATE;

    -- Comprueba que haya suficientes unidades para la entrega.
    IF V_EXISTENCIAS < P_CANTIDAD THEN
        RAISE_APPLICATION_ERROR(
            -20013,
            'No hay suficientes unidades disponibles para esta entrega.'
        );
    END IF;

    -- Guarda la entrega y obtiene el identificador generado.
    INSERT INTO ENTREGA (
        NUM_CASO,
        ID_BENEFICIARIO,
        ID_KIT,
        ID_USER,
        FECHA_ENTREGA,
        CANTIDAD
    )
    VALUES (
        P_NUM_CASO,
        P_ID_BENEFICIARIO,
        P_ID_KIT,
        P_ID_USER,
        SYSDATE,
        P_CANTIDAD
    )
    RETURNING ID_ENTREGA INTO P_ID_ENTREGA;

    -- Descuenta del inventario las unidades que se entregaron.
    UPDATE INVENTARIO
    SET CANTIDAD_DISPONIBLE = CANTIDAD_DISPONIBLE - P_CANTIDAD,
        FECHA_ACTUALIZACION = SYSDATE
    WHERE ID_KIT = P_ID_KIT;

EXCEPTION
    -- Se presenta si el kit todavía no tiene registro de inventario.
    WHEN NO_DATA_FOUND THEN
        RAISE_APPLICATION_ERROR(
            -20014,
            'El kit no existe en el inventario.'
        );
END;
/

--2.Procedimiento para listar las entregas
CREATE OR REPLACE PROCEDURE SP_ENTREGA_LISTAR (
    P_RESULTADO OUT SYS_REFCURSOR
)
AS
BEGIN
    OPEN P_RESULTADO FOR
        SELECT
            E.ID_ENTREGA,

            -- Presenta el número de caso, por ejemplo: 001.
            LPAD(TO_CHAR(E.NUM_CASO), 3, '0') AS NUM_CASO,

            B.NOMBRE || ' ' || B.APELLIDO AS BENEFICIARIO,
            K.NOMBRE_KIT,
            U.NOMBRE AS USUARIO_RESPONSABLE,
            E.FECHA_ENTREGA,
            E.CANTIDAD,

            -- Indica si la entrega fue registrada hoy o antes.
            CASE
                WHEN TRUNC(E.FECHA_ENTREGA) = TRUNC(SYSDATE)
                    THEN 'ENTREGA DE HOY'
                ELSE 'ENTREGA ANTERIOR'
            END AS TIPO_FECHA

        FROM ENTREGA E
        JOIN BENEFICIARIO B
            ON E.ID_BENEFICIARIO = B.ID_BENEFICIARIO
        JOIN KIT_AYUDA K
            ON E.ID_KIT = K.ID_KIT
        JOIN USUARIO U
            ON E.ID_USER = U.ID_USER
        JOIN CASO C
            ON E.NUM_CASO = C.NUM_CASO
        ORDER BY E.FECHA_ENTREGA DESC;
END;
/

--3.Procedimiento para actualizar las entregas
CREATE OR REPLACE PROCEDURE SP_ENTREGA_ACTUALIZAR (
    P_ID_ENTREGA       IN ENTREGA.ID_ENTREGA%TYPE,
    P_NUM_CASO         IN ENTREGA.NUM_CASO%TYPE,
    P_ID_BENEFICIARIO  IN ENTREGA.ID_BENEFICIARIO%TYPE,
    P_ID_KIT           IN ENTREGA.ID_KIT%TYPE,
    P_ID_USER          IN ENTREGA.ID_USER%TYPE,
    P_CANTIDAD         IN ENTREGA.CANTIDAD%TYPE
)
AS
    -- Conservan los datos anteriores de la entrega.
    V_NUM_CASO_ANTERIOR        ENTREGA.NUM_CASO%TYPE;
    V_ID_BENEFICIARIO_ANTERIOR ENTREGA.ID_BENEFICIARIO%TYPE;
    V_ID_KIT_ANTERIOR          ENTREGA.ID_KIT%TYPE;
    V_CANTIDAD_ANTERIOR        ENTREGA.CANTIDAD%TYPE;

    -- Guarda el inventario disponible del kit nuevo.
    V_EXISTENCIAS INVENTARIO.CANTIDAD_DISPONIBLE%TYPE;
    
    
    -- Conservan los estados para validar la actualización.
    V_ESTADO_CASO CASO.ESTADO%TYPE;
    V_ESTADO_BENEFICIARIO BENEFICIARIO.ESTADO%TYPE;
    
BEGIN
    -- La nueva cantidad debe ser mayor que cero.
    IF P_CANTIDAD IS NULL OR P_CANTIDAD <= 0 THEN
        RAISE_APPLICATION_ERROR(
            -20021,
            'La cantidad de la entrega debe ser mayor que cero.'
        );
    END IF;

    -- Recupera la entrega actual para conocer los datos anteriores.
    SELECT NUM_CASO, ID_BENEFICIARIO, ID_KIT, CANTIDAD
    INTO V_NUM_CASO_ANTERIOR,
         V_ID_BENEFICIARIO_ANTERIOR,
         V_ID_KIT_ANTERIOR,
         V_CANTIDAD_ANTERIOR
    FROM ENTREGA
    WHERE ID_ENTREGA = P_ID_ENTREGA
    FOR UPDATE;
    
      -- Lee y bloquea el caso mientras se valida la actualización.
    BEGIN
        SELECT ESTADO
        INTO V_ESTADO_CASO
        FROM CASO
        WHERE NUM_CASO = P_NUM_CASO
        FOR UPDATE;
    EXCEPTION
        WHEN NO_DATA_FOUND THEN
            RAISE_APPLICATION_ERROR(-20022, 'El caso indicado no existe.');
    END;

    IF V_ESTADO_CASO <> 'ACTIVO' THEN
        RAISE_APPLICATION_ERROR(
            -20028,
            'El caso está inactivo; no se puede actualizar la entrega.'
        );
    END IF;

    -- Comprueba que el beneficiario pertenezca al caso nuevo
    -- y bloquea el registro mientras se verifica su estado.
    BEGIN
        SELECT ESTADO
        INTO V_ESTADO_BENEFICIARIO
        FROM BENEFICIARIO
        WHERE ID_BENEFICIARIO = P_ID_BENEFICIARIO
          AND NUM_CASO = P_NUM_CASO
        FOR UPDATE;
    EXCEPTION
        WHEN NO_DATA_FOUND THEN
            RAISE_APPLICATION_ERROR(
                -20022,
                'El beneficiario no está asociado con el caso indicado.'
            );
    END;

    IF V_ESTADO_BENEFICIARIO <> 'ACTIVO' THEN
        RAISE_APPLICATION_ERROR(
            -20029,
            'El beneficiario debe contactar a ACNUR.'
        );
    END IF;

    -- Si se mantiene el mismo kit, devuelve la cantidad anterior
    -- al inventario y luego descuenta la nueva cantidad.
    IF V_ID_KIT_ANTERIOR = P_ID_KIT THEN
        SELECT CANTIDAD_DISPONIBLE
        INTO V_EXISTENCIAS
        FROM INVENTARIO
        WHERE ID_KIT = P_ID_KIT
        FOR UPDATE;

        IF V_EXISTENCIAS + V_CANTIDAD_ANTERIOR < P_CANTIDAD THEN
            RAISE_APPLICATION_ERROR(
                -20023,
                'No hay suficientes unidades para actualizar la entrega.'
            );
        END IF;

        UPDATE INVENTARIO
        SET CANTIDAD_DISPONIBLE =
                CANTIDAD_DISPONIBLE + V_CANTIDAD_ANTERIOR - P_CANTIDAD,
            FECHA_ACTUALIZACION = SYSDATE
        WHERE ID_KIT = P_ID_KIT;

    ELSE
        -- Si cambia el kit, primero revisa las existencias del kit nuevo.
        SELECT CANTIDAD_DISPONIBLE
        INTO V_EXISTENCIAS
        FROM INVENTARIO
        WHERE ID_KIT = P_ID_KIT
        FOR UPDATE;

        IF V_EXISTENCIAS < P_CANTIDAD THEN
            RAISE_APPLICATION_ERROR(
                -20024,
                'No hay suficientes unidades del nuevo kit.'
            );
        END IF;

        -- Devuelve al inventario las unidades del kit anterior.
        UPDATE INVENTARIO
        SET CANTIDAD_DISPONIBLE =
                CANTIDAD_DISPONIBLE + V_CANTIDAD_ANTERIOR,
            FECHA_ACTUALIZACION = SYSDATE
        WHERE ID_KIT = V_ID_KIT_ANTERIOR;

        -- Descuenta las unidades del kit nuevo.
        UPDATE INVENTARIO
        SET CANTIDAD_DISPONIBLE =
                CANTIDAD_DISPONIBLE - P_CANTIDAD,
            FECHA_ACTUALIZACION = SYSDATE
        WHERE ID_KIT = P_ID_KIT;
    END IF;

    -- Guarda los nuevos datos de la entrega.
    UPDATE ENTREGA
    SET NUM_CASO = P_NUM_CASO,
        ID_BENEFICIARIO = P_ID_BENEFICIARIO,
        ID_KIT = P_ID_KIT,
        ID_USER = P_ID_USER,
        FECHA_ENTREGA = SYSDATE,
        CANTIDAD = P_CANTIDAD
    WHERE ID_ENTREGA = P_ID_ENTREGA;

EXCEPTION
    -- Se presenta si no existe la entrega o el kit en el inventario.
    WHEN NO_DATA_FOUND THEN
        RAISE_APPLICATION_ERROR(
            -20025,
            'No se encontró la entrega o el kit en el inventario.'
        );
END;
/

--4. Procedimiento de eeliminar entrega y devuelve las unidades al inventario
CREATE OR REPLACE PROCEDURE SP_ENTREGA_ELIMINAR (
    P_ID_ENTREGA IN ENTREGA.ID_ENTREGA%TYPE
)
AS
    -- Guarda el kit y la cantidad que se deben devolver.
    V_ID_KIT ENTREGA.ID_KIT%TYPE;
    V_CANTIDAD ENTREGA.CANTIDAD%TYPE;
BEGIN
    -- Busca la entrega antes de eliminarla.
    SELECT ID_KIT, CANTIDAD
    INTO V_ID_KIT, V_CANTIDAD
    FROM ENTREGA
    WHERE ID_ENTREGA = P_ID_ENTREGA
    FOR UPDATE;

    -- Devuelve al inventario las unidades de esta entrega.
    UPDATE INVENTARIO
    SET CANTIDAD_DISPONIBLE = CANTIDAD_DISPONIBLE + V_CANTIDAD,
        FECHA_ACTUALIZACION = SYSDATE
    WHERE ID_KIT = V_ID_KIT;

    -- Elimina la entrega una vez actualizado el inventario.
    DELETE FROM ENTREGA
    WHERE ID_ENTREGA = P_ID_ENTREGA;

EXCEPTION
    -- Informa si el número de entrega no existe.
    WHEN NO_DATA_FOUND THEN
        RAISE_APPLICATION_ERROR(
            -20026,
            'No se encontró la entrega indicada.'
        );
END;
/

 /*VERIFICACION muestra los procedimientos creados en la tabla Entregas*/   
SELECT OBJECT_NAME, STATUS
FROM USER_OBJECTS
WHERE OBJECT_TYPE = 'PROCEDURE'
  AND REGEXP_LIKE(OBJECT_NAME, '^SP_ENTREGA_')
ORDER BY OBJECT_NAME;


/* ============================================================
   PROCEDIMIENTOS CRUD PARA LA TABLA AUDITORIA
   Permiten registrar, consultar, actualizar y eliminar
   información sobre las acciones realizadas en el sistema.
   ============================================================ */
   
--1.Procedimiento insertar 
CREATE OR REPLACE PROCEDURE SP_AUDITORIA_INSERTAR (
    P_ID_USER      IN AUDITORIA.ID_USER%TYPE,
    P_NUM_CASO     IN AUDITORIA.NUM_CASO%TYPE,
    P_ID_REGISTRO  IN AUDITORIA.ID_REGISTRO%TYPE,
    P_ACCION       IN AUDITORIA.ACCION%TYPE,
    P_DESCRIPCION  IN AUDITORIA.DESCRIPCION%TYPE,
    P_ID_AUDITORIA OUT AUDITORIA.ID_AUDITORIA%TYPE
)
AS
BEGIN
    -- ACCION es obligatoria y no puede quedar vacía.
    IF P_ACCION IS NULL OR TRIM(P_ACCION) IS NULL THEN
        RAISE_APPLICATION_ERROR(
            -20031,
            'Debe indicar la acción que se registrará.'
        );
    END IF;

    -- Guarda los datos de auditoría.
    INSERT INTO AUDITORIA (
        ID_USER,
        NUM_CASO,
        ID_REGISTRO,
        ACCION,
        FECHA,
        DESCRIPCION
    )
    VALUES (
        P_ID_USER,
        P_NUM_CASO,
        P_ID_REGISTRO,
        TRIM(P_ACCION),
        SYSDATE,
        P_DESCRIPCION
    )
    RETURNING ID_AUDITORIA INTO P_ID_AUDITORIA;
END;
/

--2.Procedimiento listar
CREATE OR REPLACE PROCEDURE SP_AUDITORIA_LISTAR (
    P_RESULTADO OUT SYS_REFCURSOR
)
AS
BEGIN
    OPEN P_RESULTADO FOR
        SELECT
            A.ID_AUDITORIA,
            A.ID_USER,
            U.NOMBRE AS USUARIO,

            -- El número de caso puede no existir en una auditoría.
            LPAD(TO_CHAR(A.NUM_CASO), 3, '0') AS NUM_CASO,

            A.ID_REGISTRO,
            A.ACCION,
            A.FECHA,
            A.DESCRIPCION,

            -- Agrupa algunas acciones para facilitar su lectura.
            CASE
                WHEN UPPER(A.ACCION) = 'INSERTAR' THEN 'REGISTRO NUEVO'
                WHEN UPPER(A.ACCION) = 'ACTUALIZAR' THEN 'CAMBIO DE DATOS'
                WHEN UPPER(A.ACCION) = 'ELIMINAR' THEN 'ELIMINACIÓN'
                ELSE 'OTRA ACCIÓN'
            END AS TIPO_ACCION

        FROM AUDITORIA A
        JOIN USUARIO U
            ON A.ID_USER = U.ID_USER
        LEFT JOIN CASO C
            ON A.NUM_CASO = C.NUM_CASO
        ORDER BY A.FECHA DESC, A.ID_AUDITORIA DESC;
END;
/

--3.Procedimiento Actualizar
CREATE OR REPLACE PROCEDURE SP_AUDITORIA_ACTUALIZAR (
    P_ID_AUDITORIA IN AUDITORIA.ID_AUDITORIA%TYPE,
    P_ID_USER      IN AUDITORIA.ID_USER%TYPE,
    P_NUM_CASO     IN AUDITORIA.NUM_CASO%TYPE,
    P_ID_REGISTRO  IN AUDITORIA.ID_REGISTRO%TYPE,
    P_ACCION       IN AUDITORIA.ACCION%TYPE,
    P_DESCRIPCION  IN AUDITORIA.DESCRIPCION%TYPE
)
AS
BEGIN
    -- ACCION es obligatoria y no puede quedar vacía.
    IF P_ACCION IS NULL OR TRIM(P_ACCION) IS NULL THEN
        RAISE_APPLICATION_ERROR(
            -20032,
            'Debe indicar la acción que se registrará.'
        );
    END IF;

    -- Actualiza los datos indicados y registra la fecha actual.
    UPDATE AUDITORIA
    SET ID_USER = P_ID_USER,
        NUM_CASO = P_NUM_CASO,
        ID_REGISTRO = P_ID_REGISTRO,
        ACCION = TRIM(P_ACCION),
        FECHA = SYSDATE,
        DESCRIPCION = P_DESCRIPCION
    WHERE ID_AUDITORIA = P_ID_AUDITORIA;

    -- Informa si el identificador no corresponde a una auditoría.
    IF SQL%ROWCOUNT = 0 THEN
        RAISE_APPLICATION_ERROR(
            -20033,
            'No se encontró el registro de auditoría indicado.'
        );
    END IF;
END;
/

--4.Procedimiento Eliminar
CREATE OR REPLACE PROCEDURE SP_AUDITORIA_ELIMINAR (
    P_ID_AUDITORIA IN AUDITORIA.ID_AUDITORIA%TYPE
)
AS
BEGIN
    -- Elimina únicamente la auditoría indicada.
    DELETE FROM AUDITORIA
    WHERE ID_AUDITORIA = P_ID_AUDITORIA;

    -- Informa si el identificador no correspondía a un registro.
    IF SQL%ROWCOUNT = 0 THEN
        RAISE_APPLICATION_ERROR(
            -20034,
            'No se encontró el registro de auditoría indicado.'
        );
    END IF;
END;
/

 /*VERIFICACION muestra los procedimientos creados en la tabla Auditoria*/ 
SELECT OBJECT_NAME, STATUS
FROM USER_OBJECTS
WHERE OBJECT_TYPE = 'PROCEDURE'
  AND REGEXP_LIKE(OBJECT_NAME, '^SP_AUDITORIA_')
ORDER BY OBJECT_NAME;



/* ============================================================
   TRIGGER DE AUDITORÍA PARA LA TABLA ENTREGA
   Se ejecuta automáticamente después de insertar, actualizar
   o eliminar una entrega.
   ============================================================ */
   CREATE OR REPLACE TRIGGER TR_ENTREGA_AUDITORIA
AFTER INSERT OR UPDATE OR DELETE ON ENTREGA
FOR EACH ROW
DECLARE
    -- Variables para guardar los datos que irán a AUDITORIA.
    V_ID_USER      AUDITORIA.ID_USER%TYPE;
    V_NUM_CASO     AUDITORIA.NUM_CASO%TYPE;
    V_ID_REGISTRO  AUDITORIA.ID_REGISTRO%TYPE;
    V_ACCION       AUDITORIA.ACCION%TYPE;
    V_DESCRIPCION  AUDITORIA.DESCRIPCION%TYPE;
BEGIN
    -- Si se insertó una entrega, utiliza los valores nuevos.
    IF INSERTING THEN
        V_ID_USER := :NEW.ID_USER;
        V_NUM_CASO := :NEW.NUM_CASO;
        V_ID_REGISTRO := :NEW.ID_ENTREGA;
        V_ACCION := 'INSERTAR';

        -- Describe qué entrega se agregó.
        V_DESCRIPCION :=
            'Se registró la entrega del kit '
            || TO_CHAR(:NEW.ID_KIT)
            || ' por una cantidad de '
            || TO_CHAR(:NEW.CANTIDAD)
            || '.';

    -- Si se actualizó una entrega, registra los valores resultantes.
    ELSIF UPDATING THEN
        V_ID_USER := :NEW.ID_USER;
        V_NUM_CASO := :NEW.NUM_CASO;
        V_ID_REGISTRO := :NEW.ID_ENTREGA;
        V_ACCION := 'ACTUALIZAR';

        -- Describe la entrega después de la modificación.
        V_DESCRIPCION :=
            'Se actualizó la entrega del kit '
            || TO_CHAR(:NEW.ID_KIT)
            || '. Nueva cantidad: '
            || TO_CHAR(:NEW.CANTIDAD)
            || '.';

    -- Si se eliminó una entrega, los datos anteriores
    -- se toman de :OLD porque el registro ya se borró.
    ELSIF DELETING THEN
        V_ID_USER := :OLD.ID_USER;
        V_NUM_CASO := :OLD.NUM_CASO;
        V_ID_REGISTRO := :OLD.ID_ENTREGA;
        V_ACCION := 'ELIMINAR';

        -- Describe la entrega que se eliminó.
        V_DESCRIPCION :=
            'Se eliminó la entrega del kit '
            || TO_CHAR(:OLD.ID_KIT)
            || ' por una cantidad de '
            || TO_CHAR(:OLD.CANTIDAD)
            || '.';
    END IF;

    -- Guarda el evento en la tabla AUDITORIA.
    INSERT INTO AUDITORIA (
        ID_USER,
        NUM_CASO,
        ID_REGISTRO,
        ACCION,
        FECHA,
        DESCRIPCION
    )
    VALUES (
        V_ID_USER,
        V_NUM_CASO,
        V_ID_REGISTRO,
        V_ACCION,
        SYSDATE,
        V_DESCRIPCION
    );
END;
/

/* Verifica que Oracle haya compilado el trigger correctamente. */
SELECT OBJECT_NAME, STATUS
FROM USER_OBJECTS
WHERE OBJECT_TYPE = 'TRIGGER'
  AND OBJECT_NAME = 'TR_ENTREGA_AUDITORIA';
  
/* Resume cuántos procedimientos están válidos y cuántos requieren revisión. */
SELECT
    STATUS,
    COUNT(*) AS CANTIDAD
FROM USER_OBJECTS
WHERE OBJECT_TYPE = 'PROCEDURE'
  AND REGEXP_LIKE(
      OBJECT_NAME,
      '^SP_(CASO|VULNERABILIDAD|USUARIO|KIT_AYUDA|BENEFICIARIO|INVENTARIO|ENTREGA|AUDITORIA)_'
  )
GROUP BY STATUS
ORDER BY STATUS;