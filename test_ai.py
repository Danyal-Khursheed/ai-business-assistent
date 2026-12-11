import asyncio

from src.ai.providers.gemini import GeminiProvider


async def main() -> None:
    try:
        provider = GeminiProvider()
        prompt = "What is the capital of France tell me in 50 words?"
        messages = [{"role": "user", "content": prompt}]

        print("\n--- Streaming Response ---\n")

        usage = None
        async for chunk in provider.generate_stream(messages):
            if chunk.text:
                print(chunk.text, end="", flush=True)
            if chunk.usage_metadata:
                usage = chunk.usage_metadata

        print("\n")
        print("--- Token Usage ---")
        if usage:
            print("Prompt tokens:", usage.prompt_token_count)
            print("Output tokens:", usage.candidates_token_count)
            print("Total tokens:", usage.total_token_count)
        else:
            print("Token usage was not returned")

        print("\n--- Standard Response ---\n")
        response = await provider.generate(messages)
        print(response)
    except Exception as error:
        print("\nError occurred while generating response:")
        print(error)


if __name__ == "__main__":
    asyncio.run(main())
