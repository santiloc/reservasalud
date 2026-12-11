"""Pruebas unitarias de los casos de uso: sin base de datos, sin red, sin reloj real."""

from datetime import datetime, timedelta

import pytest

from citas_api.aplicacion.citas import CancelarCita, ConsultarHistorial, ReservarCita
from citas_api.dominio.errores import (
    CitaNoEncontrada,
    DatosNoValidos,
    OperacionNoPermitida,
    SinDisponibilidad,
)
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)  # lunes
LUNES_10 = "2026-11-30T10:00:00"


@pytest.fixture
def repo():
    return RepositorioEnMemoria()


@pytest.fixture
def espia():
    return NotificadorEspia()


@pytest.fixture
def reservar(repo, espia):
    return ReservarCita(repo, espia, RelojFijo(AHORA))


def test_reserva_asigna_primer_profesional_libre_y_notifica(reservar, espia):
    cita = reservar("Paciente Uno", "600 111 222", "dermatologia", LUNES_10)
    assert (cita.id, cita.profesional.nombre) == (1, "Dr. Pablo Santos")
    assert cita.fin == datetime(2026, 11, 30, 10, 30)
    assert espia.enviados == [
        (
            "600111222",
            "Cita confirmada",
            "ReservaSalud: cita de dermatologia el 30/11/2026 a las 10:00"
            " con Dr. Pablo Santos. Ref. 1",
        )
    ]


def test_segunda_reserva_a_la_misma_hora_va_al_siguiente(reservar):
    reservar("A", "600111222", "dermatologia", LUNES_10)
    assert reservar("B", "600111333", "dermatologia", LUNES_10).profesional.id == 5


def test_sin_profesionales_libres_lanza_error_sin_sms(reservar, espia):
    reservar("A", "600111222", "dermatologia", LUNES_10)
    reservar("B", "600111333", "dermatologia", LUNES_10)
    espia.enviados.clear()
    with pytest.raises(SinDisponibilidad):
        reservar("C", "600111444", "dermatologia", LUNES_10)
    assert espia.enviados == []


def test_cancelar_cita_inexistente_lanza_404(repo, espia):
    cancelar = CancelarCita(repo, espia, RelojFijo(AHORA))
    with pytest.raises(CitaNoEncontrada):
        cancelar(999)


def test_cancelar_cita_pasada_lanza_error(repo, espia, reservar):
    cita = reservar("Paciente", "600111222", "dermatologia", LUNES_10)
    despues = datetime(2026, 11, 30, 11, 0)
    cancelar = CancelarCita(repo, espia, RelojFijo(despues))
    with pytest.raises(OperacionNoPermitida, match="ya ha pasado"):
        cancelar(cita.id)


@pytest.mark.parametrize(
    ("antelacion", "permitido"),
    [
        (timedelta(hours=24, minutes=1), True),
        (timedelta(hours=24), True),
        (timedelta(hours=23, minutes=59), False),
    ],
)
def test_cancelar_regla_24_horas_valores_limite(repo, espia, reservar, antelacion, permitido):
    cita = reservar("Paciente", "600111222", "dermatologia", LUNES_10)
    momento_cancelacion = cita.inicio - antelacion
    cancelar = CancelarCita(repo, espia, RelojFijo(momento_cancelacion))
    if permitido:
        cancelar(cita.id)
        assert repo.obtener(cita.id).estado == "cancelada"
    else:
        with pytest.raises(OperacionNoPermitida, match="24 horas"):
            cancelar(cita.id)


def test_consultar_historial_normaliza_telefono(repo, reservar):
    reservar("Paciente", "600 111 222", "dermatologia", LUNES_10)
    historial = ConsultarHistorial(repo)("600111222")
    assert len(historial) == 1
    assert historial[0].telefono == "600111222"


def test_validacion_datos_no_validos(reservar):
    with pytest.raises(DatosNoValidos):
        reservar("Paciente", "600111222", "traumatologia", LUNES_10)
