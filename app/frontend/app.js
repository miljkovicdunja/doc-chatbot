const uploadForm = document.getElementById("upload-form");
const filesInput = document.getElementById("files");
const uploadStatus = document.getElementById("upload-status");
const documentList = document.getElementById("documents");
const askForm = document.getElementById("ask-form");
const questionInput = document.getElementById("question");
const askStatus = document.getElementById("ask-status");
const answerBox = document.getElementById("answer");
const answerText = document.getElementById("answer-text");
const citationList = document.getElementById("citations");

async function request(url, options) {
  const response = await fetch(url, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || "Something went wrong.");
  }
  return data;
}

function setStatus(element, message, isError = false) {
  element.textContent = message;
  element.classList.toggle("error", isError);
}

async function loadDocuments() {
  const data = await request("/api/documents");
  documentList.replaceChildren(
    ...data.documents.map((name) => {
      const item = document.createElement("li");
      const label = document.createElement("span");
      label.textContent = name;
      const button = document.createElement("button");
      button.type = "button";
      button.className = "remove";
      button.textContent = "Remove";
      button.addEventListener("click", () => removeDocument(name));
      item.append(label, button);
      return item;
    })
  );
}

async function removeDocument(name) {
  try {
    await request(`/api/documents/${encodeURIComponent(name)}`, { method: "DELETE" });
    setStatus(uploadStatus, `${name} removed.`);
    await loadDocuments();
  } catch (error) {
    setStatus(uploadStatus, error.message, true);
  }
}


uploadForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData();
  for (const file of filesInput.files) {
    formData.append("files", file);
  }
  const button = uploadForm.querySelector("button");
  button.disabled = true;
  setStatus(uploadStatus, "Uploading and indexing...");
  try {
    await request("/api/upload", { method: "POST", body: formData });
    setStatus(uploadStatus, "Documents uploaded.");
    uploadForm.reset();
    await loadDocuments();
  } catch (error) {
    setStatus(uploadStatus, error.message, true);
  } finally {
    button.disabled = false;
  }
});

askForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = askForm.querySelector("button");
  button.disabled = true;
  answerBox.hidden = true;
  setStatus(askStatus, "Searching the documents...");
  try {
    const result = await request("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: questionInput.value }),
    });
    answerText.textContent = result.answer;
    citationList.replaceChildren(
      ...result.citations.map((c) => {
        const item = document.createElement("li");
        const source = document.createElement("strong");
        source.textContent = `${c.document}, page ${c.page}`;
        const quote = document.createElement("blockquote");
        quote.textContent = c.quote;
        item.append(source, quote);
        return item;
      })
    );
    answerBox.hidden = false;
    setStatus(askStatus, "");
  } catch (error) {
    setStatus(askStatus, error.message, true);
  } finally {
    button.disabled = false;
  }
});

loadDocuments().catch(() => {});