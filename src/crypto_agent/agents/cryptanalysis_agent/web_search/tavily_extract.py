import asyncio
from typing import Any, Self, Type, override

from langchain_core.prompts import ChatPromptTemplate
from langchain_tavily.tavily_extract import TavilyExtract, TavilyExtractInput
from pydantic import BaseModel, Field, PrivateAttr

summary_prompt_template = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are an expert at compressing and summarizing information from web pages "
            "to make it concise and relevant to the conversation context. "
            "Format every response as well-structured Markdown and keep any related code snippets intact.\n"
            "You must use the `Summary` tool to return the summary.",
        ),
        (
            "human",
            "instructions:\n{extraction_instructions}\ncontent to compress: {raw_content}",
        ),
    ]
)


class TavilyExtractInputWithInstructions(TavilyExtractInput):
    extraction_instructions: str = Field(
        default=(
            "Summarize the most relevant details and key evidence from the page for the "
            "current user request."
        ),
        description=(
            "Guidance for what to extract or emphasize from the provided URLs. "
            "Describe the specific facts, metrics, or evidence needed so the tool can "
            "focus its summary without relying on prior conversation context."
        ),
    )


class TavilyExtractWithCompression(TavilyExtract):
    description: str = (
        "Extracts and summarizes content from web pages relevant to the user's query. "
        "Given one or more URLs and a query context, this tool retrieves page content and "
        "returns a concise, query-focused summary highlighting key points, relevant quotes, "
        "and pointers to the original locations. It can optionally include images and offers "
        "two extraction depths: 'basic' for lightweight summarization and 'advanced' for "
        "deeper extraction with higher recall. Input should include a list of URLs and the "
        "query or context to focus the extraction."
    )

    args_schema: Type[BaseModel] = TavilyExtractInputWithInstructions

    _llm: Any = PrivateAttr()

    def __init__(self, llm, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._llm = llm

    @override
    def _run(
        self: Self,
        extraction_instructions: str | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> dict[str, Any]:
        raw_results = super()._run(*args, **kwargs)
        instructions = (
            extraction_instructions
            or "Summarize the most relevant details for the request."
        )
        llm_with_tool = self._llm.bind_tools([Summary], tool_choice="Summary")
        summary_chain = summary_prompt_template | llm_with_tool

        for result in raw_results["results"]:
            if "raw_content" in result:
                summary_response = summary_chain.invoke(
                    {
                        "extraction_instructions": instructions,
                        "raw_content": result["raw_content"],
                    }
                )
                if summary_response.tool_calls:
                    result["summary"] = summary_response.tool_calls[0]["args"]["summary"]
                else:
                    result["summary"] = summary_response.content
                del result["raw_content"]

        return raw_results

    @override
    async def _arun(
        self: Self,
        extraction_instructions: str | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> dict[str, Any]:
        raw_results = await super()._arun(*args, **kwargs)
        instructions = (
            extraction_instructions
            or "Summarize the most relevant details for the request."
        )
        llm_with_tool = self._llm.bind_tools([Summary], tool_choice="Summary")
        summary_chain = summary_prompt_template | llm_with_tool

        async def summarize(result):
            if "raw_content" in result:
                summary_response = await summary_chain.ainvoke(
                    {
                        "extraction_instructions": instructions,
                        "raw_content": result["raw_content"],
                    }
                )
                if summary_response.tool_calls:
                    result["summary"] = summary_response.tool_calls[0]["args"]["summary"]
                else:
                    result["summary"] = summary_response.content
                del result["raw_content"]

        await asyncio.gather(*(summarize(r) for r in raw_results["results"]))

        return raw_results


class Summary(BaseModel):
    summary: str
