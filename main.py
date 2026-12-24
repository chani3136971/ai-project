import os
import json
from fastapi import FastAPI
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
app = FastAPI()
client = OpenAI(api_key=os.getenv("SECRET_API_KEY"))

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.post("/ask")
def ask(question: str):
    response = client.responses.create(
        model="gpt-6-luna",
        instructions="You are a programming tutor. Answer the student's questions clearly, explain the concepts behind the answer, and include short code examples when helpful. answer in hebrew",
        input=question,
            
            )
    return {"answer": response.output_text} 
question_from_ai = ""
@app.post("/question")
def ask_question(subject: str):
    global question_from_ai
    response = client.responses.create(
        model="gpt-6-luna",
        instructions="You are a programming tutor. The user will give you a programming subject. Write one clear, focused question about that subject to test the student's understanding. Return only the question, without the answer. answer in hebrew",
        input=subject,
            
    )
    question_from_ai = response.output_text
    return {"question": question_from_ai}

@app.post("/evaluate")
def evaluate(answer: str):
    if not question_from_ai:
        return {"error": "No question yet. Call /question first."}

    response = client.responses.create(
        model="gpt-6-luna",
        instructions=(
            "You are a programming tutor grading a student's answer. "
            "You will receive a question and the student's answer. "
            "Grade the answer from 0 to 100 based on correctness and completeness. "
            "Respond only with JSON in this exact format: "
            '{"score": <number 0-100>, "feedback": "<short explanation>", "correct_answer": "<the correct answer>"} '
            "Keep the JSON keys in English exactly as shown. "
            "Write the values of feedback and correct_answer in Hebrew."
        ),
        input=f"Question: {question_from_ai}\n\nStudent's answer: {answer}\n\nReturn your evaluation as JSON.",        text={"format": {"type": "json_object"}},
    )
    result = json.loads(response.output_text)
    score = int(result["score"])

    reply = {"score": score, "feedback": result["feedback"]}
    if score < 80:
        reply["correct_answer"] = result["correct_answer"]
    return reply