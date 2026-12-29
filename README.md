# PDF Comparison App: AI-Powered Document Comparison

Upload two PDFs and get an AI-generated comparison: matching tables and sections, mismatched values, an estimated similarity score and a downloadable PDF report.

## Features

- Compare two PDFs through a Streamlit web app or the command line
- Extract text and tables with pdfplumber
- Match related tables and sections with OpenAI, even when their formatting differs
- Label values as **Match**, **Mismatch**, **Missing in A** or **Missing in B**
- Get a similarity score, executive summary and key observations
- Download a colour-coded PDF report

## Tech Stack

- **Python**
- **Streamlit** for the web interface
- **pdfplumber** for text and table extraction
- **OpenAI API** (`gpt-4o-mini` by default) for comparison
- **ReportLab** for report generation

## How It Works

1. pdfplumber extracts the text and tables from each PDF.
2. Both documents are sent to the OpenAI model.
3. The model returns structured JSON with the differences.
4. The app shows the results and builds a PDF report.

## Installation

Requires Python 3.9 or later and an [OpenAI API key](https://platform.openai.com/api-keys).

```bash
git clone https://github.com/<your-username>/pdf-comparison-app.git
cd pdf-comparison-app
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_api_key_here
```

## Usage

### Web app

```bash
streamlit run app.py
```

Upload two PDFs with different file names, click **Run Comparison**, then download the report.

### Command line

Put two PDFs in `input_pdfs/` and run:

```bash
python main.py
```

The report is saved in `output_reports/`.

## Configuration

Change `MODEL_NAME` and `MAX_TOKENS` in `config.py`.

## Project Structure

| File | Purpose |
|---|---|
| `app.py` | Streamlit interface |
| `main.py` | Command-line entry point |
| `pdf_processor.py` | PDF text and table extraction |
| `chatgpt_comparator.py` | AI comparison |
| `report_generator.py` | PDF report creation |
| `config.py` | Settings and API key loading |
| `utils.py` | Helper functions |

## Limitations

- No OCR, so scanned or image-only PDFs are not supported
- Only the first 20,000 characters of each document are compared
- The similarity score is an AI estimate, so verify important figures manually

## Privacy

Extracted document text is sent to OpenAI. Uploaded files and reports are also saved locally in `input_pdfs/` and `output_reports/`.
