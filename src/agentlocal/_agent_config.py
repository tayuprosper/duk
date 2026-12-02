from enum import StrEnum

class Service(StrEnum):
    GEMINI = "gemini"
    GROQ   = "groq_online"
    LOCAL  = "local"

class AgentConfig:
    def __init__(self, model_name: str, service: Service):
        self.model_name = model_name
        self.service = service