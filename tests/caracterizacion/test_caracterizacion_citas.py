"""Pruebas de caracterización de citas-api: fijan el comportamiento observable actual."""

from datetime import datetime, timedelta

from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_reservar_cardiologia_dura_45_minutos(cliente):
    inicio = dia_laborable(hora=9, minuto=15)
    r = cliente.post(
        "/citas",
        json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat()),
    )
    assert r.status_code == 201
    datos = r.json()
    assert datos["profesional"] == "Dra. Lucía Ferrer"
    assert datos["fin"] == (inicio + timedelta(minutes=45)).isoformat()


def test_reservar_asigna_profesionales_en_orden_y_devuelve_409_si_todos_ocupados(cliente):
    inicio = dia_laborable(hora=11, minuto=0)
    r1 = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))
    r2 = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))
    r3 = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))

    assert r1.status_code == 201
    assert r1.json()["profesional"] == "Dr. Pablo Santos"
    assert r2.status_code == 201
    assert r2.json()["profesional"] == "Dra. Elena Vidal"
    assert r3.status_code == 409
    assert r3.json()["detail"] == "No hay profesionales libres"


def test_reservar_validaciones_de_negocio_devuelven_422(cliente):
    inicio_valido = dia_laborable(hora=10, minuto=0)

    r_esp = cliente.post(
        "/citas", json=solicitud(especialidad="traumatologia", inicio=inicio_valido.isoformat())
    )
    assert r_esp.status_code == 422

    r_tel = cliente.post("/citas", json=solicitud(telefono="123", inicio=inicio_valido.isoformat()))
    assert r_tel.status_code == 422

    pasado = (datetime.now() - timedelta(days=1)).replace(
        hour=10, minute=0, second=0, microsecond=0
    )
    r_pas = cliente.post("/citas", json=solicitud(inicio=pasado.isoformat()))
    assert r_pas.status_code == 422

    sabado = inicio_valido + timedelta(days=(5 - inicio_valido.weekday()))
    r_fds = cliente.post(("/citas"), json=solicitud(inicio=sabado.isoformat()))
    assert r_fds.status_code == 422

    r_min = cliente.post(
        "/citas", json=solicitud(inicio=inicio_valido.replace(minute=10).isoformat())
    )
    assert r_min.status_code == 422

    r_temprano = cliente.post(
        "/citas", json=solicitud(inicio=inicio_valido.replace(hour=7, minute=45).isoformat())
    )
    r_tarde = cliente.post(
        "/citas", json=solicitud(inicio=inicio_valido.replace(hour=19, minute=45).isoformat())
    )
    assert r_temprano.status_code == 422
    assert r_tarde.status_code == 422


def test_cancelar_cita_con_mas_de_24h_envia_sms_y_cambia_estado(cliente, buzon_sms):
    inicio = dia_laborable(dias_vista=5, hora=12, minuto=0)
    creada = cliente.post(
        "/citas", json=solicitud(telefono="600 999 888", inicio=inicio.isoformat())
    ).json()
    buzon_sms.limpiar()

    r_del = cliente.delete(f"/citas/{creada['id']}")
    assert r_del.status_code == 204

    r_del2 = cliente.delete(f"/citas/{creada['id']}")
    assert r_del2.status_code == 409

    r_404 = cliente.delete("/citas/99999")
    assert r_404.status_code == 404

    sms = buzon_sms.mensajes()
    assert len(sms) == 1
    assert sms[0]["asunto"] == "Cita cancelada"

    hist = cliente.get("/pacientes/600999888/citas").json()
    assert len(hist) == 1
    assert hist[0]["estado"] == "cancelada"
