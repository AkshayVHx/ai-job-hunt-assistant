# AI Job Hunt Assistant

Upload your resume (PDF), paste a job description, and get a match score,
missing skills, tailored bullet points, and a cover letter draft.

## Roadmap
- [x] Week 1: PDF parsing, LLM skill extraction, basic match score
- [ ] Week 2: Embedding-based matching (RAG), tailored bullets, cover letter
- [ ] Week 3: Application tracker, deployment, demo video

## Run locally
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # add your ANTHROPIC_API_KEY
streamlit run app.py
```

## Tests
```bash
pip install pytest && pytest
```

## Structure
```
app.py            Streamlit UI
src/parser.py     PDF -> text
src/llm.py        Claude API calls
src/matcher.py    Match scoring
tests/            Unit tests
```
