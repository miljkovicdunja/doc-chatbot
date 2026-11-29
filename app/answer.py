import json
import re

from openai import OpenAI

chat_model="gpt-4o-mini"
not_found="I couldn't find the answer in the uploaded documents."

client=OpenAI()

system_prompt="""You answer questions using only the provided sources.
Rules:
-Use only information from the sources.Never use outside knowledge.
-If you can't find the answer set "found" to false and return no citations.
-Support answers with citations. Each citation should provide page number and quote.
-A quote must be copied word for word from that source, one or two sentences long.
- Write the answer in the language of the question, even if the sources are in a different language.
- Quotes must stay in the original language of the source, exactly as written. Never translate quotes.
- First set "question_language" to the language the question is written in.
- Copy quotes exactly, without adding or changing punctuation. Text from tables may have no period at the end."""

Schema={
    "type": "object",
    "properties": { 
        "question_language": {"type": "string"},
        "found": {"type": "boolean"},
        "answer": {"type": "string"},
        "citations": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "source": {"type": "integer"},
                    "quote": {"type": "string"}
                },
                "required": ["source", "quote"],
                "additionalProperties": False
            }
        }
    },
    "required": ["question_language", "found", "answer", "citations"],
    "additionalProperties": False
}

def normalize(text: str) ->str:
    text = text.translate(str.maketrans({
        "“": '"', "”": '"', "„": '"', "‘": "'", "’": "'",
        "–": "-", "—": "-",
    }))
    return re.sub(r"\s+", " ", text).strip().casefold()
def find_source(quote: str, chunks: list[dict], hint: int) -> int | None:
    target = normalize(quote).strip(" .,;:!?\"'")
    if not target:
        return None
    order = [hint] + [i for i in range(len(chunks)) if i != hint]
    for i in order:
        if 0 <= i < len(chunks) and target in normalize(chunks[i]["text"]):
            return i
    return None

def answer(question: str, chunks: list[dict]) ->dict:
    if not chunks:
        return {"found": False, "answer": not_found, "citations": []}

    sources="\n".join(
        f"[{i}] ({c['document']}, page {c['page']})\n{c['text']}"
        for i, c in enumerate(chunks, start=1)
    )

    response=client.chat.completions.create(
        model=chat_model,
        temperature=0,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Sources: {sources}\nQuestion:\n{question}"}
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {"name": "answer", "strict": True, "schema": Schema},
        },
    )
    result=json.loads(response.choices[0].message.content)
    print("RAW:", result)
    citation = []
    for c in result["citations"]:
        index = find_source(c["quote"], chunks, c["source"] - 1)
        if index is not None:
            citation.append({
                "document": chunks[index]["document"],
                "page": chunks[index]["page"],
                "quote": c["quote"],
            })
    if not result["found"] or not citation:
        return {"found": False, "answer": not_found, "citations": []}
    return {"found": True, "answer": result["answer"], "citations": citation}