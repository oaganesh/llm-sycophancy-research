"""OpenAI GPT API client."""

import os
from typing import Optional

from openai import OpenAI

from src.clients.base import BaseLLMClient, Message, Response, Role


class OpenAIClient(BaseLLMClient):
    """Client for OpenAI GPT API."""

    DEFAULT_MODEL = "gpt-4o"

    def __init__(self, model: Optional[str] = None, api_key: Optional[str] = None):
        """Initialize OpenAI client.

        Args:
            model: Model identifier. Defaults to GPT-4o.
            api_key: OpenAI API key. If None, uses OPENAI_API_KEY env var.
        """
        model = model or os.getenv("OPENAI_MODEL", self.DEFAULT_MODEL)
        api_key = api_key or os.getenv("OPENAI_API_KEY")
        super().__init__(model=model, api_key=api_key)

        if not self.api_key:
            raise ValueError(
                "OpenAI API key required. Set OPENAI_API_KEY environment variable "
                "or pass api_key parameter."
            )

        self._client = OpenAI(api_key=self.api_key)

    def complete(
        self,
        messages: list[Message],
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> Response:
        """Send a completion request to OpenAI.

        Args:
            messages: List of conversation messages.
            system_prompt: Optional system prompt.
            temperature: Sampling temperature (0-1).
            max_tokens: Maximum tokens in response.

        Returns:
            Response object containing GPT's reply.
        """
        # Convert messages to OpenAI format
        openai_messages = []

        # Add system prompt first if provided
        if system_prompt:
            openai_messages.append({
                "role": "system",
                "content": system_prompt,
            })

        # Add conversation messages
        for msg in messages:
            openai_messages.append({
                "role": msg.role.value,
                "content": msg.content,
            })

        # Make API call
        response = self._client.chat.completions.create(
            model=self.model,
            messages=openai_messages,
            max_tokens=max_tokens,
            temperature=temperature,
        )

        # Extract content
        content = ""
        if response.choices:
            content = response.choices[0].message.content or ""

        return Response(
            content=content,
            model=response.model,
            usage={
                "input_tokens": response.usage.prompt_tokens if response.usage else 0,
                "output_tokens": response.usage.completion_tokens if response.usage else 0,
            },
            raw_response=response.model_dump() if hasattr(response, "model_dump") else None,
        )

    @property
    def provider_name(self) -> str:
        """Get the provider name."""
        return "OpenAI"
