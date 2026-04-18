import asyncio
import os
from pathlib import Path

import certifi

os.environ.setdefault("SSL_CERT_FILE", certifi.where())

from dotenv import load_dotenv
from google.adk.integrations.slack import SlackRunner
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from slack_bolt.app.async_app import AsyncApp

from my_agent.agent import root_agent

load_dotenv(Path(__file__).parent / "my_agent" / ".env")


async def main():
    runner = Runner(
        app_name="my_agent",
        agent=root_agent,
        session_service=InMemorySessionService(),
        auto_create_session=True,
    )

    slack_app = AsyncApp(token=os.environ["SLACK_BOT_TOKEN"])
    slack_runner = SlackRunner(runner=runner, slack_app=slack_app)

    await slack_runner.start(app_token=os.environ["SLACK_APP_TOKEN"])


if __name__ == "__main__":
    asyncio.run(main())
