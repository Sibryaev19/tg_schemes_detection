import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import logging

logger = logging.getLogger("tg_app.EmailSender")


class EmailSender:
    def __init__(self, smtp_server, smtp_port, login, password, imitation=True):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.login = login
        self.password = password
        self.imitation = imitation

        self.server = None

    def connect(self):
        if self.imitation:
            logger.info("Режим имитации отправки сообщений!")
            return True
        try:
            self.server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            self.server.starttls()
            self.server.login(self.login, self.password)
            logger.info("Успешное подключение к почте!")
            return True
        except Exception as e:
            logger.critical(f"Ошибка подключения к почте: {e}")
            return False

    def disconnect(self):
        if self.imitation:
            logger.info("Имитация завершения подключения к почте!")
            return 0

        if self.server:
            self.server.quit()
            self.server = None
            logger.info("Завершение подключения к почте!")

    def send_email(self, to_email, subject, body, file_path=None):
        if self.imitation:
            logger.info("Имитация отправки письма!")
            return False
        if not self.server:
            self.connect()
        try:
            msg = MIMEMultipart()
            msg['From'] = self.login
            msg['To'] = to_email
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))

            if file_path:
                with open(file_path, "rb") as file:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(file.read())
                    encoders.encode_base64(part)
                    part.add_header('Content-Disposition', f'attachment; filename={file_path.split("/")[-1]}')
                    msg.attach(part)

            self.server.send_message(msg)
            logger.info("Письмо успешно отправлено!")
            return True
        except Exception as e:
            logger.critical(f"Ошибка отправки письма: {e}")
            return False
