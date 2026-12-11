# ADR-0003 · Eliminar python-multipart en lugar de mantenerla actualizada

- **Estado:** Aceptada
- **Fecha:** 2026-12-11
- **Contexto:** En el gate `G1 · SCA (Trivy)`, el escáner bloqueó el Pull Request al detectar cuatro vulnerabilidades de severidad `HIGH` (entre ellas `CVE-2024-53981`) en `python-multipart==0.0.17`. Al auditar el código fuente (`grep -rn "multipart\|Form(\|UploadFile" src/`), se comprobó que ningún endpoint de `citas-api` ni ninguna dependencia transitiva utiliza formularios multipart ni subida de archivos (se había añadido originalmente para una funcionalidad aplazada de justificantes médicos).

## Alternativas consideradas

1. **Actualizar `python-multipart` a `>=0.0.34`:** Elimina las CVE conocidas, pero mantiene en el entorno de producción una dependencia innecesaria que amplía la superficie de ataque y obliga a gestionar futuras alertas de seguridad.
2. **Aceptar el riesgo mediante `.trivyignore`:** Inaceptable porque la dependencia ni siquiera se usa en la aplicación.
3. **Eliminar `python-multipart` de `requirements.in` y regenerar `requirements.txt` (elegida):** Reduce la superficie de ataque eliminando código de terceros sin uso y cierra de raíz las alertas tanto en Trivy como en Dependabot.

## Decisión

Eliminar `python-multipart` de `requirements.in` y regenerar el lockfile `requirements.txt` con `pip-compile --strip-extras`.

## Consecuencias

- **Positivas:** Cero vulnerabilidades `HIGH`/`CRITICAL` en `G1 · SCA (Trivy)`, menor tamaño de imagen Docker y cierre automático de las alertas de Dependabot sin necesidad de mantener parches sobre una librería sin uso.
- **Riesgos aceptados:** Si en un laboratorio futuro se implementa la subida de justificantes médicos (`UploadFile` / `Form`), habrá que volver a añadir `python-multipart` en una versión parcheada mediante su correspondiente PR.
