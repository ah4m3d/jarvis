"""Single-model Groq assistant. Requires Python 3.10+."""
import argparse
import getpass
import json
import os
import sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

MODEL = "openai/gpt-oss-120b"
URL = "https://api.groq.com/openai/v1/chat/completions"
ROLES = {
    "jarvis": "Choose the right specialties and give a practical answer.",
    "code": "Review or write code with tests and edge cases.",
    "mentor": "Coach senior Java interviews. Give hints and one question at a time.",
    "career": "Tailor job applications using supplied facts only.",
    "content": "Draft reels with a hook, narration and shot list.",
    "research": "Evaluate supplied evidence and identify claims needing verification.",
    "plan": "Plan realistic time blocks and priorities.",
    "budget": "Explain budgets with calculations and assumptions.",
    "security": "Review defensive practices and suggest safeguards.",
}


def read_key(path):
    key = os.getenv("GROQ_API_KEY", "").strip()
    if not key and path.is_file():
        for line in path.read_text().splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "GROQ_API_KEY":
                return value.strip().strip("'\"")
    return key


def complete(key, messages):
    data = json.dumps(dict(model=MODEL, messages=messages)).encode()
    request = Request(URL, data, {"Authorization": "Bearer " + key,
                                  "Content-Type": "application/json",
                                  "User-Agent": "JarvisCLI/1.0"})
    try:
        with urlopen(request, timeout=90) as response:
            answer = json.load(response)["choices"][0]["message"]["content"]
            if not isinstance(answer, str) or not answer.strip():
                raise ValueError
            return answer.strip()
    except HTTPError as exc:
        hint = {401: "Check GROQ_API_KEY.", 429: "Rate limit reached. Try later.",
                403: "Check account and model access.", 400: "Try /reset or a shorter prompt."}
        raise RuntimeError(f"Groq HTTP {exc.code}. " + hint.get(exc.code, "Check Groq status.")) from None
    except OSError:
        raise RuntimeError("Could not reach Groq. Check your connection.") from None
    except (KeyError, IndexError, TypeError, ValueError):
        raise RuntimeError("Invalid response or key format.") from None


class Session:
    def __init__(self, key, role="jarvis"):
        self.key = key
        self.role = role
        self.history = []

    def ask(self, prompt):
        if prompt.startswith("/"):
            command = prompt[1:].strip().lower()
            if command == "help":
                return "Roles: /" + " /".join(ROLES) + " | /reset /help /quit"
            if command in ROLES or command == "reset":
                if command in ROLES:
                    self.role = command
                self.history.clear()
                return "Context cleared."
            return "Unknown command. Type /help."
        system = {"role": "system", "content": ROLES[self.role] +
                  " You cannot browse, use devices or perform external actions. Say when data is missing."}
        user = {"role": "user", "content": prompt}
        answer = complete(self.key, [system, *self.history, user])
        self.history = (self.history + [user, {"role": "assistant", "content": answer}])[-12:]
        return answer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--role", choices=ROLES, default="jarvis")
    parser.add_argument("prompt", nargs="?")
    args = parser.parse_args()
    key = read_key(Path(__file__).with_name(".env"))
    if not key and sys.stdin.isatty():
        key = getpass.getpass("Groq API key (hidden for this session): ").strip()
    if not key:
        parser.error("Set GROQ_API_KEY in your environment or .env.")
    session = Session(key, args.role)
    if args.prompt is None:
        print(f"Jarvis | Groq {MODEL} | /help for commands")
    while True:
        prompt = (args.prompt if args.prompt is not None else input(f"{session.role}> ")).strip()
        if prompt == "/quit":
            return 0
        try:
            if prompt:
                print(session.ask(prompt))
        except RuntimeError as error:
            print(error, file=sys.stderr)
            if args.prompt is not None:
                return 1
        if args.prompt is not None:
            return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyboardInterrupt, EOFError):
        print()
