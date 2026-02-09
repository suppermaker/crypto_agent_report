"""Patches for ZKP domain specific issues."""

from typing import Any


def filter_empty_tool_calls(messages: list[Any]) -> list[Any]:
    """Filter out tool calls with empty names from messages.
    
    Some AI models (especially Qwen3) sometimes generate tool calls with empty names,
    which cause errors in ToolNode execution. This function filters them out.
    
    Args:
        messages: List of messages to filter
        
    Returns:
        List of messages with empty tool calls removed
    """
    filtered_messages = []
    
    for message in messages:
        # Create a shallow copy of the message
        filtered_message = message
        
        # Check if message has tool_calls attribute
        if hasattr(message, 'tool_calls') and message.tool_calls:
            # Filter tool calls with non-empty names
            valid_tool_calls = [
                tc for tc in message.tool_calls 
                if (tc.get('name') if isinstance(tc, dict) else getattr(tc, 'name', ''))
            ]
            
            # Only modify if some tool calls were filtered out
            if len(valid_tool_calls) != len(message.tool_calls):
                # Create a copy with filtered tool_calls
                if hasattr(message, 'copy'):
                    filtered_message = message.copy()
                    filtered_message.tool_calls = valid_tool_calls
                else:
                    # If no copy method, just use the message as-is
                    filtered_message = message
        
        filtered_messages.append(filtered_message)
    
    return filtered_messages
