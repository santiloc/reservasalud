"""Adaptador de envío de SMS simulados mediante pasarela SMTP."""

import smtplib
from email.message import EmailMessage


class NotificadorSMTP:
    def __init__(self, host: str, puerto: int):
        self._host = host
        self._puerto = puerto

    def enviar(self, telefono: str, asunto: str, texto: str) -> None:
        msg = EmailMessage()
        msg["From"] = "citas@reservasalud.test"
        msg["To"] = f"{telefono.lstrip('+')}@sms.reservasalud.test"
        msg["Subject"] = asunto
        msg.set_content(texto)
        with smtplib.SMTP(self._host, self._puerto) as smtp:
            smtp.send_message(msg)
