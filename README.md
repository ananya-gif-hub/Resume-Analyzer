# Resume Analyzer

A portfolio project that compares resume text with a job description and highlights skill overlap. The original Hugging Face model-based prototype is preserved for local experimentation. The public Streamlit demo uses lightweight TF-IDF and rule-based analysis instead of running the two large neural models.

## Live demo

Deployment pending; a link will be added after testing.

## Public demo features

- Start with a fictional sample resume and job description.
- Optionally paste redacted text or upload a redacted text-based PDF (2 MB, six pages maximum).
- Compare text using TF-IDF cosine similarity and calculate recognized skill coverage.
- See matching and missing keywords, plus transparent rule-based self-review suggestions.

Text similarity and recognized-skill coverage are educational metrics, not ATS readiness, candidate rankings, recruiting recommendations, or hiring predictions. The supported skill vocabulary is limited. Use only fictional or redacted content; the hosting service receives any text or uploaded PDF. The demo does not intentionally persist inputs or send them to an external model.

## Deployment tools

| Tool | Role |
| --- | --- |
| GitHub | Source code hosting and version control |
| Streamlit Community Cloud | Public app hosting and deployment |
| Streamlit | Interactive Python UI |
| pdfplumber | Text extraction from PDF |
| scikit-learn | TF-IDF text similarity |
| pip / requirements.txt | Dependency installation |

## Run the public demo locally

```sh
pip install -r requirements.txt
streamlit run app3.py
```

To run the logic and PDF tests, install ReportLab (`pip install reportlab`) and run `python -m unittest test_demo_utils`.

## Original local AI prototype

`app3_local_ai.py` and `utils.py` preserve the original SentenceTransformers MiniLM and GPT-2 experiment. The original frozen dependencies are stored in `requirements-local-ai.txt`. Use a separate compatible Python environment and run `streamlit run app3_local_ai.py`. It downloads model weights and may require significant memory; its runtime was not retested. GPT-2 is not instruction-tuned and its suggestions may be inaccurate. Neither model is deployed in the public demo.

## Deploy

In Streamlit Community Cloud choose this repository, branch `main`, and main file `app3.py`. No secrets or database are needed.
