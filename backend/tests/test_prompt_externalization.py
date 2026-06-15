from app.agents.supervisor import SupervisorAgent
from app.core.config import settings


class DummyProvider:
    def __init__(self):
        self.last_messages = None

    def chat(self, messages, model=None):
        self.last_messages = messages
        return {"ok": True, "echo": messages}


def test_supervisor_uses_prompt_template(tmp_path, monkeypatch):
    # ensure template exists (it does in repo); instantiate supervisor with dummy provider
    dummy = DummyProvider()
    tools = {"memory": None, "observability": None, "provider_router": None}

    # create a fake provider_router that returns our dummy
    class PR:
        def get(self, name=None):
            return dummy

    tools["provider_router"] = PR()

    sup = SupervisorAgent(settings, tools)
    task = {"intent": "chat", "task": "say hello"}
    res = sup.handle_task(task)
    # provider should have received a message with the marker from template
    assert dummy.last_messages is not None
    msg = dummy.last_messages[0]["content"]
    assert "SUPERVISOR_PROMPT_V1" in msg
