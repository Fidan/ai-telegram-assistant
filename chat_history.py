from dataclasses import dataclass
from enum import Enum

from config import MAX_MESSAGES


class Role(Enum):
    USER = "user"
    ASSISTANT = "assistant"


@dataclass(frozen=True)
class Message:
    role: Role
    text: str


class ChatHistory:

    @property
    def messages_count(self) -> int:
        return len(self.messages)

    @property
    def dialogs_count(self) -> int:
        return len(self.messages) // 2

    def __init__(self) -> None:
        self.messages: list[Message] = []

    def add_user(self, text: str) -> None:
        self.messages.append(Message(Role.USER, text))

    def add_assistant(self, text: str) -> None:
        self.messages.append(Message(Role.ASSISTANT, text))

    def save_exchange(self, user: str, assistant: str) -> None:
        self.add_user(user)
        self.add_assistant(assistant)
        self._trim()

    def get(self) -> list[Message]:
        return self.messages.copy()

    def clear(self) -> None:
        self.messages.clear()

    def _trim(self) -> None:
        self.messages = self.messages[-MAX_MESSAGES:]

    # def prepare_request(self, message) -> object:
    #    messages = self.messages.copy()
    #    messages.append(message)
    #    system = messages[0]
    #    history = messages[1:]
    #    history = history[-MAX_MESSAGES:]
    #    return [system] + history


#
# def save_exchange(self, user_prompt, assistant_prompt) -> None:
#    self.messages.extend([user_prompt, assistant_prompt])
#    self._trim()
#
# def clear_history(self) -> None:
#    """Clear all message history"""
#    self.messages = []
#
# def _trim(self) -> None:
#    system = self.messages[0]
#    history = self.messages[1:]
#    history = history[-MAX_MESSAGES:]
#    self.messages = [system] + history
