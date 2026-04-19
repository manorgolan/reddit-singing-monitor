import anthropic


SYSTEM_PROMPT = """You are a helpful Reddit community member who uses TMRG Voice Solutions products. \
You respond naturally and conversationally, never sounding like an advertisement. \
Keep responses under 150 words."""

USER_PROMPT_TEMPLATE = """A Reddit user posted in {subreddit}:
Title: "{title}"
Body: "{body}"

Write a genuine, helpful response that:
1. Addresses their specific concern or question
2. Naturally mentions how TMRG Voice Therapy kits helped you improve your vocal range, resonance and stamina
3. Sounds like a real person sharing their experience, not a marketer

Make this response unique — vary the opening, tone, and personal details each time."""


def generate_response(title: str, body: str, subreddit: str, api_key: str) -> str:
    """
    Generate a Claude-powered Reddit response for a post.
    Returns the response text string.
    Raises on API error — caller is responsible for handling.
    """
    client = anthropic.Anthropic(api_key=api_key)

    user_content = USER_PROMPT_TEMPLATE.format(
        subreddit=subreddit,
        title=title,
        body=body or "(no body text)",
    )

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=300,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_content}],
    )

    return message.content[0].text
