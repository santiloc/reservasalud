"""Pruebas unitarias rápidas de ServicioCitas con dobles (Reloj, Notificador y Repositorio)."""

from datetime import datetime, timedelta

import pytest
from fastapi import HTTPException

from citas_api.servicio_citas import ServicioCitas


class RelojFijo:
    def __init__(self, momento: datetime):
        self._ahora = momento

    def ahora(self) -> datetime:
        return self._ahora

    def avanzar(self, **kwargs) -> None:
        self._ahora += timedelta(**kwargs)


class NotificadorEspia:
    def __init__(self):
        self.enviados: list[dict] = []

    def enviar_sms(self, telefono: str, asunto: str, cuerpo: str) -> None:
        self.enviados.append({"telefono": telefono, "asunto": asunto, "cuerpo": cuerpo})


class RepositorioEnMemoria:
    def __init__(self):
        self.profesionales = [
            {"id": 1, "nombre": "Dra. Lucía Ferrer", "especialidad": "cardiologia"},
            {"id": 2, "nombre": "Dr. Pablo Santos", "especialidad": "dermatologia"},
        ]
        self.citas: list[dict] = []

    def buscar_profesional_libre(self, especialidad: str, inicio: datetime):
        for p in self.profesionales:
            if p["especialidad"] != especialidad:
                continue
            ocupado = any(
                c["profesional_id"] == p["id"] and c["inicio"] == inicio and c["estado"] == "activa"
                for c in self.citas
            )
            if not ocupado:
                return p
        return None

    def crear_cita(self, profesional_id, paciente, telefono, especialidad, inicio, fin) -> int:
        nuevo_id = len(self.citas) + 1
        self.citas.append(
            {
                "id": nuevo_id,
                "profesional_id": profesional_id,
                "paciente": paciente,
                "telefono": telefono,
                "especialidad": especialidad,
                "inicio": inicio,
                "fin": fin,
                "estado": "activa",
            }
        )
        return nuevo_id

    def obtener_cita(self, cita_id: int):
        return next((c for c in self.citas if c["id"] == cita_id), None)

    def marcar_cancelada(self, cita_id: int) -> None:
        cita = self.obtener_cita(cita_id)
        if cita:
            cita["estado"] = "cancelada"

    def listar_historial(self, telefono: str) -> list[dict]:
        salida = []
        for c in sorted(self.citas, key=lambda x: x["inicio"]):
            if c["telefono"] == telefono:
                prof = next(
                    p["nombre"] for p in self.profesionales if p["id"] == c["profesional_id"]
                )
                salida.append(
                    {
                        "id": c["id"],
                        "profesional": prof,
                        "especialidad": c["especialidad"],
                        "inicio": c["inicio"].isoformat(),
                        "fin": c["fin"].isoformat(),
                        "estado": c["estado"],
                    }
                )
        return salida


@pytest.fixture
def contexto():
    reloj = RelojFijo(datetime(2026, 12, 14, 9, 0))
    notificador = NotificadorEspia()
    repo = RepositorioEnMemoria()
    servicio = ServicioCitas(repositorio=repo, notificador=notificador, reloj=reloj)
    return servicio, repo, notificador, reloj


def test_reservar_y_consultar_historial_en_memoria(contexto):
    servicio, _, notificador, _ = contexto
    res = servicio.reservar(
        {
            "paciente": "Ana López",
            "telefono": "+34 600 111 222",
            "especialidad": "cardiologia",
            "inicio": "2026-12-15T10:30:00",
        }
    )
    assert res["id"] == 1
    assert res["profesional"] == "Dra. Lucía Ferrer"
    assert res["fin"] == "2026-12-15T11:15:00"
    assert len(notificador.enviados) == 1
    assert notificador.enviados[0]["asunto"] == "Cita confirmada"

    hist = servicio.historial("+34600111222")
    assert len(hist) == 1
    assert hist[0]["estado"] == "activa"


@pytest.mark.parametrize(
    ("cambios", "detalle_esperado"),
    [
        ({"especialidad": "neurologia"}, "Especialidad desconocida"),
        ({"paciente": ""}, "Faltan datos del paciente"),
        ({"telefono": "12345"}, "Teléfono no válido"),
        ({"inicio": "no-es-fecha"}, "Fecha no válida"),
        ({"inicio": "2026-12-14T08:45:00"}, "No se puede reservar en el pasado"),
        ({"inicio": "2026-12-19T10:00:00"}, "La consulta no abre en fin de semana"),
        ({"inicio": "2026-12-15T10:07:00"}, "Las citas empiezan cada 15 minutos"),
        ({"inicio": "2026-12-15T07:45:00"}, "Fuera del horario de consulta"),
        ({"inicio": "2026-12-15T19:45:00"}, "Fuera del horario de consulta"),
    ],
)
def test_reservar_rechaza_entradas_invalidas(contexto, cambios, detalle_esperado):
    servicio, _, _, _ = contexto
    datos = {
        "paciente": "Ana López",
        "telefono": "600111222",
        "especialidad": "dermatologia",
        "inicio": "2026-12-15T10:00:00",
    }
    datos.update(cambios)
    with pytest.raises(HTTPException) as exc:
        servicio.reservar(datos)
    assert exc.value.status_code == 422
    assert exc.value.detail == detalle_esperado


def test_cancelar_con_menos_de_24h_y_cita_pasada_con_reloj_fijo(contexto):
    servicio, _, notificador, reloj = contexto
    cita = servicio.reservar(
        {
            "paciente": "Carlos Ruiz",
            "telefono": "600222333",
            "especialidad": "dermatologia",
            "inicio": "2026-12-15T10:00:00",
        }
    )

    reloj.avanzar(hours=2)
    with pytest.raises(HTTPException) as exc_24h:
        servicio.cancelar(cita["id"])
    assert exc_24h.value.status_code == 409
    assert "24 horas" in exc_24h.value.detail

    reloj.avanzar(hours=25)
    with pytest.raises(HTTPException) as exc_pasada:
        servicio.cancelar(cita["id"])
    assert exc_pasada.value.status_code == 409
    assert exc_pasada.value.detail == "La cita ya ha pasado"
    assert len(notificador.enviados) == 1
