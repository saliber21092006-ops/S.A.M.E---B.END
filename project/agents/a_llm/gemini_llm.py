from google import genai
from django.conf import settings
from .base import BaseLLM
import time, random

class GeminiLLM(BaseLLM):
    def __init__(self, model=None):
        self.model = model or settings.GEMINI_MODEL
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)

    def _prepare_messages(self, messages):
        if not messages:
            raise ValueError("Messages can't be blank")

        system_instruction = None
        contents = []

        for message in messages:
            # print(f"MESSAGES: {message}")
            role = message.get("role")
            content = message.get("content", "")

            if not content:
                continue

            if role == "system":
                system_instruction = (f"{system_instruction}\n{content}" if system_instruction else content)
            elif role == "assistant":
                contents.append({
                    "role": "model",
                    "parts": [{"text": content}]
                })
            else:
                contents.append({
                    "role": "user",
                    "parts": [{"text": content}]
                })
        
        return system_instruction, contents

    def generate(self, messages):
        for attempt in range(3):
            try:
                system_instruction, contents = self._prepare_messages(messages)
                print("[GLLM] Gemini generating response.....")
    
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=contents,
                    config={"system_instruction": system_instruction} if system_instruction else None
                )
    
                print('[AI]:', response.text)
                return response.text
            except Exception as e:
                if "503" in str(e) and attempt < 2:
                    wait = 2 ** attempt
                    print(f"[GLLM] Gemini unavailable. Retrying in {wait} seconds...")
                    time.sleep(wait)
                else:
                    raise RuntimeError(f"Gemini generation error: {e}") from e
            
    def stream_generate(self, messages):
        if not messages:
            raise ValueError("Messages can't be left blank")

        system_instruction, contents = (self._prepare_messages(messages))
        max_attempts = 3
        for attempt in range(max_attempts):
            try:
                print(f"[GLLM] Gemini streaming attempt: {attempt + 1}/{max_attempts}")
                response = self.client.models.generate_content_stream(
                    model=self.model,
                    contents=contents,
                    config={"system_instruction": system_instruction}
                )

                received_content = False

                for chunk in response:
                    content = chunk.text
                    if content:
                        received_content += True
                        yield content

                print("\n[GLLM] Gemini streaming completed")
                return

            except Exception as e:
                error = str(e)
                is_server_error = ("503" in error or "UNAVAILABLE" in error)

                if received_content:
                    raise RuntimeError(f"Gemini streaming interupted: {e}") from e
                if is_server_error and attempt < max_attempts - 1:
                    wait_time = (2 ** attempt) + random.uniform(0, 1)
                    print(f"[GLLM] Gemini temporarily unavailable. Retrying in {wait_time:.1f} seconds....")
                    time.sleep(wait_time)
                else:
                    raise RuntimeError(f"Gemini streaming error: {e}") from e