import base64
import urllib.parse

import google.genai as genai
import requests

from backend.utils.config import (
    GOOGLE_API_KEY,
    LLM_MODEL
)

from backend.utils.logger import logger


class GeminiClient:

    POLLINATIONS_BASE_URL = "https://image.pollinations.ai/prompt"

    def __init__(self):
        self.client = genai.Client(api_key=GOOGLE_API_KEY)
        self.model = LLM_MODEL
        logger.info("Gemini initialized.")

    def generate(self, prompt: str, model: str = None):
        active_model = model if model is not None else self.model
        response = self.client.models.generate_content(
            model=active_model,
            contents=prompt,
        )
        return response.text

    def _format_image_error(self, exception: Exception) -> str:
        text = str(exception)
        lower_text = text.lower()

        if "pollinations" in lower_text or "quota" in lower_text or "rate limit" in lower_text:
            return (
                "Pollinations image generation failed due to quota, rate limiting, or service access. "
                "Check the Pollinations service status and try again. "
                f"Raw error: {text}"
            )

        return f"Image generation failed: {text}"

    def _build_pollinations_url(self, prompt: str, size: str = "512x512") -> str:
        quote_prompt = urllib.parse.quote(prompt, safe="")
        width, height = 512, 512
        try:
            width, height = [int(v) for v in size.split("x")]
        except Exception:
            pass

        return f"{self.POLLINATIONS_BASE_URL}/{quote_prompt}?w={width}&h={height}"

    def generate_image(self, prompt: str, size: str = "512x512", n: int = 1, model: str = None):
        """Generate images for `prompt` using the Pollinations API.

        Returns a list of base64-encoded PNG strings.
        """
        url = self._build_pollinations_url(prompt, size)

        results = []
        try:
            for _ in range(n):
                response = requests.get(url, timeout=60)
                if response.status_code != 200:
                    raise RuntimeError(
                        f"Pollinations request failed with status {response.status_code}: {response.text}"
                    )

                encoded = base64.b64encode(response.content).decode("utf-8")
                results.append(encoded)

            return results
        except Exception as e:
            raise RuntimeError(self._format_image_error(e))
