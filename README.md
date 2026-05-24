# Project Sorter

Project Sorter is a lightweight Python CLI that takes a Google Takeout export of your Gemini chat history, asks the Gemini API to group chats into project buckets, and produces a clean local workspace with organized transcript files plus an HTML and Markdown dashboard.

## What it does

- Reads Gemini exports from Google Takeout (`.json`, `.html`, or a folder of exported files)
- Extracts conversation metadata and transcript content
- Sends chat batches to the Gemini API for project categorization
- Creates a canonical local project workspace
- Writes:
  - project folders with copied transcript files
  - `dashboard.html` for browsing results
  - `projects.md` summary document
  - `projects.json` machine-readable output
  - `review_queue.json` for uncategorized or low-confidence chats

## Repository layout

```text
project-sorter/
├── .github/
│   └── workflows/
│       └── ci.yml
├── samples/
│   └── sample_takeout.json
├── src/
│   └── project_sorter/
│       ├── __init__.py
│       ├── cli.py
│       ├── config.py
│       ├── dashboard.py
│       ├── llm.py
│       ├── models.py
│       ├── parser.py
│       ├── prompts.py
│       ├── sorter.py
│       └── writer.py
├── tests/
│   └── test_parser.py
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

## Requirements

- Python 3.11+
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)
- A Gemini Takeout export downloaded from [Google Takeout](https://takeout.google.com/)

## Install

### Option 1: Standard venv (recommended)

```bash
git clone https://github.com/ecoCMF/project-sorter.git
cd project-sorter
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .
```

### Option 2: pip only

```bash
pip install -e .
```

## Configure the Gemini API key

1. Get a free API key at [Google AI Studio](https://aistudio.google.com/app/apikey).

2. Copy the example environment file:

```bash
cp .env.example .env
```

3. Open `.env` and set:

```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-2.5-flash
```

Or export directly in your shell:

```bash
export GEMINI_API_KEY=your_api_key_here
export GEMINI_MODEL=gemini-2.5-flash
```

## Export your Gemini history

1. Go to [Google Takeout](https://takeout.google.com/).
2. Click **Deselect all**.
3. Scroll down and select only **Gemini**.
4. Click **Next step → Create export**.
5. Google will email you a download link (usually within a few minutes).
6. Download and extract the archive on your computer.

Project Sorter can read:
- a single `.json` export file
- a single `.html` export file
- a directory containing exported files

## Usage

### Basic run

```bash
project-sorter sort \
  --input /path/to/takeout-folder \
  --output ./sorted-output
```

### Dry run (no API calls)

Parses and previews chats without calling the Gemini API.

```bash
project-sorter sort \
  --input /path/to/takeout-folder \
  --output ./sorted-output \
  --dry-run
```

### Limit chats during testing

```bash
project-sorter sort \
  --input /path/to/takeout-folder \
  --output ./sorted-output \
  --limit 50
```

### Use a different model

```bash
project-sorter sort \
  --input /path/to/takeout-folder \
  --output ./sorted-output \
  --model gemini-2.5-pro
```

## Output structure

A typical run creates:

```text
sorted-output/
├── dashboard.html
├── projects.md
├── projects.json
├── review_queue.json
├── transcripts/
│   ├── chat-0001.txt
│   ├── chat-0002.txt
│   └── ...
└── projects/
    ├── hiring-pipeline/
    │   ├── README.md
    │   └── chats/
    │       ├── chat-0012.txt
    │       └── chat-0041.txt
    ├── saas-pricing-research/
    │   ├── README.md
    │   └── chats/
    └── uncategorized/
        ├── README.md
        └── chats/
```

Open `dashboard.html` locally in your browser to browse all projects.

## Canonical workflow

1. Export Gemini from Google Takeout.
2. Extract the archive.
3. Set `GEMINI_API_KEY` in `.env`.
4. Run `project-sorter sort --input ... --output ...`.
5. Open `dashboard.html` in your browser.
6. Review `review_queue.json` for low-confidence assignments.
7. Re-run with a `--limit` flag to tune prompts before processing the full archive.

## How categorization works

The tool:

1. Parses chats into normalized records.
2. Builds a compact summary for each conversation.
3. Sends batches of 20 summaries to Gemini with a structured JSON prompt.
4. Receives `project_name`, `slug`, `confidence`, and `reason` for each chat.
5. Writes chats into stable project folders based on the slug.

Chats with `confidence < 0.6` or slug `uncategorized` go into `review_queue.json` for manual review.

## Notes on cost and reliability

- Start with `gemini-2.5-flash` — it is fast and low cost for this workload.
- Use `--limit 20` while tuning your first run.
- The review queue prevents forcing every chat into a wrong project.
- Very large archives (thousands of chats) will take a few minutes due to batching.

## Development

```bash
pip install -e . pytest
pytest
```

Run against the sample file:

```bash
project-sorter sort --input samples/sample_takeout.json --output ./demo-output --dry-run
```
