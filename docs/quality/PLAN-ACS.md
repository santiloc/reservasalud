# Plan de ACS · ReservaSalud · v0.1

<!--
Estructura de las diapositivas 3.8.3 (contenido mínimo de cada sección) y 3.8.4
(extracto del plan v3.2 de ReservaSalud) del Tema 3.
Este documento explica el QUÉ y el PORQUÉ. El CÓMO ejecutable vive en el repositorio:
.github/workflows/, .pre-commit-config.yaml, pyproject.toml, sonar-project.properties...
Cada cambio de este plan se hace por Pull Request, como el código.
-->

| Versión | Fecha | Autor | Cambios |
|---|---|---|---|
| 0.0 | — | — | Plantilla vacía |
| 0.1 | 2026-12-11 | E012 (`santiloc`) | Primera versión del plan para el Lab 2 a partir de la línea base (`v0.9`) |

## 1. Propósito, alcance y contexto  ·  Lab 2
Este Plan de Aseguramiento de la Calidad del Software (ACS) establece los estándares, controles automáticos, revisiones y criterios de aceptación aplicables al servicio **`citas-api`** de **ReservaSalud**, desde la línea base (`v0.9`, commit `4db7461`, 431 LOC) hasta su despliegue continuo.

- **Usuarios y contexto:** Pacientes que reservan, consultan y cancelan citas médicas a través de la API REST, y personal clínico/administrativo que gestiona agendas por especialidad (`cardiologia`, `dermatologia`, `medicina_general`).
- **Características críticas ISO/IEC 25010:**
  - **Seguridad (Confidencialidad e Integridad):** Protección estricta de datos personales de salud frente a accesos no autorizados (inyección SQL en consultas por teléfono, exposición de credenciales o PII).
  - **Adecuación funcional y Fiabilidad:** Cumplimiento exacto de las reglas de negocio (horarios de `08:00` a `19:30`, intervalos de 15 min, días laborables, duraciones por especialidad y antelación mínima de 24 h para cancelar) y aislamiento frente a fallos externos (PostgreSQL, SMTP).
  - **Mantenibilidad (Analizabilidad y Modificabilidad):** Reducción de la complejidad ciclomática y desacoplamiento de dependencias externas para facilitar pruebas rápidas y deterministas.
- **Requisitos de calidad medibles (objetivos Lab 2):**
  - `0` vulnerabilidades críticas o altas abiertas (rating **A** de seguridad en SonarQube Cloud).
  - Complejidad ciclomática $V(G) \le 6$ en toda función nueva o refactorizada (frente al máximo inicial de `13` en `reservar`).
  - Cobertura de pruebas unitarias y de integración $\ge 80\%$ en `src/citas_api/` y `0` errores de estilo (`ruff check`).

## 2. Marco normativo  ·  Lab 2
- **RGPD (Reglamento (UE) 2016/679):** Aplica directamente porque ReservaSalud trata datos relativos a la salud (categoría especial, art. 9), identificando a pacientes mediante nombre, teléfono y especialidad médica. Exige confidencialidad desde el diseño (art. 25), control de acceso y minimización de exposición en logs y respuestas HTTP.
- **NIS2 (Directiva (UE) 2022/2555) y CRA (Reglamento de Ciberresiliencia):** El sector sanitario es entidad esencial en NIS2, exigiendo gestión de riesgos de ciberseguridad, seguridad en la cadena de suministro de dependencias y notificación/remediación ágil de vulnerabilidades.
- **ENS (Esquema Nacional de Seguridad, RD 311/2022):** Referencia obligatoria si ReservaSalud presta servicios o se integra con entidades del sector público sanitario español (categoría media/alta por tratar datos de salud).
- **AI Act (Reglamento (UE) 2024/1689):** Aplica de forma preventiva al futuro módulo de IA de optimización de huecos: exige transparencia hacia el usuario, supervisión humana en decisiones que afecten al acceso asistencial y trazabilidad de los datos empleados.

## 3. Organización y roles  ·  Lab 2
Para mitigar el *bus factor* de 1 detectado en el diagnóstico (`80 %` de los cambios de `servicio_citas.py` concentrados en Marta Ruiz), las responsabilidades se reparten explícitamente:

| Actividad / Decisión | Autor del cambio | Revisor par | Responsable ACS / Release |
| :--- | :---: | :---: | :---: |
| Implementar cambio y pruebas en rama temática | **R** | **C** | **I** |
| Ejecutar comprobaciones locales (`ruff`, `pytest`) | **R** | **I** | **I** |
| Revisar Pull Request (`.github/pull_request_template.md`) | **C** | **A / R** | **I** |
| Aprobar cambios en `docs/plan-acs.md` y CI | **C** | **R** | **A** |
| Gestionar avisos de seguridad y *Quality Gate* | **R** | **C** | **A** |

*(R = Responsable de ejecución, A = Aprobador final, C = Consultado, I = Informado)*

- **Propiedad del código (`CODEOWNERS`) y revisión:** Ningún cambio entra en `main` sin Pull Request. Al cierre del Lab 2 se exige al menos **1 aprobación externa** de un par antes de permitir *Squash and merge*.

## 4. Objetivos de calidad (SLI, SLO y presupuesto de error)  ·  Lab 5
<!-- Se completa en el Lab 5. -->

## 5. Estándares y Definition of Done  ·  Lab 2
- **Estilo y formato:** Código Python conforme a PEP 8 verificado con **Ruff** (`ruff check src tests` y `ruff format --check`).
- **Convenciones Git:** Ramas temáticas con prefijo (`feat/`, `fix/`, `refactor/`, `test/`, `docs/`, `ci/`) y mensajes siguiendo **Conventional Commits 1.0.0** (`feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `ci:`, `chore:`).
- **Uso de IA:** Cualquier fragmento generado o asistido por IA debe ser revisado, probado por el autor y declarado en `docs/lab2-ia.md`. Prohibido subir archivos de configuración de agentes autónomos.
- **Definition of Done (DoD) de un Pull Request:**
  1. Código implementado en rama independiente y plantilla de PR completada.
  2. Pruebas unitarias y de integración pasando al 100 % sin depender de servicios reales cuando sean unitarias.
  3. Cumplimiento de los umbrales de estilo (`0` errores Ruff) y complejidad ciclomática ($V(G) \le 6$).
  4. Pipeline de CI en GitHub Actions y *Quality Gate* de SonarQube Cloud en verde.
  5. Sin secretos, contraseñas ni datos reales de pacientes en el código o historial.
  6. Documentación (`docs/plan-acs.md`, `docs/lab2-bitacora.md` e índice de evidencias) actualizada si el cambio afecta a arquitectura, reglas o métricas.

## 6. Estrategia de pruebas  ·  Lab 2 (inicio) y Lab 3
- **Pirámide de pruebas:**
  1. **Pruebas de caracterización (`tests/caracterizacion/`):** Capturan el comportamiento observable actual de `citas-api` antes de refactorizar para garantizar cero regresiones.
  2. **Pruebas unitarias con dobles (`tests/unitarias/`):** Prueban `ServicioCitas` en milisegundos aislando las tres dependencias externas identificadas (flechas rojas): `RepositorioCitas` (en memoria), `Notificador` (espía/doble) y `Reloj` (reloj fijo controlable). Cubren todos los caminos independientes definidos por $V(G)$.
  3. **Pruebas de integración y seguridad (`tests/integracion/`):** Verifican los endpoints HTTP con FastAPI, la persistencia real en PostgreSQL y la resistencia frente a cargas de inyección SQL.
- **Cobertura y entornos:** Objetivo $\ge 80\%$ de cobertura de líneas en `src/citas_api/` medida con `pytest --cov`. Ejecución determinista local y en CI mediante contenedores Docker (`postgres` y `mailpit` en `compose.yaml`).

## 7. Quality Gates  ·  Lab 2 (G0–G3), Lab 3 (G5), Lab 4 (G4), Lab 5 (G6)
En el **Lab 2** se establecen cuatro puertas de calidad (*Quality Gates*) progresivas:

| Gate | Momento | Criterio y umbral | Acción | Responsable | Evidencia |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **G0 · Pre-commit / Local** | Antes de cada commit/push | `ruff check` sin errores, `ruff format --check` limpio y detección de secretos | **Hard** (bloquea commit local) | Autor del cambio | Configuración `.pre-commit-config.yaml` / `E7` |
| **G1 · Pull Request (CI rápido)** | Al abrir o actualizar PR hacia `main` | `ruff check`, `pytest` (unitarias y caracterización), complejidad $V(G) \le 6$ en código nuevo y plantilla de PR | **Hard** (bloquea fusión del PR) | Pipeline GitHub Actions (`ci.yml`) | Ejecución verde de Actions en PR |
| **G2 · Análisis estático y seguridad** | En cada PR y en `main` | *Quality Gate* de SonarQube Cloud en verde: `0` vulnerabilidades nuevas, deuda técnica $\le 5\%$ (rating A), cobertura nueva $\ge 80\%$ | **Hard** (bloquea fusión si falla) | SonarQube Cloud / Revisor par | Panel SonarQube Cloud y API de métricas |
| **G3 · Revisión humana y rama protegida** | Antes de *Squash and merge* | Ruleset `main protegida` activo (sin *push* directo, revisión de plantilla y aprobación de par en cierre) | **Hard** (bloquea fusión en GitHub) | Revisor par / Maintainer | Ruleset activo y PR fusionados (`E2`, `E12`) |

*(Los gates G4, G5 y G6 se completan en los Labs 3, 4 y 5.)*

## 8. Seguridad y cadena de suministro  ·  Lab 2 y Lab 4
- **Análisis estático de seguridad (SAST) y codificación segura:** Prohibida la interpolación o concatenación de entradas de usuario en sentencias SQL; todas las consultas deben emplear parámetros enlazados (*bind parameters*). Verificado automáticamente por SonarQube Cloud y reglas de seguridad en Ruff (`S`).
- **Análisis de composición de software (SCA):** Dependencias directas declaradas en `requirements.in` y fijadas en `requirements.txt`. Vigilancia continua mediante **GitHub Dependabot** (alertas de seguridad y actualizaciones semanales automáticas).
- **Gestión de secretos:** Prohibido incluir claves, contraseñas o tokens en el repositorio; detección automática mediante hooks de pre-commit y GitHub Secret Scanning.
- **Plazos máximos de corrección por severidad (SLA):**
  - **Crítica (CVSS 9.0–10.0):** Máximo **48 horas**.
  - **Alta (CVSS 7.0–8.9):** Máximo **7 días** (aplicado a la inyección SQL en `historial`, registrada en el *draft security advisory* `GHSA-x5jx-5frv-c84c`).
  - **Media (CVSS 4.0–6.9):** Máximo **30 días** (dentro del sprint).
  - **Baja (CVSS 0.1–3.9):** Planificada como mejora de mantenimiento.

## 9. Despliegue y gestión de cambios  ·  Lab 4

## 10. Observabilidad e incidentes  ·  Lab 5

## 11. Fiabilidad y resiliencia  ·  Lab 5

## 12. Métricas e informes  ·  Lab 2 (línea base) y Lab 5
Las métricas de línea base medidas en la rama `main` (commit `4db7461`, Parte C) constituyen la referencia oficial contra la que se evalúa toda mejora del Lab 2:

| Métrica | Herramienta / Fuente | Línea base (`main`) | Meta Lab 2 |
| :--- | :--- | :---: | :---: |
| Líneas de código de producción (LOC) | SonarQube Cloud (`E4`) | `431` | Referencia de tamaño |
| Mantenibilidad y deuda técnica | SonarQube Cloud (`E4`) | Rating `A` · `89 min` (`0.7%`, `10` issues) | Rating `A` ($\le 5\%$), `0` issues nuevos |
| Seguridad | SonarQube Cloud (`E4`) | Rating `E` · `7` issues (`0` hotspots) | Rating `A` · `0` vulnerabilidades críticas/altas |
| Duplicación de código | SonarQube Cloud (`E4`) | `0.0%` | $\le 3.0\%$ |
| Complejidad ciclomática $V(G)$ | Ruff `C901` (`E5`) | Máx. `13` (`reservar`), suma `23` en `servicio_citas.py` | $\le 6$ por función nueva/refactorizada |
| Hotspot principal y *bus factor* | Historial Git (`E5`) | `servicio_citas.py` (puntuación `230`, *bus factor* `1`) | Reducción de complejidad y revisión compartida |

## 13. Riesgos  ·  Lab 2

| ID | Riesgo identificado | Probabilidad | Impacto | Mitigación en el Lab 2 |
| :--- | :--- | :---: | :---: | :--- |
| **R1** | Exposición de datos médicos de todos los pacientes por inyección SQL en `historial` (`GHSA-x5jx-5frv-c84c`) | Alta | Crítico | Sustituir concatenación SQL por parámetros enlazados (`:telefono`), añadir prueba de seguridad y verificar en SonarQube Cloud |
| **R2** | Pérdida de conocimiento por *bus factor* = 1 en `servicio_citas.py` (`80 %` commits de Marta Ruiz) | Media | Alto | Descomponer `ServicioCitas`, documentar reglas en pruebas unitarias legibles y exigir revisión por pares en PR |
| **R3** | Regresiones al refactorizar `reservar` ($V(G)=13$) por alto acoplamiento con PostgreSQL, SMTP y reloj | Alta | Alto | Crear pruebas de caracterización previas y extraer puertos/adaptadores (`RepositorioCitas`, `Notificador`, `Reloj`) |
| **R4** | Introducción de código sin pruebas, con estilo inconsistente o secretos en `main` | Media | Medio | Activar pre-commit (`G0`), pipeline CI en GitHub Actions (`G1`), SonarQube (`G2`) y ruleset `main protegida` (`G3`) |

## 14. Mejora continua y revisión  ·  Lab 2
- **Frecuencia de revisión:** El Plan de ACS se revisa al finalizar cada hito o sesión de laboratorio (pasando de `v0.1` en la Parte D a `v0.2` al cierre del Lab 2) y tras cualquier incidente de seguridad o fallo recurrente en los *Quality Gates*.
- **Aprobación:** Todo cambio sobre `docs/plan-acs.md` se tramita obligatoriamente mediante Pull Request con descripción justificada, aprobado por el responsable de ACS/revisor par y fusionado mediante *Squash and merge*.
- **Historial y trazabilidad:** El registro histórico de versiones queda reflejado en la tabla de control de cabecera de este documento, en el historial de PR de GitHub y en las entradas de `docs/lab2-bitacora.md`.

## Requisitos de calidad medibles (RC-n)

- **RC-1 (Fiabilidad / Corrección funcional):** El 100 % de las pruebas de caracterización (≥ 12 casos) y unitarias deben pasar antes de fusionar cualquier Pull Request en `main`.
- **RC-2 (Mantenibilidad / Cobertura):** La cobertura de pruebas sobre código nuevo en SonarQube Cloud debe ser ≥ 80 % y la deuda técnica nueva debe mantener calificación `A` (`new_reliability_rating = 1`, `new_maintainability_rating = 1`).
- **RC-3 (Seguridad / SAST y Secretos):** 0 vulnerabilidades `HIGH`/`CRITICAL` en Trivy, 0 hallazgos bloqueantes en Semgrep (incluida la regla propia `sql-construida-con-cadenas`) y 0 secretos filtrados en `Gitleaks`.
- **RC-4 (Arquitectura):** 3 de 3 contratos de `import-linter` cumplidos (`0 broken`), garantizando que `citas_api.dominio` no importa frameworks ni infraestructura.
- **RC-5 (Rendimiento de pruebas unitarias):** La suite unitaria (`pytest -m "not caracterizacion"`) debe ejecutarse en menos de 2 segundos sin dependencias externas (Docker/BD/SMTP).
- **RC-6 (Gobernanza y trazabilidad):** Toda fusión en `main` requiere pasar los 4 checks obligatorios (`G1` y `G2`) y revisión de `CODEOWNERS` (`G3`).
