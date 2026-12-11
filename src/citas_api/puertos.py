"""Adaptadores de infraestructura (Reloj, Notificador SMTP y Repositorio SQL)."""

import os
import smtplib
from datetime import datetime
from email.message import EmailMessage

from sqlalchemy import create_engine, text

PROFESIONALES_INICIALES = [
    ("Dra. Lucía Ferrer", "cardiologia"),
    ("Dr. Andrés Molina", "cardiologia"),
    ("Dra. Carmen Ibáñez", "cardiologia"),
    ("Dr. Pablo Santos", "dermatologia"),
    ("Dra. Elena Vidal", "dermatologia"),
    ("Dr. Javier Ortega", "medicina_general"),
    ("Dra. Nuria Campos", "medicina_general"),
    ("Dr. Sergio Prieto", "medicina_general"),
]


class RelojSistema:
    def ahora(self) -> datetime:
        return datetime.now()


class NotificadorSMTP:
    def __init__(self, host: str | None = None, port: int | None = None):
        self.host = host or os.environ.get("SMTP_HOST", "localhost")
        self.port = port or int(os.environ.get("SMTP_PORT", "11025"))

    def enviar_sms(self, telefono: str, asunto: str, cuerpo: str) -> None:
        msg = EmailMessage()
        msg["From"] = "avisos@reservasalud.test"
        msg["To"] = telefono.lstrip("+") + "@sms.reservasalud.test"
        msg["Subject"] = asunto
        msg.set_content(cuerpo)
        with smtplib.SMTP(self.host, self.port, timeout=10) as s:
            s.send_message(msg)


class RepositorioSQL:
    def __init__(self, url: str | None = None):
        db_url = url or os.environ.get(
            "DATABASE_URL",
            "postgresql+psycopg://reservasalud:reservasalud@localhost:15432/reservasalud",
        )
        self.engine = create_engine(db_url)
        self._crear_tablas()

    def _crear_tablas(self) -> None:
        with self.engine.begin() as conn:
            conn.execute(
                text(
                    "CREATE TABLE IF NOT EXISTS profesionales ("
                    " id SERIAL PRIMARY KEY, nombre TEXT NOT NULL,"
                    " especialidad TEXT NOT NULL)"
                )
            )
            conn.execute(
                text(
                    "CREATE TABLE IF NOT EXISTS citas ("
                    " id SERIAL PRIMARY KEY,"
                    " profesional_id INTEGER NOT NULL REFERENCES profesionales(id),"
                    " paciente TEXT NOT NULL, telefono TEXT NOT NULL,"
                    " especialidad TEXT NOT NULL, inicio TIMESTAMP NOT NULL,"
                    " fin TIMESTAMP NOT NULL, estado TEXT NOT NULL DEFAULT 'activa')"
                )
            )
            if conn.execute(text("SELECT count(*) FROM profesionales")).scalar() == 0:
                conn.execute(
                    text("INSERT INTO profesionales (nombre, especialidad) VALUES (:n, :e)"),
                    [{"n": n, "e": e} for n, e in PROFESIONALES_INICIALES],
                )

    def buscar_profesional_libre(self, especialidad: str, inicio: datetime):
        with self.engine.begin() as conn:
            profs = conn.execute(
                text("SELECT id, nombre FROM profesionales WHERE especialidad = :e ORDER BY id"),
                {"e": especialidad},
            ).all()
            for p in profs:
                ocupado = conn.execute(
                    text(
                        "SELECT count(*) FROM citas WHERE profesional_id = :p"
                        " AND inicio = :i AND estado = 'activa'"
                    ),
                    {"p": p.id, "i": inicio},
                ).scalar()
                if ocupado == 0:
                    return {"id": p.id, "nombre": p.nombre}
        return None

    def crear_cita(
        self,
        profesional_id: int,
        paciente: str,
        telefono: str,
        especialidad: str,
        inicio: datetime,
        fin: datetime,
    ) -> int:
        with self.engine.begin() as conn:
            return conn.execute(
                text(
                    "INSERT INTO citas (profesional_id, paciente, telefono, especialidad,"
                    " inicio, fin) VALUES (:p, :pa, :t, :e, :i, :f) RETURNING id"
                ),
                {
                    "p": profesional_id,
                    "pa": paciente,
                    "t": telefono,
                    "e": especialidad,
                    "i": inicio,
                    "f": fin,
                },
            ).scalar()

    def obtener_cita(self, cita_id: int):
        with self.engine.begin() as conn:
            fila = conn.execute(
                text("SELECT id, telefono, especialidad, inicio, estado FROM citas WHERE id = :id"),
                {"id": cita_id},
            ).first()
            return dict(fila._mapping) if fila else None

    def marcar_cancelada(self, cita_id: int) -> None:
        with self.engine.begin() as conn:
            conn.execute(
                text("UPDATE citas SET estado = 'cancelada' WHERE id = :id"), {"id": cita_id}
            )

    def listar_historial(self, telefono: str) -> list[dict]:
        with self.engine.connect() as conn:
            filas = conn.execute(
                text(
                    "SELECT id, profesional_id, especialidad, inicio, fin, estado FROM citas"
                    " WHERE telefono = :tel ORDER BY inicio"
                ),
                {"tel": telefono},
            ).all()
            resultado = []
            for f in filas:
                nombre = conn.execute(
                    text("SELECT nombre FROM profesionales WHERE id = :id"),
                    {"id": f.profesional_id},
                ).scalar()
                resultado.append(
                    {
                        "id": f.id,
                        "profesional": nombre,
                        "especialidad": f.especialidad,
                        "inicio": f.inicio.isoformat(),
                        "fin": f.fin.isoformat(),
                        "estado": f.estado,
                    }
                )
            return resultado
