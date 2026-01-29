import os
from typing import List

from litellm import embedding


def qwen_text_embedding_v4(
        text: List[str],
        api_key: str | None = None,
) -> list | None:
    """Get text embeddings from Qwen V4 Embedding API.
    Args:
        text: The input text to be embedded.
        api_key: The API key for authentication. If None, will use the 'QWEN_API_KEY' environment variable.
    Returns:
        A list of floats representing the text embedding.
    """
    if api_key is None:
        api_key = os.getenv("QWEN_API_KEY")
    api_base = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    embedding_response = embedding(
        input=text,
        model="openai/text-embedding-v4",
        api_base=api_base,
        api_key=api_key,
    )
    return [item['embedding'] for item in embedding_response.data]


if __name__ == "__main__":
    sample_text = ["Hello, world!", "This is a test."]
    embeddings = qwen_text_embedding_v4(sample_text)
    print(embeddings)
