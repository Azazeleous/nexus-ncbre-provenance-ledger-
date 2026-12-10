# xAI Chat and Local Conversation History

The optional chat adapter preserves the original Grok + SQLite workflow while using the current native xAI SDK interface.

## Install and configure

```bash
python -m pip install -e ".[xai]"
export XAI_API_KEY='your-xai-api-key'
export XAI_MODEL='grok-4.6'
```

Choose a model enabled for your xAI account. The adapter does not hard-code an obsolete model alias and fails before making a request when either credential or model is missing.

## Use

```python
from nexus_ncbre.chat import ChatStore, XAIChatClient

store = ChatStore("chat_history.db")
client = XAIChatClient(store)

answer = client.send(
    session_id="operator-session-001",
    user_text="Explain the latest verified NCBRE receipt.",
    system_text="You are a concise engineering assistant. Distinguish evidence from inference.",
)
print(answer)
```

SQLite stores session ID, UTC timestamp, role, and message content. The adapter reloads the saved transcript and reconstructs native xAI SDK message objects for subsequent calls. A provider response is persisted only after the SDK returns text.

## Privacy and telemetry

- The database is local and is ignored by Git.
- Do not store API keys, passwords, wallet material, or private node configuration in chat messages.
- Do not publish the SQLite database to GitHub Pages.
- The xAI SDK may offer optional OpenTelemetry export. It is not enabled by this adapter. If enabled elsewhere, configure sensitive-attribute suppression where prompt/response capture is not appropriate.
- Provider availability, model access, usage limits, and billing remain controlled by the xAI account.

## SDK interface

This adapter follows the official xAI Python SDK's native `Client`, `client.chat.create()`, `system()`, `user()`, `assistant()`, and `chat.sample()` workflow. It does not assume the OpenAI Python SDK's `client.chat.completions.create()` method exists on xAI's native SDK.

Reference: [Official xAI Python SDK](https://github.com/xai-org/xai-sdk-python).
