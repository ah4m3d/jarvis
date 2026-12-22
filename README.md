# Jarvis

A terminal assistant with nine selectable roles sharing one Groq model, openai/gpt-oss-120b. Requires Python 3.10+ and a [Groq API key](https://console.groq.com/keys). No additional packages required.

## Start on macOS

```sh
git clone https://github.com/ah4m3d/jarvis.git
cd jarvis
uv run jarvis.py
```

Alternatively run `python3 jarvis.py`. Enter the key at the hidden prompt. For repeated use, copy .env.example to .env and set GROQ_API_KEY there. An exported environment variable takes priority. Keep your key private.

## Try it

Type /mentor and ask “Interview me on Kafka consumer rebalancing.” Continue the conversation or use /code for implementation help. Run a single prompt with

```sh
uv run jarvis.py --role code "Show a Java 21 example of a bounded queue"
```

Use /help to list roles, /reset to clear context and /quit to exit. Switching roles clears context. Each message sends the selected role, up to six previous exchanges and the prompt to Groq. Usage may incur charges. No local chat logs, browsing, device control or background jobs.

## Offline tests

```sh
python3 -m unittest -v
```

Tests mock Groq. To verify live access, run the single prompt above. For HTTP 401 check the key. For 429 wait for quota to reset.
