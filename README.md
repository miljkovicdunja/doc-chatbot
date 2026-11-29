# Doc-chatbot

Application that allows users to upload their own documents and ask questions. The chatbot only answers questions whose answers can be found in the documents. Also, the chatbot gives citations from documents (document, page number and text) to prove the answer. Supported formats are DOCX and PDF.

## Features

- upload multiple documents at once
- delete uploaded documents
- ask questions in a different language and get an answer in the same language
- when there is no answer, chatbot gives relevant message
- gives a citation from the document to prove the answer

## Requirements 

- Python 3.10+ 
- LibreOffice (https://www.libreoffice.org/)
- OpenAI API key

## Setup and running

### Clone the repository 
```
git clone <repository-url>
cd <project-folder>
```
### Create and activate a virtual environment
**Windows:**
```
python -m venv venv
venv\Scripts\activate
```
 **macOS / Linux:**
 ```
python3 -m venv venv
source venv/bin/activate
```
### Install dependencies
```
pip install -r requirements.txt
```
### Environment configuration
* Windows
```
copy .env.example .env
```

* macOS / Linux
```
cp .env.example .env
```

Open the .env file and fill in the required variables: 
* OPENAI_API_KEY
* SOFFICE_PATH – Path to the LibreOffice executable (e.g., `C:\Program Files\LibreOffice\program\soffice.exe` on Windows or `/usr/bin/soffice` on Linux or `/Applications/LibreOffice.app/Contents/MacOS/soffice` on macOS )
### Run the server
```
uvicorn app.main:app
```
### Open in browser
http://localhost:8000


## How it works

### Reading documents 
The user uploads documents (PDF or DOCX). PDF is read page by page using PyMuPDF and DOCX is converted into PDF using LibreOffice because DOCX doesn't store page numbers.
### Chunks
Text is split into chunks of 150 words with an overlap of 50 words.
### Embeddings
Chunks are sent to OpenAI, which returns vectors that represent text meaning. Vectors are stored in memory.
### Searching
When the user asks a question, the question is converted into a vector and compared with the chunk vectors and the 8 most similar chunks are selected.
### Answer
The chat model receives the question and 8 matches, model is returning JSON answer following a defined schema and the answer if it's found.
### Verification
Code verifies if there is actually that citation in the retrieved chunks and returns the answer to the user.

## Design decisions

### DOCX files and LibreOffice
Problem: The DOCX files don't store page numbers and citations must contain page numbers. 
Solution: LibreOffice converts DOCX document into PDF which is then read like any other PDF.

### Programmatic Citation Verification
Problem: Model can hallucinate a quote that doesn't exist in the document or paraphrase it.
Solution: Code verifies the quote exists.

### Punctuation and quotation marks in citation
Problem:  While building and testing the system, I noticed that text extracted from tables often contains some punctuation. 
Solution: Quotation marks, dashes and whitespaces are normalized, while leading and trailing punctuation is ignored.

### Response language
Problem: When asked a question in English using Serbian documents, model responded in Serbian.
Solution: The model is required to output the language of the question before generating the answer.

### Simple frontend
Decision: Plain HTML, CSS and JavaScript with no frameworks, served directly by FastAPI.
Why: The focus of the task is answer and citation accuracy, not visual design.

## Limitations

* **No persistent storage:** Uploaded documents are lost when server restarts.
* **Stateless conversation:** No multi-turn chat history.
* **Font encoding issues:** Certain special characters may split incorrectly with some PDF fonts.
* **Page numbering differences:** Page breaks generated via LibreOffice may differ from Microsoft Word.