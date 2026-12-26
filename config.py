from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    environment: str = "dev"
    public_api_prefix: str = "/api/v1/public"
    secret_key: str 
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    cors_origins: list[str] = ["http://127.0.0.1:8000", "http://localhost:8000"]
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


    @property
    def dev(self) -> bool:
        return self.environment.lower() == "dev"


settings = Settings() # type: ignore[call-arg]


ALLOWED_TAGS = [
    "p",
    "br",
    "strong",
    "b",
    "em",
    "i",
    "u",
    "s",
    "del",
    "ins",
    "kbd",
    "mark",
    "sub",
    "sup",
    "blockquote",
    "code",
    "pre",
    "h1",
    "h2",
    "h3",
    "h4",
    "ul",
    "ol",
    "li",
    "a",
    "div",
    "span",
]

ALLOWED_ATTRS = {
    "a": ["href", "title", "target"],
    "div": ["align"],
    "p": ["align"],
}

TAG_COLORS = [
    ("#16a34a", "#ffffff"),
    ("#2563eb", "#ffffff"),
    ("#9333ea", "#ffffff"),
    ("#d97706", "#ffffff"),
    ("#db2777", "#ffffff"),
    ("#940d35", "#ffffff"),
    ("#94690d", "#ffffff"),
    ("#410d94", "#ffffff"),
    ("#0d7994", "#ffffff"),
]
