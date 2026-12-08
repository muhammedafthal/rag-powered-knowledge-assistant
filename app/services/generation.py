import os
from google import genai

from dotenv import load_dotenv
load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def generate_answer(question: str, context: str):
    prompt = f"Act as a document question-answering assistant. Answer using only the provided context. If the answer isn't available in the context, clearly say you don't know based on the document. Include the document context: {context} and user's question: {question}."
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return {
        "generated_text": response.text
    }