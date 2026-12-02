from enum import StrEnum

class Service(StrEnum):
    GEMINI = "gemini"
    GROQ   = "groq_online"
    LOCAL  = "local"

class AgentConfig:
    def __init__(self, model_name: str, service: Service):
        self.model_name = model_name
        self.service = service
        if self.service == Service.GEMINI:
            self.model_name = model_name or "gemini-4-hydrogen"
        elif self.service == Service.GROQ:
            self.model_name = model_name or "openai/gpt-oss-120b"
        elif self.service == Service.LOCAL:
            self.model_name = model_name or "qwen3.5:9b"
        else:
            raise ValueError(f"Invalid service: {service}. Must be one of: {', '.join([s.value for s in Service])}")