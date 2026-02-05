"""JSON parsing utilities for LLM responses."""
import json
import re


def parse_json_response(response_text: str) -> dict:
    try:
        # Strip leading/trailing whitespace
        response_text = response_text.strip()
        # Remove markdown code block markers if present
        if response_text.startswith("```"):
            # Remove opening ``` or ```json
            response_text = response_text.split("```", 1)[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]
            # Remove closing ```
            response_text = response_text.rsplit("```", 1)[0]
        response_text = response_text.strip()
        
        # Try to parse JSON - first attempt without modification
        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            # If that fails, try to fix common control character issues
            # Replace unescaped newlines, tabs, and carriage returns within strings
            # This regex finds strings and escapes control characters within them
            def escape_control_chars(text):
                # Use json.dumps to properly escape a string, then strip the quotes
                return json.dumps(text)[1:-1]
            
            # Try a more aggressive fix: use strict=False which is more lenient
            try:
                return json.loads(response_text, strict=False)
            except json.JSONDecodeError:
                # Last resort: manually escape control characters
                fixed_text = response_text.replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t')
                # But this might double-escape already escaped chars, so be careful
                # Better approach: use a more robust parser
                raise
                
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse JSON response: {e}\nRaw response: {response_text[:500]}...")
