# Revisión estructural y de calidad · Lab 2 (`citas-api`)

- **Revisor:** Santiago Colomer (`@santiloc`)
- **Alcance:** Arquitectura hexagonal (`src/citas_api/`), contratos `import-linter`, suite de caracterización y unitaria, y gates `G0`–`G3`.
- **Fecha:** 2026-12-11

## 1. Lista de comprobación estructural

| Criterio | Estado | Verificación |
| :--- | :---: | :--- |
| Separación en capas (`dominio`, `aplicacion`, `adaptadores`, `api`) | OK | El núcleo de `dominio` solo define entidades, errores y protocolos (`typing.Protocol`), sin importar FastAPI ni SQLAlchemy. |
| Contratos de dependencia automáticos (`import-linter`) | OK | 3 de 3 contratos (`Dominio independiente`, `Aplicacion no depende de adaptadores ni api`, `Adaptadores no dependen de api`) cumplidos. |
| Complejidad ciclomática $V(G) \le 6$ | OK | Verificado con `ruff check --select C901`; el antiguo `reservar` ($V(G)=13$) quedó descompuesto en reglas cohesivas. |
| Cobertura y determinismo de pruebas | OK | 12 pruebas de caracterización (con `@pytest.mark.parametrize`) + 12 pruebas unitarias en memoria (~2 ms/prueba, 98 % de cobertura). |
| Seguridad SAST, SCA y secretos | OK | Eliminada `python-multipart==0.0.17` (4 CVE altas), parametrizada consulta SQL en `repositorio_sql.py` y añadida regla Semgrep propia. |
| Gobernanza y trazabilidad (`G0`–`G3`) | OK | `pre-commit` local, CI en GitHub Actions, SonarQube Cloud (`Sonar way`), `CODEOWNERS` y ruleset `main protegida`. |

## 2. Hallazgos de revisión (Conventional Comments)

1. **`suggestion (non-blocking):`** Extraer el formateo de mensajes SMS en `aplicacion/citas.py` a un constructor de plantilla dedicado para facilitar la internacionalización futura sin tocar los casos de uso.
2. **`nitpick (non-blocking):`** Unificar los nombres de parámetros de fecha (`inicio` vs `fecha_hora`) entre esquemas Pydantic de `api/app.py` y entidades de `dominio/modelos.py`.
3. **`praise:`** Excelente aislamiento de `StubReloj`, `FakeRepositorioCitas` y `SpyNotificador` en `tests/unit/dobles.py`, permitiendo ejecutar toda la lógica de negocio sin contenedores Docker.
