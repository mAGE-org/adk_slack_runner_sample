import asyncio
import os
from pathlib import Path

import certifi

os.environ.setdefault("SSL_CERT_FILE", certifi.where())

from dotenv import load_dotenv
from google.adk.integrations.slack import SlackRunner
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from slack_bolt.app.async_app import AsyncApp

from my_agent.agent import root_agent

load_dotenv(Path(__file__).parent / "my_agent" / ".env")

BROADCAST_INTERVAL_SECONDS = 10
BROADCAST_PROMPT = "ユーザーを励ます一言メッセージを日本語で1文だけ作ってください。"


async def broadcast_loop(slack_app: AsyncApp, runner: Runner, target: str):
    user_id = "broadcast"
    session_id = f"broadcast-{target}"
    while True:
        try:
            chunks = []
            async for event in runner.run_async(
                user_id=user_id,
                session_id=session_id,
                new_message=types.Content(
                    role="user",
                    parts=[types.Part(text=BROADCAST_PROMPT)],
                ),
            ):
                if event.content and event.content.parts:
                    for part in event.content.parts:
                        if part.text:
                            chunks.append(part.text)
            text = "".join(chunks).strip() or "(no text)"
            await slack_app.client.chat_postMessage(channel=target, text=text)
        except Exception as e:
            print(f"broadcast error: {e}")
        await asyncio.sleep(BROADCAST_INTERVAL_SECONDS)


async def main():
    runner = Runner(
        app_name="my_agent",
        agent=root_agent,
        session_service=InMemorySessionService(),
        auto_create_session=True,
    )

    slack_app = AsyncApp(token=os.environ["SLACK_BOT_TOKEN"])
    slack_runner = SlackRunner(runner=runner, slack_app=slack_app)

    target = os.environ["SLACK_BROADCAST_TARGET"]

    await asyncio.gather(
        slack_runner.start(app_token=os.environ["SLACK_APP_TOKEN"]),
        broadcast_loop(slack_app, runner, target),
    )


if __name__ == "__main__":
    asyncio.run(main())
