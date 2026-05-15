"""
Simple Web Summarizer using the Anthropic SDK.

Run it like this:
    pip install anthropic
    export ANTHROPIC_API_KEY="sk-ant-..."
    python simple_summarizer.py https://example.com/some-article
"""

import sys
import urllib.request
from html.parser import HTMLParser

import anthropic


# ---------- Step 1: Fetch the web page and turn it into plain text ----------


class TextExtractor(HTMLParser):
    """Walks through HTML and collects only the visible text."""

    def __init__(self):
        super().__init__()
        self.parts = []  # pieces of text we want to keep
        self.skip = False  # are we inside a <script> or <style>?

    def handle_starttag(self, tag, attrs):
        # When we enter a script/style block, start ignoring its contents.
        if tag in ("script", "style"):
            self.skip = True

    def handle_endtag(self, tag):
        # When we leave that block, start paying attention again.
        if tag in ("script", "style"):
            self.skip = False

    def handle_data(self, data):
        # This runs for every chunk of text between tags.
        if not self.skip:
            self.parts.append(data)


def fetch_text(url):
    """Download a URL and return its visible text as one big string."""
    # Many sites reject Python's default User-Agent, so we pretend to be a browser.
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"},
    )
    # Open the URL, read the bytes, decode them into a normal string.
    with urllib.request.urlopen(request) as response:
        html = response.read().decode("utf-8", errors="replace")

    # Feed the HTML through our extractor to strip the tags.
    extractor = TextExtractor()
    extractor.feed(html)

    # Join all the text chunks together and clean up extra whitespace.
    text = " ".join(extractor.parts)
    text = " ".join(text.split())  # collapses runs of spaces/newlines into one space

    return text


# ---------- Step 2: Send the text to Claude and ask for a summary ----------


def summarize(text, url):
    """Ask Claude to summarize the given text."""
    # Create an API client. It automatically reads ANTHROPIC_API_KEY from your env.
    client = anthropic.Anthropic()

    # Build the message we'll send. Key prompting idea: put the long
    # document at the TOP and the instructions at the BOTTOM. Anthropic's
    # docs say this can improve quality by up to ~30% on long-context tasks.
    user_message = f"""Here is an article from {url}:

<article>
{text}
</article>

Please write a short summary of the article above in 3-5 sentences.
Only use information that's actually in the article."""

    # This is the actual API call. We give it:
    #   - which model to use
    #   - max_tokens: a ceiling on how long the reply can be
    #   - messages: a list of chat turns; here just one user message
    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=[
            {"role": "user", "content": user_message},
        ],
    )

    # The reply comes back as a list of "content blocks". For a plain text
    # answer there's just one block, and its .text field has the summary.
    return response.content[0].text


# ---------- Step 3: Glue it together with a tiny command-line interface ----


def main():
    # sys.argv is the list of command-line arguments. argv[0] is the script
    # name itself, so the URL the user typed is at argv[1].
    if len(sys.argv) < 2:
        print("Usage: python simple_summarizer.py <url>")
        sys.exit(1)

    url = sys.argv[1]

    print(f"Fetching {url}...")
    text = fetch_text(url)

    # Cap the text so we don't send a huge page and run up a big bill.
    # 50,000 characters is plenty for any normal article.
    if len(text) > 50_000:
        text = text[:50_000]

    print("Asking Claude to summarize...\n")
    summary = summarize(text, url)

    print(summary)


# This `if` block makes the script only run main() when you execute the file
# directly (not when you import it from another file).
if __name__ == "__main__":
    main()
