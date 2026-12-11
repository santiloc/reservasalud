"""Servicio de citas de ReservaSalud refactorizado con puertos desacoplados."""

from datetime import datetime, time, timedelta

from fastapi import HTTPException

from citas_api.puertos import NotificadorSMTP, RelojSistema, RepositorioSQL

DURACIONES = {"cardiologia": 45, "dermatologia": 30, "medicina_general": 30}


class ServicioCitas:
    def __init__(self, repositorio=None, notificador=None, reloj=None):
        self.repo = repositorio or RepositorioSQL()
        self.notificador = notificador or NotificadorSMTP()
        self.reloj = reloj or RelojSistema()

    def _validar_paciente_y_especialidad(self, datos: dict) -> tuple[str, str]:
        esp = datos.get("especialidad")
        if esp not in DURACIONES:
            raise HTTPException(status_code=422, detail="Especialidad desconocida")
        if not datos.get("paciente") or not datos.get("telefono"):
            raise HTTPException(status_code=422, detail="Faltan datos del paciente")
        tel = datos["telefono"].replace(" ", "")
        if not tel.lstrip("+").isdigit() or len(tel.lstrip("+")) < 9:
            raise HTTPException(status_code=422, detail="Teléfono no válido")
        return esp, tel

    def _parsear_y_validar_fecha(self, inicio_raw: str) -> datetime:
        try:
            inicio = datetime.fromisoformat(inicio_raw)
        except ValueError as err:
            raise HTTPException(status_code=422, detail="Fecha no válida") from err
        if inicio < self.reloj.ahora():
            raise HTTPException(status_code=422, detail="No se puede reservar en el pasado")
        if inicio.weekday() >= 5:
            raise HTTPException(status_code=422, detail="La consulta no abre en fin de semana")
        return inicio

    def _validar_franja_horaria(self, inicio: datetime) -> None:
        if inicio.minute % 15 != 0 or inicio.second != 0:
            raise HTTPException(status_code=422, detail="Las citas empiezan cada 15 minutos")
        if inicio.time() < time(8, 0) or inicio.time() > time(19, 30):
            raise HTTPException(status_code=422, detail="Fuera del horario de consulta")

    def reservar(self, datos: dict) -> dict:
        esp, tel = self._validar_paciente_y_especialidad(datos)
        inicio = self._parsear_y_validar_fecha(datos.get("inicio", ""))
        self._validar_franja_horaria(inicio)
        fin = inicio + timedelta(minutes=DURACIONES[esp])

        elegido = self.repo.buscar_profesional_libre(esp, inicio)
        if elegido is None:
            raise HTTPException(status_code=409, detail="No hay profesionales libres")

        nuevo_id = self.repo.crear_cita(elegido["id"], datos["paciente"], tel, esp, inicio, fin)
        cuerpo = (
            f"ReservaSalud: cita de {esp} el {inicio.strftime('%d/%m/%Y')}"
            f" a las {inicio.strftime('%H:%M')} con {elegido['nombre']}. Ref. {nuevo_id}"
        )
        self.notificador.enviar_sms(tel, "Cita confirmada", cuerpo)

        return {
            "id": nuevo_id,
            "profesional": elegido["nombre"],
            "especialidad": esp,
            "inicio": inicio.isoformat(),
            "fin": fin.isoformat(),
        }

    def _validar_cancelable(self, cita: dict | None) -> dict:
        if cita is None:
            raise HTTPException(status_code=404, detail="La cita no existe")
        if cita["estado"] != "activa":
            raise HTTPException(status_code=409, detail="La cita ya estaba cancelada")
        ahora = self.reloj.ahora()
        if cita["inicio"] < ahora:
            raise HTTPException(status_code=409, detail="La cita ya ha pasado")
        if cita["inicio"] - ahora < timedelta(hours=24):
            raise HTTPException(
                status_code=409, detail="Solo se puede cancelar con 24 horas de antelación"
            )
        return cita

    def cancelar(self, cita_id: int) -> None:
        cita = self._validar_cancelable(self.repo.obtener_cita(cita_id))
        self.repo.marcar_cancelada(cita_id)
        cuerpo = (
            f"ReservaSalud: se ha cancelado su cita de {cita['especialidad']} del "
            f"{cita['inicio'].strftime('%d/%m/%Y')} a las {cita['inicio'].strftime('%H:%M')}"
            f". Ref. {cita_id}"
        )
        self.notificador.enviar_sms(cita["telefono"], "Cita cancelada", cuerpo)

    def historial(self, telefono: str) -> list[dict]:
        tel = telefono.replace(" ", "")
        return self.repo.listar_historial(tel)
