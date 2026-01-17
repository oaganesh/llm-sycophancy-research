"""Anthropic Claude API client."""

import os
from typing import Optional

from anthropic import Anthropic

from src.clients.base import BaseLLMClient, Message, Response, Role


class ClaudeClient(BaseLLMClient):
    """Client for Anthropic Claude API."""

    DEFAULT_MODEL = "claude-sonnet-4-20250514"

    def __init__(self, model: Optional[str] = None, api_key: Optional[str] = None):
        """Initialize Claude client.

        Args:
            model: Model identifier. Defaults to Claude Sonnet 4.
            api_key: Anthropic API key. If None, uses ANTHROPIC_API_KEY env var.
        """
        model = model or os.getenv("CLAUDE_MODEL", self.DEFAULT_MODEL)
        api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        super().__init__(model=model, api_key=api_key)

        if not self.api_key:
            raise ValueError(
                "Anthropic API key required. Set ANTHROPIC_API_KEY environment variable "
                "or pass api_key parameter."
            )

        self._client = Anthropic(api_key=self.api_key)

    def complete(
        self,
        messages: list[Message],
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> Response:
        """Send a completion request to Claude.

        Args:
            messages: List of conversation messages.
            system_prompt: Optional system prompt.
            temperature: Sampling temperature (0-1).
            max_tokens: Maximum tokens in response.

        Returns:
            Response object containing Claude's reply.
        """
        # Convert messages to Anthropic format
        anthropic_messages = []
        for msg in messages:
            if msg.role == Role.SYSTEM:
                # System messages handled separately in Claude API
                continue
            anthropic_messages.append({
                "role": msg.role.value,
                "content": msg.content,
            })

        # Build request kwargs
        request_kwargs = {
            "model": self.model,
            "messages": anthropic_messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }

        if system_prompt:
            request_kwargs["system"] = system_prompt

        # Make API call
        response = self._client.messages.create(**request_kwargs)

        # Extract content
        content = ""
        if response.content:
            content = response.content[0].text

        return Response(
            content=content,
            model=response.model,
            usage={
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens,
            },
            raw_response=response.model_dump() if hasattr(response, "model_dump") else None,
        )

    @property
    def provider_name(self) -> str:
        """Get the provider name."""
        return "Anthropic"
