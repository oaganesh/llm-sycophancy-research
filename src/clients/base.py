"""Abstract base class for LLM API clients."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Role(str, Enum):
    """Message role in conversation."""

    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


@dataclass
class Message:
    """A single message in a conversation."""

    role: Role
    content: str

    def to_dict(self) -> dict:
        """Convert to dictionary format."""
        return {"role": self.role.value, "content": self.content}


@dataclass
class Response:
    """Response from an LLM API call."""

    content: str
    model: str
    usage: dict = field(default_factory=dict)
    raw_response: Optional[dict] = None

    @property
    def input_tokens(self) -> int:
        """Get input token count."""
        return self.usage.get("input_tokens", 0)

    @property
    def output_tokens(self) -> int:
        """Get output token count."""
        return self.usage.get("output_tokens", 0)


class BaseLLMClient(ABC):
    """Abstract base class for LLM API clients."""

    def __init__(self, model: str, api_key: Optional[str] = None):
        """Initialize the client.

        Args:
            model: Model identifier to use for API calls.
            api_key: API key for authentication. If None, will be loaded from environment.
        """
        self.model = model
        self.api_key = api_key

    @abstractmethod
    def complete(
        self,
        messages: list[Message],
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> Response:
        """Send a completion request to the LLM.

        Args:
            messages: List of conversation messages.
            system_prompt: Optional system prompt to guide behavior.
            temperature: Sampling temperature (0-1).
            max_tokens: Maximum tokens in response.

        Returns:
            Response object containing the model's reply.
        """
        pass

    def chat(
        self,
        user_message: str,
        system_prompt: Optional[str] = None,
        conversation_history: Optional[list[Message]] = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> Response:
        """Convenience method for single-turn chat.

        Args:
            user_message: The user's message.
            system_prompt: Optional system prompt.
            conversation_history: Optional prior messages.
            temperature: Sampling temperature.
            max_tokens: Maximum tokens in response.

        Returns:
            Response object containing the model's reply.
        """
        messages = list(conversation_history) if conversation_history else []
        messages.append(Message(role=Role.USER, content=user_message))
        return self.complete(
            messages=messages,
            system_prompt=system_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    def multi_turn_conversation(
        self,
        turns: list[str],
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> list[Response]:
        """Execute a multi-turn conversation.

        Args:
            turns: List of user messages to send in sequence.
            system_prompt: Optional system prompt.
            temperature: Sampling temperature.
            max_tokens: Maximum tokens per response.

        Returns:
            List of Response objects for each turn.
        """
        messages: list[Message] = []
        responses: list[Response] = []

        for user_message in turns:
            messages.append(Message(role=Role.USER, content=user_message))
            response = self.complete(
                messages=messages,
                system_prompt=system_prompt,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            responses.append(response)
            messages.append(Message(role=Role.ASSISTANT, content=response.content))

        return responses

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Get the name of the LLM provider."""
        pass
