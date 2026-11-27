from dataclasses import dataclass
from typing_extensions import TypedDict


@dataclass(frozen=True)
class TextStats:
    line_count: int
    char_count: int
    non_space_char_count: int



def analyze_text(text: str) -> TextStats:
    if not isinstance(text, str):
        raise ValueError("text must be a string")   
    
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("text must not be empty")
    
    return TextStats(
        line_count=len(cleaned.splitlines()),
        char_count=len(cleaned),
        non_space_char_count=sum(not char.isspace() for char in cleaned),
    )

class Message(TypedDict):
    role: str
    content: str

def clamp_history(messages: list[Message], limit: int) -> list[Message]:
    if limit < 1:
        raise ValueError("limit must be positive")
    return messages[-limit:]

if __name__ == "__main__":
    sample = "Python is useful.\nIt is widely used in AI applications."
    print(analyze_text(sample))