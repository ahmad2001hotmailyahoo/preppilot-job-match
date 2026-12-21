# preppilot-job-match

Compare your CV with a job description and see which skills you have, which to work on, and what to do next.

![PrepPilot analysis](docs/screenshot.png)

## Features

- Chat-style interface with saved history
- CV input by PDF upload or typed text
- Choice of OpenAI or Gemini
- Matched skills, missing skills and short advice
- Light and dark mode

## How it works

1. LangChain splits the CV into overlapping chunks.
2. The selected model extracts skills from each chunk.
3. The model compares the combined skills with the job description.
4. The result is saved in SQLite.

Each job description is analysed on its own. Earlier chats are not sent to the model.

## Tech stack

Python, Streamlit, LangChain, Pydantic, pypdf, SQLite

## Setup

```bash
git clone <your-repository-url>
cd preppilot
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file with the key for the provider you use:

```
OPENAI_API_KEY=your-openai-key
GOOGLE_API_KEY=your-gemini-key
```

Run the app:

```bash
streamlit run app.py
```

## Project structure

| File                       | Purpose               |
| -------------------------- | --------------------- |
| `app.py`                 | User interface        |
| `ai_analysis.py`         | Chunking and AI calls |
| `db.py`                  | Chat storage          |
| `.streamlit/config.toml` | Theme settings        |

## Privacy and limitations

- Your CV text and the job description are sent to the selected AI provider. Remove personal details first.
- Job descriptions and results are stored locally in `chats.db`.
- Scanned (image-only) PDFs are not supported.
- AI results can be wrong, so check them yourself.
- Built for local, single-user use.
