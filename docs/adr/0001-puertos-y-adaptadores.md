# ADR-0001 · Migrar citas-api a arquitectura hexagonal (puertos y adaptadores)

- **Estado:** Aceptada
- **Fecha:** 2026-12-11
- **Contexto:** La versión inicial de `citas-api` concentraba toda la lógica de negocio, la validación HTTP de FastAPI, las consultas SQL en PostgreSQL y el envío de correos SMTP dentro de `servicio_citas.py`. Esto obligaba a levantar Docker (PostgreSQL y Mailpit) para probar una regla de negocio como el solape horario y exponía la aplicación a inyección SQL al concatenar parámetros en `historial()`.

## Alternativas consideradas

1. **Mantener una arquitectura en capas tradicional con mocks de SQLAlchemy/smtplib:** Descartada porque acopla las pruebas unitarias a detalles internos de SQLAlchemy y permite importar módulos de infraestructura desde el dominio.
2. **Arquitectura hexagonal (puertos y adaptadores) con protocolos `typing.Protocol` (elegida):** Separar `citas_api` en cuatro paquetes (`dominio`, `aplicacion`, `adaptadores`, `api`), definiendo puertos explícitos (`RepositorioCitas`, `Notificador`, `Reloj`) en `dominio/puertos.py` e inyectando adaptadores reales en producción y dobles en memoria (`FakeRepositorioCitas`, `SpyNotificador`, `StubReloj`) en pruebas unitarias.

## Decisión

Reestructurar `src/citas_api` en `dominio`, `aplicacion`, `adaptadores` y `api`, eliminando `servicio_citas.py` y `puertos.py` heredados y parametrizando todas las consultas SQL mediante marcadores con nombre (`:t`).

## Consecuencias

- **Positivas:** Las 12 pruebas unitarias de casos de uso y API se ejecutan en ~2 ms por prueba sin necesidad de contenedores Docker, y las consultas SQL quedan protegidas frente a inyección SQL.
- **Riesgos aceptados:** Mayor número de archivos y módulos iniciales; mitigado mediante contratos automáticos de dependencia con `import-linter` (`ADR-0002`).
