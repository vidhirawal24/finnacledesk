"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Match E or e followed by 3-4 digits as whole words
    pattern = r'\b[Ee]\d{3,4}\b'
    found_ids = re.findall(pattern, text)
    
    # Check if any found ID differs from asker's ID (case-insensitive)
    asker_upper = asker_id.upper()
    for found_id in found_ids:
        if found_id.upper() != asker_upper:
            return {
                "title": "Access Denied",
                "reason": "You can only view your own expense claims and information."
            }
    
    # No different ID found - allow the message through
    return None
