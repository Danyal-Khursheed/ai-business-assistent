from collections.abc import AsyncIterator

from google import genai
from google.genai import types

from src.ai.prompts.system import SYSTEM_PROMPT
from src.ai.providers.base import AIProvider
from src.core.config import settings
from src.schemas.ai_response import AIResponse


class GeminiProvider(AIProvider):
    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
    ) -> None:
        self.api_key = api_key if api_key is not None else settings.gemini_api_key
        self.model = model or settings.gemini_model
        self._client = genai.Client(api_key=self.api_key) if self.api_key else None


        

    def _contents(self, messages: list[dict[str, str]]) -> list[types.Content]:
        return [
            types.Content(
                role="user" if message["role"] == "user" else "model",
                parts=[types.Part(text=message["content"])],
            )
            for message in messages
            if message["role"] in {"user", "assistant"}
        ]

    def _config(self) -> types.GenerateContentConfig:
        return types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT)

    async def generate(self, messages: list[dict[str, str]]) -> str:
    
        if not self._client:
            raise RuntimeError("GEMINI_API_KEY is not set.")

        response = await self._client.aio.models.generate_content(
            model=self.model,
            contents=self._contents(messages),
            config=self._config(),
        )
      
        usage = response.usage_metadata

        if usage:
            print("Prompt tokens:", usage.prompt_token_count)
            print("Completion tokens:", usage.candidates_token_count)
            print("Total tokens:", usage.total_token_count)
            print("Prompt token details:", usage.prompt_tokens_details)
        else:
            print("Token usage metadata is not available.")

        return AIResponse(
            content=(response.text or "").strip(),
            prompt_tokens=usage.prompt_token_count if usage else None,
            completion_tokens=usage.candidates_token_count if usage else None,
            total_tokens=usage.total_token_count if usage else None,
            model=response.model_version or self.model,
        )

    async def generate_stream(
        self, messages: list[dict[str, str]]
    ) -> AsyncIterator[types.GenerateContentResponse]:
        if not self._client:
            raise RuntimeError("GEMINI_API_KEY is not set.")

        stream = await self._client.aio.models.generate_content_stream(
            model=self.model,
            contents=self._contents(messages),
            config=self._config(),
        )
        async for chunk in stream:
            yield chunk

    async def generate_title(
            self,message:str
    )->str:
          if not self._client:
            raise RuntimeError("GEMINI_API_KEY is not set.")
          
          response = await self._client.aio.models.generate_content(
                model=self.model,
                contents=f"""
                    Generate a short and meaningful title for this conversation.

                        Rules:
                        - Maximum 6 words.
                        - Do not use quotation marks.
                        - Return only the title.
                        - Do not answer the user's question.

                        User message:
                        {message}
                        """,
                config=self._config(),

            
          )
          return(response.text)
    
    async def generate_conversation_summary(
        self,
        existing_summary: str | None,
        new_messages: list[dict[str, str]],
    ) -> str:
        if not self._client:
            raise RuntimeError("GEMINI_API_KEY is not set.")

        # Format messages concisely
        formatted_messages = "\n".join([
            f"{msg['role'].upper()}: {msg['content']}"
            for msg in new_messages
        ])

        if existing_summary and existing_summary.strip():
            prompt = f"""You are a conversation summarization assistant. Update the existing summary with new information.

EXISTING SUMMARY:
{existing_summary}

NEW MESSAGES:
{formatted_messages}

INSTRUCTIONS:
- Merge old summary with new messages
- Keep only important facts, decisions, preferences, and unresolved tasks
- Remove redundant information
- Keep it concise (under 500 tokens)
- Do not invent information

Return ONLY the updated summary, nothing else."""
        else:
            prompt = f"""You are a conversation summarization assistant. Create a summary of these messages.

MESSAGES:
{formatted_messages}

INSTRUCTIONS:
- Extract important facts, decisions, preferences, and unresolved tasks
- Keep it concise (under 500 tokens)
- Do not invent information

Return ONLY the summary, nothing else."""

        response = await self._client.aio.models.generate_content(
            model=self.model,
            contents=prompt,
        )

        return (response.text or "").strip()
