import os
from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI


def lets_think():
    ChatOpenAI(
        model="qwen-flash",
        base_url=os.getenv("QWEN_BASE_URL"),
        api_key=os.getenv("QWEN_API_KEY"),
        temperature=0,
    ).invoke(
        [SystemMessage(content="""Output `<thinking>`. DON'T OUTPUT ANYTHING ELSE.""")]
    )


def stop_thinking():
    model = ChatOpenAI(
        model="qwen-flash",
        base_url=os.getenv("QWEN_BASE_URL"),
        api_key=os.getenv("QWEN_API_KEY"),
        temperature=0,
    )
    model.invoke(
        [SystemMessage(content="""Output `</thinking>`. DON'T OUTPUT ANYTHING ELSE.""")]
    )


async def alets_think():
    await ChatOpenAI(
        model="qwen-flash",
        base_url=os.getenv("QWEN_BASE_URL"),
        api_key=os.getenv("QWEN_API_KEY"),
        temperature=0,
    ).ainvoke(
        [SystemMessage(content="""Output `<thinking>`. DON'T OUTPUT ANYTHING ELSE.""")]
    )


async def astop_thinking():
    await ChatOpenAI(
        model="qwen-flash",
        base_url=os.getenv("QWEN_BASE_URL"),
        api_key=os.getenv("QWEN_API_KEY"),
        temperature=0,
    ).ainvoke(
        [SystemMessage(content="""Output `</thinking>`. DON'T OUTPUT ANYTHING ELSE.""")]
    )
