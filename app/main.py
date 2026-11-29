from dotenv import load_dotenv

load_dotenv()
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from openai import OpenAIError
from pydantic import BaseModel
from app.answer import answer
from app.doc import chunk, read_doc
from app.search import Vectors

from fastapi import FastAPI, HTTPException, UploadFile

app=FastAPI()
store=Vectors()

class Question(BaseModel):
    question:str

@app.get("/api/health")
def health():
    return {"status" :"ok"}

@app.get("/api/documents")
def documents():
    return {"documents" : sorted({c['document'] for c in store.chunks})} 

@app.post("/api/upload")
def upload(files: list[UploadFile]):
    parsed=[]
    for file in files:
        data=file.file.read()
        if not data:
            raise HTTPException(400, f"{file.filename} is empty")
        try: 
            pages=read_doc(data, file.filename)
            print("UPLOAD:", file.filename, "pages:", len(pages))
        except ValueError as e:
            raise HTTPException(400, str(e))
        except Exception as e:
            raise HTTPException(422, f"Couldn't read {file.filename}.")
        if not pages:
            raise HTTPException(422, f"No text found in {file.filename}")
        parsed.append((file.filename, pages))
    try:
         for name, pages in parsed:
            store.remove(name)
            store.add(chunk(pages))
    except OpenAIError:
        raise HTTPException(502,"Embedding request failed.")

    return {"documents" : [{"name": name, "pages": len(pages)} for name, pages in parsed]}

@app.post("/api/ask")
def ask(body: Question):
    question = body.question.strip()
    if not question:
        raise HTTPException(400, "Question is empty.")
    if not store.chunks:
        raise HTTPException(400, "Upload at least one document.")
    try:
        results = store.search(question, top_k=8)
        for r in results:
            print(f"  [{r['score']:.3f}] {r['document']} p{r['page']}: {r['text'][:80]}")
        return answer(question, results)
    except OpenAIError:
        raise HTTPException(502, "Language model request failed.")

@app.delete("/api/documents/{name}")
def delete_document(name: str):
    if not store.remove(name):
        raise HTTPException(404, f"{name} not found.")
    return {"deleted": name}


app.mount("/", StaticFiles(directory=Path(__file__).parent / "frontend", html=True), name="frontend")