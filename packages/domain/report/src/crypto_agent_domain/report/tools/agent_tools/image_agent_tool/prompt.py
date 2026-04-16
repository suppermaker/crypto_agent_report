IMAGE_AGENT_TOOL_PROMPT = """
Use image_agent_tool when user asks to extract/analyze images from chat uploads or attached documents.
The tool will:
1) detect extraction intent,
2) collect images from message and files,
3) classify images and extract structured fields for appendix B where applicable,
4) persist per-thread session memory.
"""

