# Sistema de Gestión de Asistencia Humanitaria

Proyecto académico desarrollado para apoyar el control de casos, personas beneficiarias, kits de ayuda, inventario y entregas. Su propósito es mantener relacionada la información de cada operación y facilitar el seguimiento de las existencias y los movimientos registrados.

## Funcionalidades

- Administración de casos y personas beneficiarias.
- Gestión de kits de ayuda e inventario.
- Registro, consulta, actualización y eliminación de entregas.
- Validación del estado del caso y del beneficiario antes de registrar una entrega.
- Verificación de existencias disponibles.
- Registro de movimientos de entrega en auditoría.
- Control de acceso mediante usuarios, roles y permisos.
- Cálculo de edad y grupo etario a partir de la fecha de nacimiento.
- Pruebas de concurrencia y atomicidad.

## Tecnologías

- Oracle Database
- SQL y PL/SQL
- Python
- Tkinter
- `python-oracledb`

## Componentes de la solución

La base de datos relacional organiza la información del sistema. Los procedimientos almacenados ejecutan las operaciones y validaciones del negocio; la función `FN_EXISTENCIAS_KIT` consulta las unidades disponibles; y el trigger `TR_ENTREGA_AUDITORIA` registra los cambios realizados sobre las entregas.

La aplicación de escritorio, desarrollada con Python y Tkinter, permite interactuar con los módulos del sistema. Los bloques anónimos incluidos en los scripts se utilizaron para cargar datos de demostración y probar operaciones, estados, concurrencia y `ROLLBACK`.

## Pruebas

Se probaron las operaciones de entrega y su efecto en el inventario, las validaciones para casos y beneficiarios inactivos, el registro de auditoría y la reversión de una operación mediante `ROLLBACK`.

También se probó la concurrencia usando dos sesiones sobre el mismo inventario. La segunda sesión esperó el bloqueo de la primera y volvió a validar las existencias después del `COMMIT`. La operación se rechazó cuando el saldo ya no era suficiente.

## Alcance

Este es un prototipo académico con datos ficticios. Las validaciones implementadas representan las reglas definidas para el proyecto; el sistema no determina la elegibilidad real de una persona para recibir asistencia.

## Ejecución

Para ejecutar el proyecto, se requiere configurar una conexión a Oracle Database y contar con los objetos y permisos definidos en los scripts SQL. La aplicación utiliza credenciales de conexión configuradas en el entorno local; no se deben publicar contraseñas ni otros datos sensibles en el repositorio.
