/* ============================================================
Proyecto Final SC504 - Grupo 10
Autora: Britany Mercedes Campos Aguilar
SCRIPT 05 - Datos ficticios para demostración humanitaria

Contenido coherente con el flujo del negocio:
- 20 casos: 10 individuales y 10 familiares.
- 50 personas beneficiarias con nombres y fechas ficticias.
- 5 categorías de vulnerabilidad.
- 5 modalidades de apoyo y sus inventarios.
- 100 entregas individuales: higiene más apoyo alimentario o monetario.
- La auditoría se genera por el trigger al registrar cada entrega.

Ejecutar conectado como PROY_SC504 después de ejecutar la migración
los scripts 01,02,03 y 04.
============================================================ */
SET SERVEROUTPUT ON;

DECLARE
    TYPE T_IDS IS TABLE OF NUMBER INDEX BY PLS_INTEGER;
    TYPE T_TEXTOS IS TABLE OF VARCHAR2(50) INDEX BY PLS_INTEGER;
    TYPE T_FECHAS IS TABLE OF DATE INDEX BY PLS_INTEGER;

    V_CASOS          T_IDS;
    V_VULNERABILIDAD T_IDS;
    V_USUARIO_ADMIN  USUARIO.ID_USER%TYPE;
    V_KITS           T_IDS;
    V_BENEFICIARIOS  T_IDS;
    V_ID_ENTREGA     ENTREGA.ID_ENTREGA%TYPE;
    V_EXISTENTES     NUMBER;
    V_CASO_PERSONA   PLS_INTEGER;
    V_KIT_HIGIENE    PLS_INTEGER;
    V_KIT_EFECTIVO   PLS_INTEGER;
    V_EDAD           NUMBER;

    V_NOMBRES   T_TEXTOS;
    V_APELLIDOS T_TEXTOS;
    V_NACIMIENTOS T_FECHAS;
BEGIN
    SAVEPOINT CARGA_DEMO_HUMANITARIA;

    -- Evita una segunda carga accidental de las mismas personas.
    SELECT COUNT(*)
      INTO V_EXISTENTES
      FROM BENEFICIARIO
     WHERE CEDULA LIKE 'DEMO-HUM-%';

    IF V_EXISTENTES > 0 THEN
        RAISE_APPLICATION_ERROR(
            -20051,
            'Ya existe la carga DEMO-HUM. No vuelva a ejecutar este script.'
        );
    END IF;

    -- Nombres, apellidos y fechas de nacimiento inventados para la demo.
    -- Personas 1-10: casos individuales adultos.
    V_NOMBRES(1) := 'Maria Fernanda'; V_APELLIDOS(1) := 'Solis Vega'; V_NACIMIENTOS(1) := DATE '1987-03-18';
    V_NOMBRES(2) := 'Carlos Alberto'; V_APELLIDOS(2) := 'Mora Rojas'; V_NACIMIENTOS(2) := DATE '1980-11-02';
    V_NOMBRES(3) := 'Ana Lucia'; V_APELLIDOS(3) := 'Vargas Chacon'; V_NACIMIENTOS(3) := DATE '1992-06-25';
    V_NOMBRES(4) := 'Jose Miguel'; V_APELLIDOS(4) := 'Ramirez Soto'; V_NACIMIENTOS(4) := DATE '1972-01-14';
    V_NOMBRES(5) := 'Patricia Elena'; V_APELLIDOS(5) := 'Jimenez Mora'; V_NACIMIENTOS(5) := DATE '1965-09-30';
    V_NOMBRES(6) := 'Luis Fernando'; V_APELLIDOS(6) := 'Castro Quesada'; V_NACIMIENTOS(6) := DATE '1988-04-11';
    V_NOMBRES(7) := 'Rosa Maria'; V_APELLIDOS(7) := 'Calderon Ruiz'; V_NACIMIENTOS(7) := DATE '1978-12-08';
    V_NOMBRES(8) := 'Andres Felipe'; V_APELLIDOS(8) := 'Navarro Rojas'; V_NACIMIENTOS(8) := DATE '1995-07-19';
    V_NOMBRES(9) := 'Carmen Isabel'; V_APELLIDOS(9) := 'Arias Mendez'; V_NACIMIENTOS(9) := DATE '1960-05-06';
    V_NOMBRES(10) := 'Daniel Esteban'; V_APELLIDOS(10) := 'Solano Campos'; V_NACIMIENTOS(10) := DATE '1983-10-21';

    -- Casos familiares 11-20: dos personas adultas y dos menores por hogar.
    V_NOMBRES(11) := 'Jose'; V_APELLIDOS(11) := 'Arias Mora'; V_NACIMIENTOS(11) := DATE '1984-02-12';
    V_NOMBRES(12) := 'Laura'; V_APELLIDOS(12) := 'Vega Arias'; V_NACIMIENTOS(12) := DATE '1987-08-03';
    V_NOMBRES(13) := 'Sofia'; V_APELLIDOS(13) := 'Arias Vega'; V_NACIMIENTOS(13) := DATE '2014-04-27';
    V_NOMBRES(14) := 'Mateo'; V_APELLIDOS(14) := 'Arias Vega'; V_NACIMIENTOS(14) := DATE '2018-09-15';
    V_NOMBRES(15) := 'Roberto'; V_APELLIDOS(15) := 'Jimenez Leon'; V_NACIMIENTOS(15) := DATE '1981-01-20';
    V_NOMBRES(16) := 'Silvia'; V_APELLIDOS(16) := 'Campos Jimenez'; V_NACIMIENTOS(16) := DATE '1985-07-14';
    V_NOMBRES(17) := 'Elena'; V_APELLIDOS(17) := 'Jimenez Campos'; V_NACIMIENTOS(17) := DATE '2012-03-09';
    V_NOMBRES(18) := 'Gabriel'; V_APELLIDOS(18) := 'Jimenez Campos'; V_NACIMIENTOS(18) := DATE '2016-11-22';
    V_NOMBRES(19) := 'Marco'; V_APELLIDOS(19) := 'Rojas Vargas'; V_NACIMIENTOS(19) := DATE '1979-05-18';
    V_NOMBRES(20) := 'Daniela'; V_APELLIDOS(20) := 'Solis Rojas'; V_NACIMIENTOS(20) := DATE '1983-12-01';
    V_NOMBRES(21) := 'Valeria'; V_APELLIDOS(21) := 'Rojas Solis'; V_NACIMIENTOS(21) := DATE '2011-06-16';
    V_NOMBRES(22) := 'Samuel'; V_APELLIDOS(22) := 'Rojas Solis'; V_NACIMIENTOS(22) := DATE '2017-02-05';
    V_NOMBRES(23) := 'Hugo'; V_APELLIDOS(23) := 'Martinez Vargas'; V_NACIMIENTOS(23) := DATE '1982-10-24';
    V_NOMBRES(24) := 'Andrea'; V_APELLIDOS(24) := 'Quesada Martinez'; V_NACIMIENTOS(24) := DATE '1986-03-13';
    V_NOMBRES(25) := 'Lucia'; V_APELLIDOS(25) := 'Martinez Quesada'; V_NACIMIENTOS(25) := DATE '2013-08-29';
    V_NOMBRES(26) := 'Nicolas'; V_APELLIDOS(26) := 'Martinez Quesada'; V_NACIMIENTOS(26) := DATE '2019-01-07';
    V_NOMBRES(27) := 'Pedro'; V_APELLIDOS(27) := 'Gonzalez Vega'; V_NACIMIENTOS(27) := DATE '1977-04-02';
    V_NOMBRES(28) := 'Rebeca'; V_APELLIDOS(28) := 'Ramirez Gonzalez'; V_NACIMIENTOS(28) := DATE '1982-09-17';
    V_NOMBRES(29) := 'Camila'; V_APELLIDOS(29) := 'Gonzalez Ramirez'; V_NACIMIENTOS(29) := DATE '2010-12-12';
    V_NOMBRES(30) := 'Diego'; V_APELLIDOS(30) := 'Gonzalez Ramirez'; V_NACIMIENTOS(30) := DATE '2015-05-26';
    V_NOMBRES(31) := 'Esteban'; V_APELLIDOS(31) := 'Herrera Mora'; V_NACIMIENTOS(31) := DATE '1980-06-08';
    V_NOMBRES(32) := 'Karla'; V_APELLIDOS(32) := 'Castro Herrera'; V_NACIMIENTOS(32) := DATE '1984-11-19';
    V_NOMBRES(33) := 'Paula'; V_APELLIDOS(33) := 'Herrera Castro'; V_NACIMIENTOS(33) := DATE '2012-02-24';
    V_NOMBRES(34) := 'Tomas'; V_APELLIDOS(34) := 'Herrera Castro'; V_NACIMIENTOS(34) := DATE '2018-07-30';
    V_NOMBRES(35) := 'Mauricio'; V_APELLIDOS(35) := 'Chaves Rojas'; V_NACIMIENTOS(35) := DATE '1976-03-22';
    V_NOMBRES(36) := 'Natalia'; V_APELLIDOS(36) := 'Mendez Chaves'; V_NACIMIENTOS(36) := DATE '1985-05-04';
    V_NOMBRES(37) := 'Emilia'; V_APELLIDOS(37) := 'Chaves Mendez'; V_NACIMIENTOS(37) := DATE '2011-10-03';
    V_NOMBRES(38) := 'Lucas'; V_APELLIDOS(38) := 'Chaves Mendez'; V_NACIMIENTOS(38) := DATE '2017-06-11';
    V_NOMBRES(39) := 'Felipe'; V_APELLIDOS(39) := 'Soto Arias'; V_NACIMIENTOS(39) := DATE '1983-02-16';
    V_NOMBRES(40) := 'Gabriela'; V_APELLIDOS(40) := 'Ruiz Soto'; V_NACIMIENTOS(40) := DATE '1987-09-07';
    V_NOMBRES(41) := 'Isabella'; V_APELLIDOS(41) := 'Soto Ruiz'; V_NACIMIENTOS(41) := DATE '2014-12-18';
    V_NOMBRES(42) := 'Thiago'; V_APELLIDOS(42) := 'Soto Ruiz'; V_NACIMIENTOS(42) := DATE '2020-03-05';
    V_NOMBRES(43) := 'Alvaro'; V_APELLIDOS(43) := 'Pineda Castro'; V_NACIMIENTOS(43) := DATE '1978-08-26';
    V_NOMBRES(44) := 'Marcela'; V_APELLIDOS(44) := 'Leon Pineda'; V_NACIMIENTOS(44) := DATE '1981-04-15';
    V_NOMBRES(45) := 'Valentina'; V_APELLIDOS(45) := 'Pineda Leon'; V_NACIMIENTOS(45) := DATE '2013-05-01';
    V_NOMBRES(46) := 'Benjamin'; V_APELLIDOS(46) := 'Pineda Leon'; V_NACIMIENTOS(46) := DATE '2019-10-20';
    V_NOMBRES(47) := 'Oscar'; V_APELLIDOS(47) := 'Fernandez Solis'; V_NACIMIENTOS(47) := DATE '1984-07-03';
    V_NOMBRES(48) := 'Veronica'; V_APELLIDOS(48) := 'Mora Fernandez'; V_NACIMIENTOS(48) := DATE '1988-01-28';
    V_NOMBRES(49) := 'Mariana'; V_APELLIDOS(49) := 'Fernandez Mora'; V_NACIMIENTOS(49) := DATE '2010-09-14';
    V_NOMBRES(50) := 'Joaquin'; V_APELLIDOS(50) := 'Fernandez Mora'; V_NACIMIENTOS(50) := DATE '2016-04-09';

    -- 5 categorías de vulnerabilidad usadas por la operación.
    INSERT INTO VULNERABILIDAD (TIPO, DESCRIPCION)
    VALUES ('INSEGURIDAD ALIMENTARIA', 'Requiere apoyo para acceso a alimentos.')
    RETURNING ID_VULNERABILIDAD INTO V_VULNERABILIDAD(1);
    INSERT INTO VULNERABILIDAD (TIPO, DESCRIPCION)
    VALUES ('SALUD', 'Requiere apoyo relacionado con necesidades de salud.')
    RETURNING ID_VULNERABILIDAD INTO V_VULNERABILIDAD(2);
    INSERT INTO VULNERABILIDAD (TIPO, DESCRIPCION)
    VALUES ('PROTECCION', 'Requiere seguimiento de protección humanitaria.')
    RETURNING ID_VULNERABILIDAD INTO V_VULNERABILIDAD(3);
    INSERT INTO VULNERABILIDAD (TIPO, DESCRIPCION)
    VALUES ('ALOJAMIENTO', 'Requiere apoyo temporal de alojamiento.')
    RETURNING ID_VULNERABILIDAD INTO V_VULNERABILIDAD(4);
    INSERT INTO VULNERABILIDAD (TIPO, DESCRIPCION)
    VALUES ('DOCUMENTACION', 'Requiere orientación para documentación.')
    RETURNING ID_VULNERABILIDAD INTO V_VULNERABILIDAD(5);

    -- 20 casos: 10 de una persona y 10 hogares de cuatro integrantes.
    FOR I IN 1..20 LOOP
        INSERT INTO CASO (FECHA_INGRESO, ESTADO)
        VALUES (TRUNC(SYSDATE) - I, 'ACTIVO')
        RETURNING NUM_CASO INTO V_CASOS(I);
    END LOOP;

    -- Perfiles de ejemplo; Field Support Admin registra las entregas.
    INSERT INTO USUARIO (NOMBRE, ROL_SISTEMA, ESTADO)
    VALUES ('Agente administrativo demo', 'R_FIELD_ADMIN', 'ACTIVO')
    RETURNING ID_USER INTO V_USUARIO_ADMIN;

    INSERT INTO USUARIO (NOMBRE, ROL_SISTEMA, ESTADO)
    VALUES ('Agente de terreno demo', 'R_FIELD_GROUND', 'ACTIVO');
    INSERT INTO USUARIO (NOMBRE, ROL_SISTEMA, ESTADO)
    VALUES ('Analista CBI demo', 'R_CBI', 'ACTIVO');
    INSERT INTO USUARIO (NOMBRE, ROL_SISTEMA, ESTADO)
    VALUES ('Auditoria demo', 'R_AUDITORIA_LECTURA', 'ACTIVO');
    INSERT INTO USUARIO (NOMBRE, ROL_SISTEMA, ESTADO)
    VALUES ('Desarrollador demo', 'R_DESARROLLADOR', 'ACTIVO');

    -- Catálogo de 5 modalidades. Cada unidad representa apoyo para una persona.
    INSERT INTO KIT_AYUDA (NOMBRE_KIT, TIPO, DESCRIPCION, ESTADO)
    VALUES ('Higiene para menores', 'HIGIENE', 'Kit individual de higiene para personas menores de 18 años.', 'ACTIVO')
    RETURNING ID_KIT INTO V_KITS(1);
    -- El Script 04 dejó un kit de prueba. Se reutiliza como modalidad
    -- de higiene para adultos para conservar un catálogo de cinco tipos.
    BEGIN
        SELECT ID_KIT
          INTO V_KITS(2)
          FROM KIT_AYUDA
         WHERE NOMBRE_KIT = 'Kit de prueba'
           AND ROWNUM = 1;

        UPDATE KIT_AYUDA
           SET NOMBRE_KIT = 'Higiene para adultos',
               TIPO = 'HIGIENE',
               DESCRIPCION = 'Kit individual de higiene para personas de 18 años o más.',
               ESTADO = 'ACTIVO'
         WHERE ID_KIT = V_KITS(2);

        UPDATE INVENTARIO
           SET CANTIDAD_DISPONIBLE = 40,
               FECHA_ACTUALIZACION = SYSDATE
         WHERE ID_KIT = V_KITS(2);

        IF SQL%ROWCOUNT = 0 THEN
            INSERT INTO INVENTARIO (ID_KIT, CANTIDAD_DISPONIBLE)
            VALUES (V_KITS(2), 40);
        END IF;
    EXCEPTION
        WHEN NO_DATA_FOUND THEN
            INSERT INTO KIT_AYUDA (NOMBRE_KIT, TIPO, DESCRIPCION, ESTADO)
            VALUES ('Higiene para adultos', 'HIGIENE', 'Kit individual de higiene para personas de 18 años o más.', 'ACTIVO')
            RETURNING ID_KIT INTO V_KITS(2);

            INSERT INTO INVENTARIO (ID_KIT, CANTIDAD_DISPONIBLE)
            VALUES (V_KITS(2), 40);
    END;
    INSERT INTO KIT_AYUDA (NOMBRE_KIT, TIPO, DESCRIPCION, ESTADO)
    VALUES ('Efectivo GAM', 'EFECTIVO', 'Apoyo GAM equivalente a USD 20 por persona.', 'ACTIVO')
    RETURNING ID_KIT INTO V_KITS(3);
    INSERT INTO KIT_AYUDA (NOMBRE_KIT, TIPO, DESCRIPCION, ESTADO)
    VALUES ('Efectivo no GAM', 'EFECTIVO', 'Apoyo no GAM equivalente a USD 50 por persona.', 'ACTIVO')
    RETURNING ID_KIT INTO V_KITS(4);
    INSERT INTO KIT_AYUDA (NOMBRE_KIT, TIPO, DESCRIPCION, ESTADO)
    VALUES ('Tarjeta prepago Walmart', 'ALIMENTACION', 'Tarjeta prepago individual para compra de alimentos en Walmart; monto según autorización del programa.', 'ACTIVO')
    RETURNING ID_KIT INTO V_KITS(5);

    -- Inventario de unidades/personas autorizadas para cada modalidad.
    INSERT INTO INVENTARIO (ID_KIT, CANTIDAD_DISPONIBLE) VALUES (V_KITS(1), 30);
    INSERT INTO INVENTARIO (ID_KIT, CANTIDAD_DISPONIBLE) VALUES (V_KITS(3), 30);
    INSERT INTO INVENTARIO (ID_KIT, CANTIDAD_DISPONIBLE) VALUES (V_KITS(4), 30);
    INSERT INTO INVENTARIO (ID_KIT, CANTIDAD_DISPONIBLE) VALUES (V_KITS(5), 20);

    -- Registra 50 personas con fecha de nacimiento y cédula ficticia.
    -- Las primeras 10 pertenecen a casos individuales; las otras 40,
    -- a 10 familias de cuatro personas.
    FOR I IN 1..50 LOOP
        IF I <= 10 THEN
            V_CASO_PERSONA := I;
        ELSE
            V_CASO_PERSONA := 11 + TRUNC((I - 11) / 4);
        END IF;

        INSERT INTO BENEFICIARIO (
            NUM_CASO, ID_VULNERABILIDAD, CEDULA, NOMBRE, APELLIDO,
            DIRECCION, FECHA_NACIMIENTO, ESTADO
        )
        VALUES (
            V_CASOS(V_CASO_PERSONA),
            V_VULNERABILIDAD(MOD(I - 1, 5) + 1),
            'DEMO-HUM-' || TO_CHAR(I, 'FM0000'),
            V_NOMBRES(I),
            V_APELLIDOS(I),
            'Direccion ficticia del caso ' || TO_CHAR(V_CASO_PERSONA, 'FM00'),
            V_NACIMIENTOS(I),
            'ACTIVO'
        )
        RETURNING ID_BENEFICIARIO INTO V_BENEFICIARIOS(I);
    END LOOP;

    -- Entrega una modalidad de higiene por persona, seleccionada según edad.
    FOR I IN 1..50 LOOP
        V_EDAD := TRUNC(MONTHS_BETWEEN(TRUNC(SYSDATE), V_NACIMIENTOS(I)) / 12);
        IF V_EDAD < 18 THEN
            V_KIT_HIGIENE := 1;
        ELSE
            V_KIT_HIGIENE := 2;
        END IF;

        SP_ENTREGA_INSERTAR(
            V_CASOS(CASE WHEN I <= 10 THEN I ELSE 11 + TRUNC((I - 11) / 4) END),
            V_BENEFICIARIOS(I), V_KITS(V_KIT_HIGIENE), V_USUARIO_ADMIN,
            1, V_ID_ENTREGA
        );

        -- Asignación ilustrativa para poblar las tres modalidades. No representa
        -- criterios reales de elegibilidad: esos deben venir de las reglas
        -- del programa y de la evaluación del caso por el personal autorizado.
        -- Aquí los casos 1-10 reciben tarjeta de alimentos, 11-15 GAM y 16-20
        -- apoyo no GAM, siempre una unidad por persona.
        IF I <= 10 THEN
            V_KIT_EFECTIVO := 5;
        ELSIF 11 + TRUNC((I - 11) / 4) <= 15 THEN
            V_KIT_EFECTIVO := 3;
        ELSE
            V_KIT_EFECTIVO := 4;
        END IF;

        SP_ENTREGA_INSERTAR(
            V_CASOS(CASE WHEN I <= 10 THEN I ELSE 11 + TRUNC((I - 11) / 4) END),
            V_BENEFICIARIOS(I), V_KITS(V_KIT_EFECTIVO), V_USUARIO_ADMIN,
            1, V_ID_ENTREGA
        );
    END LOOP;

    DBMS_OUTPUT.PUT_LINE('Carga humanitaria completada.');
    DBMS_OUTPUT.PUT_LINE('20 casos; 10 individuales y 10 familiares.');
    DBMS_OUTPUT.PUT_LINE('50 personas beneficiarias con nombres y fecha de nacimiento ficticios.');
    DBMS_OUTPUT.PUT_LINE('5 modalidades de apoyo y 100 entregas individuales.');
    DBMS_OUTPUT.PUT_LINE('La auditoria se genero automaticamente para las entregas.');
    COMMIT;
EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK TO CARGA_DEMO_HUMANITARIA;
        RAISE;
END;
/

/* Verificación de personas, tipos de apoyo y relaciones familiares. */
SELECT LPAD(TO_CHAR(C.NUM_CASO), 3, '0') AS CASO,
       COUNT(B.ID_BENEFICIARIO) AS PERSONAS_EN_CASO,
       LISTAGG(B.NOMBRE || ' ' || B.APELLIDO, '; ')
           WITHIN GROUP (ORDER BY B.ID_BENEFICIARIO) AS INTEGRANTES
FROM CASO C
JOIN BENEFICIARIO B ON B.NUM_CASO = C.NUM_CASO
WHERE B.CEDULA LIKE 'DEMO-HUM-%'
GROUP BY C.NUM_CASO
ORDER BY C.NUM_CASO;

/* Edad calculada y clasificación a partir de la fecha de nacimiento. */
SELECT NOMBRE,
       APELLIDO,
       FECHA_NACIMIENTO,
       TRUNC(MONTHS_BETWEEN(TRUNC(SYSDATE), FECHA_NACIMIENTO) / 12) AS EDAD,
       CASE
           WHEN TRUNC(MONTHS_BETWEEN(TRUNC(SYSDATE), FECHA_NACIMIENTO) / 12) < 18
               THEN 'MENOR'
           ELSE 'ADULTO'
       END AS GRUPO_EDAD
FROM BENEFICIARIO
WHERE CEDULA LIKE 'DEMO-HUM-%'
ORDER BY NUM_CASO, ID_BENEFICIARIO;

/* Conteos de esta carga: 5 vulnerabilidades, 20 casos, 5 usuarios,
   5 kits, 50 beneficiarios, 5 filas de inventario, 100 entregas y 100 auditorías. */
SELECT 'VULNERABILIDAD' AS TABLA, COUNT(*) AS REGISTROS
FROM VULNERABILIDAD
WHERE DESCRIPCION IN (
    'Requiere apoyo para acceso a alimentos.',
    'Requiere apoyo relacionado con necesidades de salud.',
    'Requiere seguimiento de protección humanitaria.',
    'Requiere apoyo temporal de alojamiento.',
    'Requiere orientación para documentación.'
)
UNION ALL
SELECT 'CASO', COUNT(*)
FROM CASO C
WHERE EXISTS (
    SELECT 1 FROM BENEFICIARIO B
    WHERE B.NUM_CASO = C.NUM_CASO AND B.CEDULA LIKE 'DEMO-HUM-%'
)
UNION ALL
SELECT 'USUARIO', COUNT(*) FROM USUARIO WHERE NOMBRE LIKE '% demo'
UNION ALL
SELECT 'KIT_AYUDA', COUNT(*) FROM KIT_AYUDA WHERE NOMBRE_KIT IN (
    'Higiene para menores', 'Higiene para adultos', 'Efectivo GAM',
    'Efectivo no GAM', 'Tarjeta prepago Walmart'
)
UNION ALL
SELECT 'BENEFICIARIO', COUNT(*) FROM BENEFICIARIO WHERE CEDULA LIKE 'DEMO-HUM-%'
UNION ALL
SELECT 'INVENTARIO', COUNT(*)
FROM INVENTARIO I JOIN KIT_AYUDA K ON K.ID_KIT = I.ID_KIT
WHERE K.NOMBRE_KIT IN (
    'Higiene para menores', 'Higiene para adultos', 'Efectivo GAM',
    'Efectivo no GAM', 'Tarjeta prepago Walmart'
)
UNION ALL
SELECT 'ENTREGA', COUNT(*)
FROM ENTREGA E JOIN BENEFICIARIO B ON B.ID_BENEFICIARIO = E.ID_BENEFICIARIO
WHERE B.CEDULA LIKE 'DEMO-HUM-%'
UNION ALL
SELECT 'AUDITORIA', COUNT(*)
FROM AUDITORIA A
JOIN ENTREGA E ON E.ID_ENTREGA = A.ID_REGISTRO
JOIN BENEFICIARIO B ON B.ID_BENEFICIARIO = E.ID_BENEFICIARIO
WHERE B.CEDULA LIKE 'DEMO-HUM-%' AND A.ACCION = 'INSERTAR'
ORDER BY 1;

/* Muestra las cinco modalidades y sus descripciones de negocio. */
SELECT ID_KIT, NOMBRE_KIT, TIPO, DESCRIPCION
FROM KIT_AYUDA
WHERE NOMBRE_KIT IN (
    'Higiene para menores', 'Higiene para adultos', 'Efectivo GAM',
    'Efectivo no GAM', 'Tarjeta prepago Walmart'
)
ORDER BY ID_KIT;
