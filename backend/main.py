from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from groq import Groq
from dotenv import load_dotenv
import os
import ast
import re

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CodeRequest(BaseModel):
    code: str
    language: str


def check_syntax(code):
    try:
        ast.parse(code)
        return None
    except SyntaxError as e:
        return str(e)


def detect_complexity(code):
    """
    Simple deterministic complexity detection.
    Prevents AI hallucinating O(1).
    """

    if re.search(r"\bfor\b|\bwhile\b", code):
        return "O(n)"

    if re.search(r"\brecursion\b", code):
        return "O(n)"

    return "O(1)"


def ai_review(code):

    prompt = f"""
You are a senior software engineer performing a code review.

Analyze the code carefully. and give accurate scoring based on the user input code. Do not hallucinate or make up issues that are not present in the code. Be honest and critical in your review, but also constructive. Provide specific feedback on how to improve the code.

Return ONLY valid JSON:

{{
"overall_score": number,
"readability": number,
"performance": number,
"security": number,
"maintainability": number,
"issues":[
{{"type":"Syntax","message":"..."}},
{{"type":"Performance","message":"..."}}
],
"optimized_code":"...",
"optimization_explanation":"...",
"expected_output":"..."
}}

Code:
{code}
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
    )

    return response.choices[0].message.content


@app.post("/api/review")
def review_code(data: CodeRequest):

    code = data.code

    syntax_error = check_syntax(code)

    complexity = detect_complexity(code)

    ai_result = ai_review(code)

    return {
        "syntax_error": syntax_error,
        "time_complexity": complexity,
        "space_complexity": "O(1)",
        "ai_review": ai_result
    }