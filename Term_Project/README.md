# Term Project: How Meursault Feels

IDS 570: Text as Data, Tea Tafaj

This project studies the concept **"feel"** (*sentir, ressentir, éprouver*) in Camus's *L'Étranger* (1942) and two English translations: Stuart Gilbert (1946) and Sandra Smith (2012). It follows on from the midpoint exploration in `../Data Exploration/Data_Exploration.qmd`.

## Files

- `prepare_texts.py`: loads the three texts, keeps only the narrative, splits them into parts and chapters, and extracts every occurrence of the concept with a ±1-sentence context.
- `term_project.ipynb`: the full analysis.
  1. Extraction and distribution
  2. spaCy NER
  3. Multilingual BERT embeddings, clustering and shift test
  4. Weak labelling and logistic regression
  5. Candidates for close reading
- `style_comparison.ipynb`: companion notebook comparing sentence length by chapter and connectives (cause, contrast, addition) across Camus and the two translations.
- `camus_manual_labels.csv`: hand labels for the 20 French contexts the keyword rules could not label.
- `report.qmd` / `report.html`: the final written report.
- `outputs/`: every table (CSV) and figure (PNG) the notebooks produce.

## Running it

```bash
python3 -m pip install spacy transformers torch scikit-learn pandas matplotlib seaborn ipykernel
python3 -m spacy download en_core_web_sm
python3 -m spacy download fr_core_news_sm
```

Then open `term_project.ipynb` and `style_comparison.ipynb` and choose **Run All**. Render the report with `quarto render report.qmd`. The raw texts are read from `../Data Exploration/Raw texts/`.
