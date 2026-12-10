# Metodología de la bóveda

La bóveda documenta cómo funciona lo que estamos estudiando y qué evidencia tenemos de cada práctica.

1. **Abrir cada fase con un MOC.** Desde HOME, enlaza al índice de la fase al comenzar su estudio. Usa un recorrido principal y ramas breves con enlaces a las notas.
2. **Explicar el comportamiento dentro de las notas.** Usa Mermaid para procesos, secuencias, ciclos de vida, relaciones de datos y diagnóstico.
3. **Anclar los ejemplos a evidencia.** Enlazar fragmentos del repositorio a un commit, separar lo implementado de lo estudiado y lo pendiente, y registrar causas de errores solo cuando estén confirmadas. Agregar equivalencias con tecnologías previas cuando aclaren una responsabilidad.
4. **Conservar una fuente principal por concepto.** Ampliar una nota existente antes de abrir otra. Enlazar hacia prerrequisitos y conceptos relacionados cuando la relación ayude a explicar el sistema. Revisar referencias internas y sintaxis Mermaid, y comprobar en Obsidian los enlaces del Canvas.
5. **Registrar el progreso por separado.** Distinguir evaluación, práctica confirmada, pruebas automatizadas y verificación funcional pendiente. Los secretos y datos personales se mantienen fuera de la bóveda.

Este criterio seguirá vigente en Frontend Architecture, Applied AI, RAG, Agentic AI y Production AI. Las relaciones con fases previas se añaden cuando exista una dependencia técnica estudiada.

## Grafo y navegación visual

- Usa Graph View como explorador secundario de relaciones conceptuales. Mantén los detalles, errores y ejemplos dentro de las notas y de sus diagramas Mermaid.
- Reserva las conexiones transversales para casos donde ayuden a estudiar el siguiente paso. Un componente que aparece en un diagrama no necesita un enlace wiki desde cada nota que lo menciona.
- Usa el filtro «Search files» de Graph View para dejar fuera los apoyos visuales de `Diagramas`, la metodología y el registro de progreso. Conserva su navegación desde HOME o el MOC.
- Usa **Markdown** para las notas y los MOC, **Mermaid** para los procesos internos y **Canvas de Obsidian** para recorridos visuales con enlaces a las notas.

## Formato breve de estudio

Empieza por **qué es** y **qué problema resuelve**. Muestra **cómo funciona** con un diagrama si aclara el recorrido. Explica **su responsabilidad en nuestro sistema**, presenta **un ejemplo real del código** y termina con **qué conviene recordar**. Si otra nota ya explica un concepto, enlázala en lugar de repetir la explicación.

[[Backend|Ejemplo de MOC para Backend]]
