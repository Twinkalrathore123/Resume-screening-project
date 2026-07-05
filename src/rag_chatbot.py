"""
Module 4 + Module 5: LLMs, Prompt Engineering, and RAG
---------------------------------------------------------
A retrieval-augmented HR chatbot.

Instead of letting the LLM answer purely from its own training data, this
chatbot retrieves relevant chunks from your company's HR policy docs and
grounds its answer in them -- so answers reflect YOUR policies, not
generic guesses.

Retrieval here uses Mistral embeddings + numpy cosine similarity, which
avoids extra native dependencies (like FAISS) that can be fiddly to install
on some Windows setups.
"""

import os
import glob
import numpy as np
from langchain_mistralai import MistralAIEmbeddings, ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from sklearn.metrics.pairwise import cosine_similarity

KB_DIR = os.path.join(os.path.dirname(__file__), "..", "knowledge_base")


def load_documents():
    """Load and chunk every .txt file in the knowledge_base folder (split on blank lines)."""
    docs = []
    for path in glob.glob(os.path.join(KB_DIR, "*.txt")):
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        chunks = [c.strip() for c in text.split("\n\n") if c.strip()]
        for chunk in chunks:
            docs.append({"source": os.path.basename(path), "text": chunk})
    return docs


class RAGChatbot:
    def __init__(self):
        self.embeddings = MistralAIEmbeddings(model="mistral-embed")
        self.chat_model = ChatMistralAI(model="mistral-small-latest")
        self.documents = load_documents()
        self._build_index()

        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """
You are an HR assistant chatbot for the recruitment team.
Use the retrieved context below to answer the question as accurately as possible.
If the context doesn't contain the answer, say you don't have that information
rather than guessing.

Context:
{context}

Candidate info (if provided):
{candidate_context}
"""),
            ("human", "{question}"),
        ])

    def _build_index(self):
        texts = [d["text"] for d in self.documents]
        if texts:
            vectors = self.embeddings.embed_documents(texts)
            self.doc_vectors = np.array(vectors)
        else:
            self.doc_vectors = np.zeros((0, 1))

    def retrieve(self, query: str, top_k: int = 3):
        if len(self.documents) == 0:
            return []
        query_vec = np.array(self.embeddings.embed_query(query)).reshape(1, -1)
        sims = cosine_similarity(query_vec, self.doc_vectors)[0]
        top_idx = sims.argsort()[::-1][:top_k]
        return [self.documents[i]["text"] for i in top_idx]

    def chat(self, question: str, candidate_context: str = "") -> str:
        retrieved = self.retrieve(question)
        context = "\n\n".join(retrieved) if retrieved else "No relevant context found."

        final_prompt = self.prompt.invoke({
            "context": context,
            "candidate_context": candidate_context or "None provided.",
            "question": question,
        })
        response = self.chat_model.invoke(final_prompt)
        return response.content
