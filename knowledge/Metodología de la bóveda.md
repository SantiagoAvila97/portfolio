# Metodología de la bóveda

La bóveda documenta cómo funciona lo que estamos estudiando y qué evidencia tenemos de cada práctica.

1. **Abrir cada fase con un MOC.** Desde HOME, apunta al mapa de la fase cuando empiece su estudio. El MOC dirige a los fundamentos y recorridos; cada nota enlaza al concepto que explica su siguiente decisión o dependencia.
2. **Dibujar el sistema y su comportamiento.** Incluir arquitectura, procesos, ciclos de vida y fallos que merezcan diagnóstico. Usar secuencias para intercambios, diagramas entidad-relación para datos y flujos para decisiones. Mantener un Canvas navegable cuando el recorrido tenga ramas importantes.
3. **Anclar los ejemplos a evidencia.** Enlazar fragmentos del repositorio a un commit, separar lo implementado de lo estudiado y lo pendiente, y registrar causas de errores solo cuando estén confirmadas. Agregar equivalencias con tecnologías previas cuando aclaren una responsabilidad.
4. **Conservar una fuente principal por concepto.** Ampliar una nota existente antes de abrir otra. Enlazar hacia prerrequisitos y conceptos relacionados cuando la relación ayude a explicar el sistema. Revisar referencias internas, sintaxis Mermaid y nodos del Canvas.
5. **Registrar el progreso por separado.** Distinguir evaluación, práctica confirmada, pruebas automatizadas y verificación funcional pendiente. Los secretos y datos personales se mantienen fuera de la bóveda.

Este criterio seguirá vigente en Frontend Architecture, Applied AI, RAG, Agentic AI y Production AI. Las relaciones con fases previas se añaden cuando exista una dependencia técnica estudiada.

## Grafo y navegación visual

- En Graph View, conserva una entrada por fase y ramas que indiquen una relación conceptual directa. Mantén los detalles, errores y ejemplos dentro de las notas y de sus diagramas Mermaid.
- Reserva las conexiones transversales para casos donde ayuden a estudiar el siguiente paso. Un componente que aparece en un diagrama no necesita un enlace wiki desde cada nota que lo menciona.
- Usa el filtro «Search files» de Graph View para dejar fuera los Canvas, la carpeta auxiliar `Diagramas`, la metodología y el registro de progreso. Conserva su navegación desde HOME o el MOC, fuera del grafo principal.
- Mantén un Canvas por fase con un recorrido vertical y ramas laterales. Las tarjetas deben abrir notas existentes o sus secciones. El Canvas muestra el flujo de ejecución; el grafo muestra relaciones entre conceptos.

[[Backend|Ejemplo de MOC para Backend]]
