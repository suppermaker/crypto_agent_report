from dataclasses import dataclass

from langchain_core.callbacks.manager import adispatch_custom_event


@dataclass
class CustomContentEventData:
    content: str


async def send_start_thinking():
    return await adispatch_custom_event("thinking::beginning", {})


async def send_end_thinking():
    return await adispatch_custom_event("thinking::ending", {})

async def send_custom_content(chunk: str):
    return await adispatch_custom_event(
        "content::custom", {"chunk": CustomContentEventData(content=chunk)}
    )
