import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[2]
ENV_PATH = ROOT_DIR / ".env"

load_dotenv(dotenv_path=ENV_PATH, override=True)


class Settings:
    def __init__(self):
        self.database_path = os.getenv("DATABASE_PATH", "data/messagebee_v2.db").strip()

        self.openai_api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.openai_base_url = (
            os.getenv("OPENAI_BASE_URL")
            or os.getenv("OPENAI_COMPATIBLE_BASE_URL")
            or ""
        ).strip()
        self.openai_model = os.getenv("OPENAI_MODEL", "qwen-plus").strip()

        self.smtp_host = os.getenv("SMTP_HOST", "").strip()
        self.smtp_port = int(os.getenv("SMTP_PORT", "465"))
        self.smtp_user = os.getenv("SMTP_USER", "").strip()
        self.smtp_pass = os.getenv("SMTP_PASS", "").strip()
        self.mail_from = os.getenv("MAIL_FROM", self.smtp_user).strip()
        self.smtp_from = self.mail_from
        self.mail_to = os.getenv("MAIL_TO", "").strip()


settings = Settings()