# Web Summarizer

A command-line tool that fetches a web page and summarizes it using Anthropic's Claude API. Built in pure Python with no third-party dependencies beyond the official `anthropic` SDK.

## Features

- **Five summary formats** — tweet, short, paragraph, bullets, or detailed
- **Grounded output** — Claude first extracts key claims from the source, then writes the summary, reducing hallucination
- **Robust fetching** — retries transient network errors with exponential backoff, handles common encoding issues
- **HTML cleaning** — strips scripts, styles, navigation, and other chrome before summarization
- **Production patterns** — typed dataclasses, custom exception hierarchy, structured logging, proper exit codes
- **Testable design** — dependency injection on the API client makes mocking trivial

## Quick start

```bash
# 1. Install the only dependency
pip install anthropic

# 2. Set your API key (get one at https://console.anthropic.com/settings/keys)
export ANTHROPIC_API_KEY="sk-ant-..."

# 3. Run it
python summarizer.py https://en.wikipedia.org/wiki/Kangaroo
```

On Windows (PowerShell):

```powershell
$env:ANTHROPIC_API_KEY = "sk-ant-..."
python summarizer.py https://en.wikipedia.org/wiki/Kangaroo
```

## Usage

```
python summarizer.py <url> [--length FORMAT] [--show-key-points] [--verbose]
```

| Flag | Default | Description |
|------|---------|-------------|
| `url` | — | The URL of the article to summarize (required) |
| `--length` | `paragraph` | Summary format: `tweet`, `short`, `paragraph`, `bullets`, `detailed` |
| `--show-key-points` | off | Also print the grounding key points Claude extracted |
| `--verbose`, `-v` | off | Enable debug logging to stderr |

### Examples

A one-paragraph summary (the default):

```bash
python summarizer.py https://en.wikipedia.org/wiki/Octopus
```

A bullet-point summary with the underlying key points shown:

```bash
python summarizer.py https://example.com/article --length bullets --show-key-points
```

A long, structured summary with debug logs:

```bash
python summarizer.py https://example.com/article --length detailed --verbose
```

## How it works

1. **Fetch** — Downloads the page using `urllib` with a realistic User-Agent. Retries on transient failures with exponential backoff.
2. **Extract** — Parses HTML with the standard library's `HTMLParser`, discarding scripts, styles, and navigation chrome.
3. **Prompt** — Builds a request following Anthropic's [long-context prompting guidance](https://docs.claude.com/en/docs/build-with-claude/prompt-engineering): the article goes at the top of the message, instructions at the bottom, with the source wrapped in XML tags.
4. **Summarize** — Sends the request to Claude with a system prompt that emphasizes faithful, grounded output. Claude first extracts key claims, then writes the summary in the requested format.
5. **Parse** — Extracts the `<summary>` and `<key_points>` sections from Claude's response and renders them for the terminal.

## Configuration

Defaults can be changed at the top of `summarizer.py`:

| Constant | Default | Purpose |
|----------|---------|---------|
| `MODEL` | `claude-opus-4-7` | Which Claude model to call. Use `claude-haiku-4-5` for ~15× lower cost. |
| `MAX_OUTPUT_TOKENS` | `2048` | Cap on summary length |
| `MAX_INPUT_CHARS` | `150_000` | Article truncation threshold |
| `HTTP_TIMEOUT_SECONDS` | `20` | Per-request fetch timeout |
| `HTTP_MAX_RETRIES` | `3` | Network retry attempts |

## Cost

The Anthropic API is pay-per-use and separate from a Claude.ai subscription. Approximate cost per summary on Claude Opus 4.7 (~3,000 input + 200 output tokens) is about **$0.06**. Switch `MODEL` to `claude-haiku-4-5` to bring that down to roughly **$0.004** per summary.

Add credits at <https://console.anthropic.com/settings/billing>.

## Exit codes

| Code | Meaning |
|------|---------|
| `0` | Success |
| `1` | Usage error (missing API key, bad arguments) |
| `2` | Network error (couldn't fetch the URL) |
| `3` | API error (Claude call failed) |

These are stable enough to script against in CI pipelines or shell loops.

## Requirements

- Python 3.10 or later
- An Anthropic API key with available credits

## Limitations

- **JavaScript-rendered pages** — the fetcher only sees server-rendered HTML. Single-page apps that load content client-side will yield empty results. Swap the fetch step for a headless browser ([Playwright](https://playwright.dev/python/)) or a reader API ([Jina Reader](https://jina.ai/reader)) if you need this.
- **Paywalled articles** — the script will detect thin content and report `INSUFFICIENT_CONTENT` rather than hallucinate a summary.
- **Very long articles** — content beyond 150,000 characters is truncated. Most articles fit comfortably; long-form reports may not.

## Roadmap

- [ ] `pytest` test suite with mocked API client
- [ ] `pyproject.toml` packaging
- [ ] Headless-browser fallback for JS-rendered pages
- [ ] Output formats: JSON, Markdown file
- [ ] Batch mode for summarizing multiple URLs

## Contributing

Issues and pull requests welcome. Please run `ruff check` and `mypy` before submitting.

## License

<<<<<<< HEAD
[MIT](LICENSE) © 2026 Your Name
=======
[MIT](LICENSE) © 2026 Aashish Kapoor
>>>>>>> e7a9adbd09c862af2e0a36dd19fd4a024261cf6c
