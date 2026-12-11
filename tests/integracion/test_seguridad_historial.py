"""Prueba de seguridad frente a inyección SQL en el historial de pacientes."""

from tests.caracterizacion.conftest import app, cliente, dia_laborable, solicitud  # noqa: F401


def test_historial_bloquea_inyeccion_sql(cliente):  # noqa: F811
    inicio = dia_laborable(hora=10, minuto=0)
    cliente.post(
        "/citas",
        json=solicitud(
            paciente="Paciente Privado", telefono="600111222", inicio=inicio.isoformat()
        ),
    )

    payload_sqli = "600999999' OR '1'='1"
    resp = cliente.get(f"/pacientes/{payload_sqli}/citas")

    assert resp.status_code == 200
    assert resp.json() == []
