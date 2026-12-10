# Diagramas Backend

Ocho diagramas para profundizar en Gestión Empresarial desde la petición hasta la base de datos. Usa el [[01-Backend/Diagramas/Mapa de Arquitectura Backend.canvas|Canvas navegable]] para recorrer el flujo y abrir las notas.

| Mapa | Pregunta que responde |
| --- | --- |
| A · [[Arquitectura Backend#Arquitectura general de Gestión Empresarial|Arquitectura general]] | ¿Dónde termina HTTP y dónde empiezan la seguridad, el negocio y la persistencia? |
| B · [[Ciclo de vida de una petición HTTP]] | ¿Qué atraviesa la petición, qué vuelve al cliente y dónde puede fallar? |
| C · [[FastAPI#Ciclo de vida de FastAPI|Ciclo de vida de FastAPI]] | ¿Qué se prepara al arrancar, qué dura una petición y qué se libera al apagar? |
| D · [[Autenticación#De inicio de sesión a identidad verificada|Autenticación y JWT]] | ¿Quién emite el token y cómo se verifica la identidad? |
| E · [[Autorización y RBAC#Flujo de autorización|Autorización y RBAC]] | ¿Cómo se decide qué puede hacer el UUID autenticado? |
| F · [[CORS#Preflight y solicitud real|CORS y preflight]] | ¿Qué negocia el navegador antes de enviar el Bearer token? |
| G · [[Transacciones#Persistencia y transacciones|Persistencia y transacciones]] | ¿Cómo se guarda un cargo y qué cambia si el nombre está duplicado? |
| H · [[Diagnóstico de errores]] | ¿Qué revisar primero según el síntoma? |

**Colores del mapa general:** azul para HTTP, magenta para seguridad, verde azulado para aplicación y contratos, ámbar para negocio y violeta para persistencia.

**Recorrido de repaso.** Empieza en A y B. Sigue D–F para explicar por qué una petición puede detenerse antes de entrar al negocio. Continúa en G para comparar una alta y un conflicto. Usa H para practicar el diagnóstico. C se estudia aparte porque describe el proceso de aplicación, que aloja muchas peticiones.
