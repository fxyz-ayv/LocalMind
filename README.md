# LocalMind

Search your Markdown and text files with local TF-IDF ranking. Optionally generate a grounded answer using an installed Ollama model.

## Run

Requires Python 3.10+. No Python dependencies.

```bash
python localmind.py ./examples "How does an orbit work?"
python localmind.py ./examples "How does an orbit work?" --model llama3.2
```

The second command requires Ollama running locally and the named model installed. Search works without Ollama. Documents are read locally on each run.

## Test

```bash
python -m unittest discover -v
```

Supported extensions are `.txt`, `.md`, and `.rst`. Search uses lexical matching, so synonyms may be missed. Model answers can be inaccurate; inspect the displayed excerpts.
