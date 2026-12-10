# JWT

Un JWT firmado transporta claims. El access token de Supabase usa este formato. Su estructura permite leer parte del contenido, pero la aceptación debe depender de una verificación, no de la mera decodificación.

```mermaid
flowchart LR
    JWT["JWT de acceso"] --> H["Header: tipo y algoritmo"]
    JWT --> P["Payload: claims como sub y exp"]
    JWT --> S["Signature: prueba de integridad y autenticidad"]
    H -->|separado por punto| P
    P -->|separado por punto| S
```

- **Header.** Describe el tipo y el algoritmo declarado.
- **Payload.** Contiene claims. Por ejemplo, `sub` identifica al sujeto y `exp` expresa el vencimiento. El contenido codificado no está cifrado por defecto.
- **Signature.** Permite comprobar que el header y el payload no se alteraron y que proceden de un firmante válido.

En el flujo real, FastAPI obtiene el UUID de la respuesta verificada de Supabase Auth. Los roles vienen de PostgreSQL. El **access token** se envía en las llamadas protegidas y vence. El **refresh token** sirve a un cliente de Auth para obtener nuevos tokens; el backend de Portfolio no implementa un flujo de refresco ni emite JWT propios.

[Uso del access token en el código](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/src/gestion_empresarial_api/services/supabase_auth.py)
