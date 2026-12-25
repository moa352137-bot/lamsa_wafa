import httpx

from app.core.settings import settings


def main() -> None:
    api_key = settings.gemini_api_key.strip()
    model = settings.embedding_model.strip()

    if not api_key:
        raise SystemExit("Gemini API key is missing from .env.")

    if not model:
        raise SystemExit("EMBEDDING_MODEL is missing from .env.")

    url = (
        "https://generativelanguage.googleapis.com/v1beta/"
        f"models/{model}:embedContent"
    )

    samples = [
        (
            "Arabic",
            "Represent this text for retrieval: "
            "مركز متطوعي لمسة وفاء الشبابي تأسس عام 2013 في قطاع غزة.",
        ),
        (
            "English",
            "Find the passage that answers this question: "
            "When was Lamsa Wafa Youth Volunteers Center founded?",
        ),
    ]

    with httpx.Client(timeout=30.0) as client:
        for language, text in samples:
            try:
                response = client.post(
                    url,
                    headers={
                        "x-goog-api-key": api_key,
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": f"models/{model}",
                        "content": {"parts": [{"text": text}]},
                    },
                )
            except httpx.RequestError as error:
                print(f"{language} request failed: {type(error).__name__}")
                raise SystemExit(1) from None

            if response.status_code != 200:
                print(f"{language} request failed: HTTP {response.status_code}")
                try:
                    message = response.json().get("error", {}).get("message")
                    if message:
                        print("Provider message:", message)
                except ValueError:
                    pass
                raise SystemExit(1)

            result = response.json()
            values = result.get("embedding", {}).get("values", [])

            if not values:
                raise SystemExit(f"{language} response had no embedding vector.")

            print(
                f"{language} embedding created; "
                f"dimensions: {len(values)}"
            )


if __name__ == "__main__":
    main()