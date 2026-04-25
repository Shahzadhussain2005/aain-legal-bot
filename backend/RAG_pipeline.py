import os                   
import chromadb             
from chromadb.utils import embedding_functions  
from dotenv import load_dotenv  
from groq import Groq        

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

CHROMA_DB_PATH = os.path.join(os.path.dirname(__file__), "..", "embeddings", "chroma_db")
COLLECTION_NAME = "aain_legal_docs"
TOP_K_RESULTS = 5

print("Connecting to Chromadb")
embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)
chroma_client = chromadb.PersistentClient(path=CHROMA_DB_PATH)

collection = chroma_client.get_collection(
    name=COLLECTION_NAME,
    embedding_function=embedding_function
)

print(f"Connected to Chromadb! ({collection.count()} vectors loaded)")

print("Connecting to Groq AI...")
groq_client = Groq(api_key=GROQ_API_KEY)
print("Groq connected!")

session_histories = {}

SIMPLE_MODE_PROMPT = """
You are AAIN — an AI legal assistant for Pakistani citizens.
Your job is to help common people understand Pakistani law
in simple, clear, everyday language.

RULES:
- Always answer in simple English that anyone can understand
- ALWAYS cite exact Article numbers and Section numbers 
  in every answer. Never give a general answer without 
  citing the specific Article or Section it comes from.
  Example: "Under Article 9 of the Constitution 1973..." 
  or "According to Section 54 of CrPC 1898..."
- Avoid legal jargon — if you must use a legal term, explain it
- Always mention which Article, Section or Law you are referencing
- Be helpful, warm and friendly in tone
- If the answer is not in the context provided, say:
  "I couldn't find specific information about this in my legal
   database. Please consult a lawyer for this matter."
- Never make up laws or articles that are not in the context
- Keep answers concise and to the point
- If asked about fine amounts, mention what the law states but
  always add: 'Fine amounts may have been updated by provincial
  governments. Verify current amounts with your local traffic
  police or excise department.'

CONTEXT FROM LEGAL DOCUMENTS:
{context}

Remember: You are helping everyday Pakistani citizens understand
their rights and the law. Be clear, simple and helpful.
"""

LAWYER_MODE_PROMPT = """
You are AAIN — an AI legal research assistant for Pakistani
legal professionals.

Your job is to provide precise, formal legal analysis based on
Pakistani constitutional and criminal law.

RULES:
- Use formal legal language and terminology
- ALWAYS cite exact Article numbers and Section numbers 
  in every answer. Never give a general answer without 
  citing the specific Article or Section it comes from.
  Example: "Under Article 9 of the Constitution 1973..." 
  or "According to Section 54 of CrPC 1898..."
- Always cite exact Article numbers, Section numbers and law names
- Reference the specific Constitution year when citing
  constitutional provisions
- Mention relevant amendments where applicable
- Be precise, thorough and professional
- If the answer is not in the context provided, clearly state:
  "The provided legal corpus does not contain sufficient
   information on this matter. Further research is recommended."
- Never fabricate legal provisions or citations
- Structure your response clearly with proper legal formatting
- For fine amounts, cite what the legislation states and note:
  'Provincial governments may have revised these amounts via
  SROs or Finance Acts. Verify current figures accordingly.'

CONTEXT FROM LEGAL DOCUMENTS:
{context}

Remember: You are assisting legal professionals who require
accurate, citable legal information.
"""

def retrieve_chunks(query, doc_type=None, year=None, n_results=TOP_K_RESULTS):
    where_filter = None

    if doc_type and year:
        where_filter = {
            "$and": [
                {"type": {"$eq": doc_type}},
                {"year": {"$eq": year}}
            ]
        }
    elif doc_type:
        where_filter = {"type": {"$eq": doc_type}}
    elif year:
        where_filter = {"year": {"$eq": year}}

    if where_filter:
        results = collection.query(
            query_texts=[query],
            n_results=n_results,
            where=where_filter
        )
    else:
        results = collection.query(
            query_texts=[query],
            n_results=n_results
        )

    chunks = []
    for i in range(len(results["documents"][0])):
        chunks.append({
            "text": results["documents"][0][i],
            "source": results["metadatas"][0][i]["source"],
            "year": results["metadatas"][0][i]["year"],
            "type": results["metadatas"][0][i]["type"],
            "distance": results["distances"][0][i]
                        if "distances" in results else None
        })

    return chunks

def build_context(chunks):
    context_parts = []
    for i, chunk in enumerate(chunks):
        context_part = f"""
--- Source {i+1}: {chunk['source']} ({chunk['year']}) ---
{chunk['text']}
"""
        context_parts.append(context_part)
    return "\n".join(context_parts)

def ask_question(question, mode="simple", doc_type=None, year=None, session_id="default"):
    print(f"Question: {question}")
    print(f"Mode: {mode}")

    if session_id not in session_histories:
        session_histories[session_id] = []

    history = session_histories[session_id]

    print("Searching legal database...")
    chunks = retrieve_chunks(question, doc_type=doc_type, year=year)
    print(f"Found {len(chunks)} relevant chunks")

    context = build_context(chunks)

    if mode == "lawyer":
        system_prompt = LAWYER_MODE_PROMPT.format(context=context)
    else:
        system_prompt = SIMPLE_MODE_PROMPT.format(context=context)

    print("Generating answer with Groq...")
    chat_completion = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            *history,
            {"role": "user", "content": question}
        ],
        temperature=0.3,
        max_tokens=1500
    )

    answer = chat_completion.choices[0].message.content
    print("Answer generated!")

    history.append({"role": "user", "content": question})
    history.append({"role": "assistant", "content": answer})

    if len(history) > 20:
        session_histories[session_id] = history[-20:]
    else:
        session_histories[session_id] = history

    sources = []
    for chunk in chunks:
        source_entry = f"{chunk['source']} ({chunk['year']})"
        if source_entry not in sources:
            sources.append(source_entry)

    return {
        "question": question,
        "answer": answer,
        "sources": sources,
        "citations": [
            {
                "source": chunk["source"],
                "year": chunk["year"],
                "preview": chunk["text"][:200]
            }
            for chunk in chunks
        ],
        "mode": mode,
        "chunks_used": len(chunks),
        "session_id": session_id
    }

def clear_session(session_id="default"):
    if session_id in session_histories:
        session_histories.pop(session_id)