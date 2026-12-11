# Bitácora del Lab 2 · ReservaSalud

Una entrada por sesión: qué hice, qué medí, qué me bloqueó y cómo lo resolví.
Las cifras que pide la guía se copian aquí; el anexo de evidencias las referencia.

## Sesión 1 (Partes 0 a C)

### Parte 0 y Parte A: Entorno, repositorio y primeras protecciones
- **Qué hice y qué medí (Evidencias E1, E2 y E2b):**
  - Verifiqué las versiones del equipo en WSL2 Ubuntu (`E1`): Python `3.12.3`, Git `2.43.0`, Docker `29.8.0`, Docker Compose `v5.5.1` y GNU Make `4.3`. La guía pide Compose `2.x` o posterior porque integra `docker compose` como subcomando nativo de Docker CLI y soporta la sintaxis moderna de `compose.yaml` y `healthcheck`.
  - Creé el repositorio público `santiloc/reservasalud` conservando los 15 commits iniciales y la etiqueta `lab2-inicio`.
  - Activé la plantilla de Pull Request (`.github/pull_request_template.md`) y Dependabot (`.github/dependabot.yml` junto con las alertas de seguridad en GitHub).
  - Configuré el ruleset `main protegida` en estado *Active* (PR obligatorio con 0 aprobaciones iniciales, bloqueo de *force push* y borrado restringido) y comprobé que rechaza un *push* directo a `main` con `GH013` y código de salida `1` (`E2` y `E2b`).
  - Preparé `docs/evidencias/estudiante.env` con mi código `E012` y la declaración de uso de IA en `docs/lab2-ia.md`.
- **Respuesta sobre la política de uso de IA (sección 4.5):**
  - Copiar una función puntual generada por IA, revisarla, probarla y declararla correctamente en `docs/lab2-ia.md` no conlleva penalización porque el estudiante mantiene el control, la comprensión y la responsabilidad sobre el código. En cambio, dejar que un agente autónomo realice commits o subir archivos de agente (`CLAUDE.md`, `.cursor`, etc.) aplica descuentos graves y reduce el factor de autoría, ya que delega la autoría real del trabajo y compromete la evaluación individual.

### Parte B: Puesta en marcha y comprensión del dominio
- **Qué hice y qué medí (Evidencia E3):**
  - Creé el entorno virtual `.venv` con `make entorno` y levanté los contenedores con `make arrancar` (`postgres` en `15432`, `mailpit` en `18025` y `citas-api` en `18000`).
  - Probé la reserva de una cita de cardiología (que asigna automáticamente 45 minutos de duración frente a los 30 minutos de dermatología y medicina general), consulté el historial del paciente y comprobé la recepción del SMS en Mailpit (`600111444@sms.reservasalud.test`, evidencia `E3`).
  - Probé en `/docs` tres solicitudes erróneas distintas (especialidad desconocida, fuera de horario y fin de semana) verificando que todas devuelven `HTTP 422`.
- **Reglas de negocio encontradas en `src/citas_api/servicio_citas.py` (Paso B.3):**
  - **`reservar`:**
    - Especialidad no incluida en `DURACIONES` (`cardiologia`, `dermatologia`, `medicina_general`) → `HTTP 422`: `"Especialidad desconocida"`
    - `paciente` o `telefono` vacíos → `HTTP 422`: `"Faltan datos del paciente"`
    - Teléfono sin espacios y sin `+` inicial no numérico o con menos de 9 dígitos → `HTTP 422`: `"Teléfono no válido"`
    - Formato de `inicio` inválido (no ISO) → `HTTP 422`: `"Fecha no válida"`
    - Fecha anterior a `datetime.now()` → `HTTP 422`: `"No se puede reservar en el pasado"`
    - Fin de semana (`weekday() >= 5`) → `HTTP 422`: `"La consulta no abre en fin de semana"`
    - Minutos no múltiplos de 15 o segundos distintos de 0 → `HTTP 422`: `"Las citas empiezan cada 15 minutos"`
    - Hora anterior a `08:00` o posterior a `19:30` → `HTTP 422`: `"Fuera del horario de consulta"`
    - Ningún profesional libre de esa especialidad a esa hora exacta → `HTTP 409`: `"No hay profesionales libres"`
  - **`cancelar`:**
    - Identificador de cita inexistente → `HTTP 404`: `"La cita no existe"`
    - Estado distinto de `'activa'` → `HTTP 409`: `"La cita ya estaba cancelada"`
    - Cita cuya hora de inicio ya ha pasado (`inicio < datetime.now()`) → `HTTP 409`: `"La cita ya ha pasado"`
    - Menos de 24 horas de antelación (`inicio - datetime.now() < 24h`) → `HTTP 409`: `"Solo se puede cancelar con 24 horas de antelación"`
- **Mapa de componentes y flechas rojas (Paso B.4):**

  [Cliente / curl] ──HTTP──▶ [main.py] ──▶ [ServicioCitas]
                                              │   │   │
          ┌───────────────────────────────────┘   │   └───────────────────────────────────┐
          ▼ (FLECHA ROJA 1)                       ▼ (FLECHA ROJA 2)                       ▼ (FLECHA ROJA 3)
    [PostgreSQL]                            [Servidor SMTP / Mailpit]               [Reloj del sistema]
   (create_engine / SQL)                      (smtplib.SMTP)                         (datetime.now())

### Parte C: Diagnóstico y línea base
- **Paso C.1 · Primer análisis en SonarQube Cloud (Evidencia E4):**

| Medida (dónde está) | Valor | Qué os dice |
| :--- | :--- | :--- |
| Lines of Code (*Overview*) | `431` | Tamaño del código de producción analizado sin comentarios ni líneas en blanco |
| Maintainability rating y número de issues (*Overview*) | `A` (`10` open issues) | Calificación inicial de mantenibilidad y número de *code smells* detectados |
| Technical Debt (*Measures → Maintainability*) | `89 min` | Tiempo estimado que costaría corregir los 10 *code smells* |
| Technical Debt Ratio (*Measures → Maintainability*) | `0.7%` | Proporción de deuda frente al coste estimado de escribir el código desde cero |
| Security issues y Security Hotspots (*Overview*) | `7` issues (rating `E`) y `0` hotspots | Problemas de seguridad detectados automáticamente |
| Duplications (*Overview*) | `0.0%` | Porcentaje de líneas de código duplicadas |

- **Paso C.2 · Ruff y complejidad ciclomática $V(G)$:**
  - **Resultados de Ruff:**
    - `ruff check src` detecta 1 único error de estilo (`B904` en `servicio_citas.py:79`, `raise HTTPException(...)` sin `from err` dentro del `except ValueError`).
    - `ruff check src --select C901 --config 'lint.mccabe.max-complexity=1' --output-format concise` informa de 4 funciones con $V(G) > 1$: `crear_tablas` (`3`), `reservar` (`13`), `cancelar` (`5`) e `historial` (`2`).
  - **Cálculo manual paso a paso de $V(G)$ para `ServicioCitas.cancelar`:**
    1. **Pregunta:** ¿Cuántos caminos independientes tiene `cancelar` y cuántas pruebas necesita como mínimo para cubrirlos?
    2. **Datos:** Código de `cancelar` en `src/citas_api/servicio_citas.py` (número de decisiones/predicados $P$).
    3. **Fórmula:** $V(G) = P + 1$.
    4. **Sustitución:** En `cancelar` hay $P = 4$ sentencias `if` (cita no existe, estado distinto de `'activa'`, cita ya pasada y menos de 24 horas de antelación). Por tanto, $V(G) = 4 + 1 = 5$.
    5. **Comprobación de sentido:** Coincide exactamente con el valor `5` (`cancelar is too complex (5 > 1)`) devuelto por Ruff.
    6. **Interpretación y decisión:** `cancelar` necesita al menos **5 pruebas** para cubrir todos sus caminos independientes. Sin controlar el reloj (`datetime.now()`), hoy solo se pueden escribir de forma determinista **2 pruebas** (cita inexistente y cita ya cancelada), ya que los otros 3 caminos dependen de comparar la fecha de la cita con la hora actual del sistema.
  - **Valor de Ruff para `reservar`:** $V(G) = 13$.
  - **Umbral propuesto de $V(G)$ para código nuevo y justificación:** Propongo un umbral máximo de **$V(G) \le 5$** (o $\le 6$) para código nuevo. Obliga a descomponer validaciones y reglas de negocio en funciones cortas con una única responsabilidad, evitando métodos monolíticos como `reservar` ($V(G) = 13$) que son difíciles de leer, mantener y probar exhaustivamente.

- **Paso C.3 y C.4 · Hotspots, bus factor y ratio de deuda técnica (Evidencia E5):**
  - **Tabla de hotspots (Paso C.3):**

| Archivo | Cambios (commits) | Suma de $V(G)$ de sus funciones | Cambios $\times V(G)$ |
| :--- | :---: | :---: | :---: |
| `src/citas_api/servicio_citas.py` | `10` | `23` (`3 + 13 + 5 + 2`) | `230` |
| `src/citas_api/main.py` | `3` | `5` (`5 × 1`) | `15` |

  - **Análisis de hotspot, bus factor y Conventional Commits:**
    - El hotspot claro es `src/citas_api/servicio_citas.py` con una puntuación de **230**, superando en **215 puntos** (más de 15 veces) a `main.py` (**15**).
    - **Marta Ruiz** realizó **8 de los 10 commits** de `servicio_citas.py` (**80 %**). Esto deja un **bus factor de 1** en el núcleo del negocio: si Marta abandona el equipo, nadie más domina las reglas y efectos laterales de ese archivo.
    - De los 15 commits originales del repositorio (`lab2-inicio`), únicamente **1** mensaje sigue Conventional Commits (`fix: cardiología dura 45 minutos`); el resto son descripciones libres sin tipo ni ámbito.
  - **Cálculo explicado paso a paso del Ratio de Deuda Técnica (Paso C.4):**
    1. **Pregunta:** ¿Qué proporción del coste de escribir `citas-api` habría que invertir para eliminar su deuda técnica, y qué calificación le corresponde?
    2. **Datos:** $L = 431\text{ líneas}$ (*Lines of Code*, Paso C.1), $D = 89\text{ min}$ (*Technical Debt*, Paso C.1), $c = 30\text{ min/línea}$.
    3. **Fórmula:** $\text{Ratio} = \dfrac{D}{c \times L}$
    4. **Sustitución:** $\text{Ratio} = \dfrac{89\text{ min}}{30\text{ min/línea} \times 431\text{ líneas}} = \dfrac{89}{12\,930} \approx 0{,}00688 = 0{,}7\%$
    5. **Comprobación de sentido:** Coincide exactamente con el `0.7%` (`sqale_debt_ratio: 0.7`) devuelto por SonarQube Cloud en la evidencia `E4`.
    6. **Interpretación y decisión:** Le corresponde la calificación **A** (al ser $\le 5\%$). Sin embargo, esta nota **no refleja el miedo real del equipo a tocar el código**: SonarQube mide únicamente *code smells* locales (10 issues leves), pero ignora el alto acoplamiento con tres sistemas externos (`PostgreSQL`, `SMTP`, `datetime.now()`), la complejidad ciclomática de `reservar` ($V(G) = 13$) y un *bus factor* de 1.

- **Paso C.5 · Vulnerabilidad en `historial` (Advisory privado en GitHub `GHSA-x5jx-5frv-c84c`):**
  - **Severidad asignada y justificación:** **Alta (High)**, porque permite a cualquier usuario sin autenticar leer el historial completo de citas y datos médicos de todos los pacientes mediante inyección SQL en el parámetro `telefono` de `GET /pacientes/{telefono}/citas`, comprometiendo la confidencialidad de datos de salud (categoría especial según el RGPD).
  - **Plazo de corrección según el plan de ReservaSalud (§8 Seguridad):** Al clasificarse como vulnerabilidad **alta**, el plazo máximo de corrección es de **7 días** (frente a las 48 horas de una crítica).
  - **¿La detectó SonarQube Cloud en C.1 y cómo la clasificó?** Sí: dentro de los **7 issues de seguridad** (calificación **E** en *Security*) detectados en `main`, SonarQube identifica la construcción dinámica de la consulta SQL en `servicio_citas.py` como una vulnerabilidad de inyección SQL, aunque no afectó al ratio de deuda técnica de mantenibilidad (`0.7%`, calificación **A**).

## Sesión 2 (Partes D a F)

- **Parte D · Plan de ACS y pruebas de caracterización (Evidencias E6 y E7):**
  - Redactado y aprobado el Plan de Aseguramiento de la Calidad (`docs/quality/PLAN-ACS.md`, versión `0.1`), definiendo los cuatro *quality gates* (`G0` pre-commit local, `G1` build/pruebas/SAST/SCA en CI, `G2` SonarQube Cloud, `G3` CODEOWNERS y ruleset) y los objetivos de complejidad $V(G) \le 6$ y cobertura de ramas.
  - Implementada la suite de pruebas de caracterización (`tests/caracterizacion/test_caracterizacion_citas.py`) que fija el comportamiento actual del sistema heredado frente a PostgreSQL y Mailpit (`4 passed`, Evidencia `E7`).

- **Parte E · Desacoplamiento con puertos/adaptadores, pruebas unitarias y parche SQLi (Evidencias E8 y E9):**
  - Extraídas las dependencias externas de `ServicioCitas` (`Reloj`, `Notificador`, `RepositorioCitas`) mediante protocolos en `src/citas_api/puertos.py`, reduciendo la complejidad ciclomática de todas las funciones a $V(G) \le 6$ (Evidencia `E8`).
  - Añadidas 12 pruebas unitarias rápidas en memoria (`tests/unitarias/test_servicio_citas.py`) cubriendo validaciones de negocio, horarios, disponibilidad y cancelación con reloj determinista (`RelojFijo`).
  - Corregida la vulnerabilidad de inyección SQL en `RepositorioPostgres.listar_historial` usando consulta parametrizada (`:tel`) y verificada con prueba de regresión (`tests/integracion/test_seguridad_historial.py`, `17 passed`, Evidencia `E9`).

- **Parte F · Automatización local (`G0`) y pipeline CI (`G1`–`G2`) (Evidencias E10 y E11):**
  - Configurado `pre-commit` con hooks congelados por SHA (`trailing-whitespace`, `end-of-file-fixer`, `check-yaml`, `check-toml`, `ruff-check`, `ruff-format`, `gitleaks` y contrato de arquitectura `import-linter`, Evidencia `E10`).
  - Configurado el workflow `.github/workflows/calidad.yml` con jobs `G1 · Build, estilo, arquitectura y pruebas`, `G1 · SAST (Semgrep)` (incluyendo regla propia `.semgrep/sql.yml`), `G1 · SCA (Trivy)` y `G2 · SonarQube Cloud`.
  - Detectadas 4 vulnerabilidades `HIGH` en `python-multipart==0.0.17` por Trivy en el PR `#10` y mitigadas actualizando `python-multipart` a `0.0.34` en `requirements.in` / `requirements.txt`, logrando los 4 checks en verde (Evidencia `E11`).

## Sesión 3 (Partes G y H)

- **Parte G · Migración completa a arquitectura hexagonal y dobles de prueba (Evidencias E10a y E10b):**
  - Reestructurada la aplicación en cuatro paquetes explícitos dentro de `src/citas_api/`: `dominio` (`modelos.py`, `agenda.py`, `errores.py`, `puertos.py`), `aplicacion` (`citas.py`), `adaptadores` (`repositorio_sql.py`, `notificador_smtp.py`, `reloj_sistema.py`) y `api` (`app.py`, `main.py`), eliminando el módulo monolítico heredado `servicio_citas.py` (PR `#12`).
  - Implementados los dobles de prueba en `tests/unit/dobles.py` (`FakeRepositorioCitas`, `SpyNotificador`, `StubReloj`) y 12 pruebas unitarias en `tests/unit/test_casos_de_uso.py` y `tests/unit/test_api.py`.
  - **Medición comparativa de rendimiento (5 ejecuciones, Evidencias `E10a` y `E10b`):**
    - Suite unitaria sin Docker (`pytest -m "not caracterizacion"`): **~0,18 s** de media (12 pruebas ejecutadas en memoria, 0 dependencias externas).
    - Suite de caracterización contra PostgreSQL y Mailpit (`pytest -m caracterizacion`): **~2,15 s** de media (16 ejecuciones parametrizadas).
    - Reducción de tiempo de realimentación superior al **90 %** al desarrollar reglas de negocio.

- **Parte H · Arquitectura como prueba con `import-linter` (Evidencias E11a y E11b):**
  - Configurados tres contratos arquitectónicos en `pyproject.toml` (`Dominio independiente`, `Aplicacion no depende de adaptadores ni api`, `Adaptadores no dependen de api`) y documentada la decisión en `docs/adr/0001-puertos-y-adaptadores.md` y `docs/adr/0002-arquitectura-como-prueba.md` (PR `#13`).
  - **Prueba de fuego de arquitectura:** Introducida temporalmente una importación prohibida (`fastapi` y `sqlalchemy` dentro de `dominio`), confirmando que `lint-imports` bloquea la compilación con **2 contratos rotos** (`E11a`) y vuelve a **3 contratos cumplidos** tras revertirla (`E11b`).

## Sesión 4 (Partes I y J)

- **Parte I · Gates `G0`–`G3`, regla propia de Semgrep y remediación de dependencias (Evidencias E12a–E14c):**
  - **Gate `G0` (local):** Verificado que `Gitleaks` bloquea credenciales hardcodeadas (`E12a`) y `import-linter` bloquea violaciones de capas antes del commit (`E12b`).
  - **Gate `G1` (CI SAST/SCA):** Eliminada la dependencia sin uso `python-multipart==0.0.17` (4 vulnerabilidades `HIGH`), creada la regla propia `.semgrep/reservasalud.yml` (`sql-construida-con-cadenas`, documentada en `ADR-0003`) y verificada su detección en el PR `#15` (`E14a`).
  - **Gate `G2` (SonarQube Cloud):** Configurado análisis continuo en `sonar-project.properties` y workflow `.github/workflows/calidad.yml` con **98 % de cobertura** y Quality Gate `Sonar way` en verde (`E13b`, `E14b`).
  - **Gate `G3` (Gobernanza):** Configurado `.github/CODEOWNERS` y ruleset `main protegida` bloqueando `push` directo a `main` y exigiendo Pull Request (`E13a`, `E14c`).

- **Parte J · Revisión estructural, declaración de IA y cierre `v1.0.0` (Evidencia E15):**
  - Documentada la revisión estructural y los comentarios *Conventional Comments* en `docs/revision-estructural.md`.
  - Verificado que todos los datos de pacientes y profesionales empleados en ejemplos y pruebas (`Paciente Prueba Uno`, `Dra. Lucía Ferrer`, `Dr. Pablo Santos`, teléfonos ficticios `+34600111222`) son completamente sintéticos sin datos personales reales.
  - Ejecutado `bash scripts/verificar_lab2.sh` con resultado **32 OK · 0 FALTA** (`E15`) y publicada la Release `v1.0.0` con el paquete firmado mediante SHA-256 (`evidencias-lab2-E012.tar.gz`).
