import numpy as np
from openai import OpenAI

EMBEDDING_MODEL="text-embedding-3-small"

client=OpenAI()

# Normalizing matrix to set vectors to same length so they are compared only by meaning
def embed(texts: list[str]) ->np.ndarray:
    vectors=[]
    for start in range(0,len(texts),100):
        response=client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=texts[start:start+100]
        )
        vectors.extend([e.embedding for e in response.data])
    matrix = np.array(vectors)
    return matrix / np.linalg.norm(matrix, axis=1, keepdims=True)

class Vectors:
    def __init__(self):
        self.chunks=[]
        self.vectors=None

    def add(self, chunks: list[dict]):
        if not chunks:
            return
        new=embed([c["text"] for c in chunks])
        self.chunks.extend(chunks)
        if self.vectors is None:
            self.vectors=new
        else: 
            self.vectors = np.vstack([self.vectors, new])

    def search(self, question: str, top_k: int=8) -> list[dict]:
        if not self.chunks:
            return []
        query=embed([question])[0]
        scores=self.vectors @ query
        best= np.argsort(scores)[::-1][:top_k]
        return [{**self.chunks[i], "score": float(scores[i])} for i in best]
    
    def remove(self, document: str) -> bool:
        keep = [i for i, c in enumerate(self.chunks) if c["document"] != document]
        if len(keep) == len(self.chunks):
            return False
        self.chunks = [self.chunks[i] for i in keep]
        self.vectors = self.vectors[keep] if keep else None
        return True