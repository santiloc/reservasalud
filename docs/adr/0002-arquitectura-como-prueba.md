# ADR-0002 · Arquitectura como prueba automática con import-linter

- **Estado:** Aceptada
- **Fecha:** 2026-12-11
- **Contexto:** Tras migrar `citas-api` a puertos y adaptadores (`ADR-0001`), la regla arquitectónica fundamental es que `citas_api.dominio` permanece puro (sin dependencias de FastAPI, Pydantic, SQLAlchemy, psycopg o smtplib) y que `citas_api.aplicacion` solo depende del dominio y sus puertos. Sin un control automático, cualquier PR futuro podría introducir un import directo o transitivo hacia infraestructura y degradar de nuevo el acoplamiento.

## Alternativas consideradas

1. **Revisión manual en Pull Requests:** Depender exclusivamente de que el revisor detecte imports prohibidos leyendo los diffs. Descartada porque es propensa a errores humanos y no detecta dependencias transitivas ocultas en cadenas de imports.
2. **Prueba propia con el módulo `ast` de Python:** Escribir un test en `pytest` que recorra los árboles sintácticos buscando imports prohibidos. Descartada porque reinventaría el análisis de grafos de dependencias (incluidas dependencias transitivas y contratos por capas) que `import-linter` ya resuelve de forma declarativa.
3. **Contratos ejecutables con `import-linter` en `pyproject.toml` (elegida):** Definir un contrato `layers` (`api > adaptadores > aplicacion > dominio`) y dos contratos `forbidden` con `include_external_packages = true`, ejecutados tanto en `G0` (`pre-commit`) como en `G1` (CI).

## Decisión

Declarar tres contratos de arquitectura en `pyproject.toml` verificados mediante `lint-imports` en cada commit local (`G0`) y en cada Pull Request (`G1`).

## Consecuencias

- **Positivas:** Cualquier violación directa o transitiva de las fronteras entre capas falla en segundos antes de llegar a revisión humana (verificado en la prueba de fuego `E11a`, donde un import en `dominio/modelos.py` rompe también el contrato de `aplicacion` por transitividad).
- **Riesgos aceptados:** Un desarrollador podría añadir excepciones (`ignore_imports`) en `pyproject.toml` para silenciar un fallo; mitigamos este riesgo exigiendo revisión de `CODEOWNERS` (`G3`) y justificación en una ADR para modificar `pyproject.toml`.
