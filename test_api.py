import os

from openai import OpenAI
from dotenv import load_dotenv


def main():
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("OPENAI_API_KEY is not set. Add it to .env or your shell environment.")
        return 1

    client = OpenAI(api_key=api_key)

    try:
        print("Testing OpenAI API...")
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            messages=[{"role": "user", "content": "Hello"}],
            max_tokens=10,
        )
        print("Success:", response.choices[0].message.content)
        return 0
    except Exception as exc:
        print(f"Error: {type(exc).__name__}: {str(exc)[:300]}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
