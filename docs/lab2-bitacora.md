# Bitácora del Lab 2 · ReservaSalud

Una entrada por sesión: qué hice, qué medí, qué me bloqueó y cómo lo resolví.
Las cifras que pide la guía se copian aquí; el anexo de evidencias las referencia.

## Sesión 1 (Partes 0 a C)

### Parte 0 y Parte A: Entorno, repositorio y primeras protecciones
* **Qué hice y qué medí (Evidencias E1, E2 y E2b):**
  * Verifiqué las versiones del equipo en WSL2 Ubuntu (`E1`): Python `3.12.3`, Git `2.43.0`, Docker `29.8.0`, Docker Compose `v5.5.1` y GNU Make `4.3`. La guía pide Compose `2.x` o posterior porque integra `docker compose` como subcomando nativo de Docker CLI y soporta la sintaxis moderna de `compose.yaml` y `healthcheck`.
  * Creé el repositorio público `santiloc/reservasalud` conservando los 15 commits iniciales y la etiqueta `lab2-inicio`.
  * Activé la plantilla de Pull Request (`.github/pull_request_template.md`) y Dependabot (`.github/dependabot.yml` junto con las alertas de seguridad en GitHub).
  * Configuré el ruleset `main protegida` en estado *Active* (PR obligatorio con 0 aprobaciones iniciales, bloqueo de *force push* y borrado restringido) y comprobé que rechaza un *push* directo a `main` con `GH013` y código de salida `1` (`E2` y `E2b`).
  * Preparé `docs/evidencias/estudiante.env` con mi código `E012` y la declaración de uso de IA en `docs/lab2-ia.md`.
* **Respuesta sobre la política de uso de IA (sección 4.5):**
  * Copiar una función puntual generada por IA, revisarla, probarla y declararla correctamente en `docs/lab2-ia.md` no conlleva penalización porque el estudiante mantiene el control, la comprensión y la responsabilidad sobre el código. En cambio, dejar que un agente autónomo realice commits o subir archivos de agente (`CLAUDE.md`, `.cursor`, etc.) aplica descuentos graves y reduce el factor de autoría, ya que delega la autoría real del trabajo y compromete la evaluación individual.

### Parte B: Puesta en marcha y comprensión del dominio
* **Qué hice y qué medí (Evidencia E3):**
  * Creé el entorno virtual `.venv` con `make entorno` y levanté los contenedores con `make arrancar` (`postgres` en `15432`, `mailpit` en `18025` y `citas-api` en `18000`).
  * Probé la reserva de una cita de cardiología (que asigna automáticamente 45 minutos de duración frente a los 30 minutos de dermatología y medicina general), consulté el historial del paciente y comprobé la recepción del SMS en Mailpit (`600111444@sms.reservasalud.test`, evidencia `E3`).
  * Probé en `/docs` tres solicitudes erróneas distintas (especialidad desconocida, fuera de horario y fin de semana) verificando que todas devuelven `HTTP 422`.
* **Reglas de negocio encontradas en `src/citas_api/servicio_citas.py` (Paso B.3):**
  * **`reservar`:**
    * Especialidad no incluida en `DURACIONES` (`cardiologia`, `dermatologia`, `medicina_general`) → `HTTP 422`: `"Especialidad desconocida"`
    * `paciente` o `telefono` vacíos → `HTTP 422`: `"Faltan datos del paciente"`
    * Teléfono sin espacios y sin `+` inicial no numérico o con menos de 9 dígitos → `HTTP 422`: `"Teléfono no válido"`
    * Formato de `inicio` inválido (no ISO) → `HTTP 422`: `"Fecha no válida"`
    * Fecha anterior a `datetime.now()` → `HTTP 422`: `"No se puede reservar en el pasado"`
    * Fin de semana (`weekday() >= 5`) → `HTTP 422`: `"La consulta no abre en fin de semana"`
    * Minutos no múltiplos de 15 o segundos distintos de 0 → `HTTP 422`: `"Las citas empiezan cada 15 minutos"`
    * Hora anterior a `08:00` o posterior a `19:30` → `HTTP 422`: `"Fuera del horario de consulta"`
    * Ningún profesional libre de esa especialidad a esa hora exacta → `HTTP 409`: `"No hay profesionales libres"`
  * **`cancelar`:**
    * Identificador de cita inexistente → `HTTP 404`: `"La cita no existe"`
    * Estado distinto de `'activa'` → `HTTP 409`: `"La cita ya estaba cancelada"`
    * Cita cuya hora de inicio ya ha pasado (`inicio < datetime.now()`) → `HTTP 409`: `"La cita ya ha pasado"`
    * Menos de 24 horas de antelación (`inicio - datetime.now() < 24h`) → `HTTP 409`: `"Solo se puede cancelar con 24 horas de antelación"`
* **Mapa de componentes y flechas rojas (Paso B.4):**
  ```text
  [Cliente / curl] ──HTTP──▶ [main.py] ──▶ [ServicioCitas]
                                              │   │   │
          ┌───────────────────────────────────┘   │   └───────────────────────────────────┐
          ▼ (FLECHA ROJA 1)                       ▼ (FLECHA ROJA 2)                       ▼ (FLECHA ROJA 3)
    [PostgreSQL]                            [Servidor SMTP / Mailpit]               [Reloj del sistema]
   (create_engine / SQL)                      (smtplib.SMTP)                         (datetime.now())
## Sesión 2 (Partes D a F)

## Sesión 3 (Partes G y H)

## Sesión 4 (Partes I y J)
