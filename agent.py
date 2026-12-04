import os, requests

class ChatAgent:
    def __init__(self, system="You are a helpful, honest assistant.", max_messages=40):
        self.model = os.getenv("AGENT_MODEL", "gpt-4o-mini")
        self.base_url = os.getenv("AGENT_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        self.api_key = os.getenv("OPENAI_API_KEY", "")
        self.max_messages = max_messages
        self.system = {"role": "system", "content": system}
        self.history = []

    def reply(self, user_text: str) -> str:
        self.history.append({"role": "user", "content": user_text})
        self.history = self.history[-self.max_messages:]   # keep recent context only
        r = requests.post(
            f"{self.base_url}/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={"model": self.model, "messages": [self.system] + self.history},
            timeout=60,
        )
        r.raise_for_status()
        text = r.json()["choices"][0]["message"]["content"]
        self.history.append({"role": "assistant", "content": text})
        return text
