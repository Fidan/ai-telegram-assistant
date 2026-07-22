from clients.openai_client import OpenAIClient


class SessionManager:
    def __init__(
        self, api_key: str, api_url: str, model: str, system_prompt: str
    ) -> None:
        self.api_key = api_key
        self.api_url = api_url
        self.model = model
        self.system_prompt = system_prompt
        self.sessions: dict[int, OpenAIClient] = {}

    def get(self, user_id: int) -> OpenAIClient:
        """Get OpenAIClient session for the given user ID, creating a new session if it doesn't exist."""
        if user_id not in self.sessions:
            self.sessions[user_id] = OpenAIClient(
                api_key=self.api_key,
                api_url=self.api_url,
                model=self.model,
                system_prompt=self.system_prompt,
            )
        return self.sessions[user_id]

    def remove(self, user_id: int) -> None:
        """Remove the session for the specified user ID."""
        if user_id in self.sessions:
            del self.sessions[user_id]

    def clear(self) -> None:
        """Clear all user sessions."""
        self.sessions: dict[int, OpenAIClient] = {}
