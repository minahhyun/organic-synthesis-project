"""Check Gemini authentication with a read-only model-list request; never print secrets."""
import os
import sys
import argparse


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-sdk", action="store_true",
                        help="check google-genai import in this Python without reading the API key")
    args = parser.parse_args()
    if args.check_sdk:
        try:
            from google import genai
            from importlib.metadata import version
        except Exception as exc:
            print("SDK_MISSING: %s" % type(exc).__name__)
            return 3
        print("SDK_OK: google-genai %s imported by %s" % (version("google-genai"), sys.executable))
        return 0

    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        print("AUTH_NOT_CHECKED: GEMINI_API_KEY is not set")
        return 2
    try:
        from google import genai

        client = genai.Client(api_key=key)
        next(iter(client.models.list()), None)
    except Exception as exc:
        # Deliberately suppress exception text: some HTTP stacks include request details.
        print("AUTH_FAILED: %s" % type(exc).__name__)
        return 1
    print("AUTH_OK: authenticated model-list request succeeded; no generation was run")
    return 0


if __name__ == "__main__":
    sys.exit(main())
