from chat_history import ChatHistory
from openai import AsyncOpenAI

import logging

logger = logging.getLogger(__name__)

# from openai.error import OpenAIClientError


class OpenAIClient:

    @property
    def messages_count(self) -> int:
        return self.chat_history.messages_count

    @property
    def dialogs_count(self) -> int:
        return self.chat_history.dialogs_count

    def __init__(
        self, api_key: str, api_url: str, model: str, system_prompt: str
    ) -> None:
        logger.info(
            "Initializing OpenAIClient with model %s",
            model,
        )
        self.client = AsyncOpenAI(api_key=api_key, base_url=api_url)
        self.model = model
        self.chat_history = ChatHistory()
        self.system_prompt = system_prompt

    async def stream(self, prompt: str):
        """Generate AI answer for user question."""
        logger.info(f"Sending prompt: {prompt}")
        messages = [{"role": "system", "content": self.system_prompt}]

        for message in self.chat_history.get():
            messages.append({"role": message.role.value, "content": message.text})
        messages.append({"role": "user", "content": prompt})

        answer = None
        try:
            request = await self.client.chat.completions.create(
                model=self.model, messages=messages, stream=True
            )
            full_answer = ""
            async for chunk in request:
                if not chunk.choices:
                    continue
                text = chunk.choices[0].delta.content
                if text:
                    full_answer += text
                    yield text

            logger.info(
                "Response received (%d chars)",
                len(full_answer),
            )
            self.chat_history.save_exchange(prompt, full_answer)
        except Exception as e:
            logger.exception(f"Error: {e}")
            raise

    async def send(self, prompt: str) -> str:
        """Generate AI answer for user question."""
        logger.info(f"Sending prompt: {prompt}")
        messages = [{"role": "system", "content": self.system_prompt}]

        for message in self.chat_history.get():
            messages.append({"role": message.role.value, "content": message.text})

        messages.append({"role": "user", "content": prompt})

        answer = None
        try:
            request = self.client.chat.completions.create(
                model=self.model, messages=messages
            )
            answer = request.choices[0].message.content
            logger.info(
                "Response received (%d chars)",
                len(answer),
            )
            self.chat_history.save_exchange(prompt, answer)
        except Exception as e:
            logger.exception(f"Error: {e}")
            raise
        return answer
