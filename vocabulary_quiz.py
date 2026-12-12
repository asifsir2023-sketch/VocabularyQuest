# Name: Azmaeen Atiq
# Course: CIS 117
# Final Project: Vocabulary Quest
# Description: It is a command-line application that allows users to learn new vocabulary words in different languages.
# The application generates vocabulary words, example sentences, and quiz questions using the Gemini API.
# It also saves the user's learning sessions in a SQLite database for future reference.

"""Vocabulary Quest - An AI-powered vocabulary learning application."""

from google import genai
import sqlite3
import tkinter as tk
import os 
from getpass import getpass

# Connet to Gemini using the API keu 
api_key = getpass("Enter your Gemini API key: ")
client = genai.Client(api_key=api_key.strip())

def generate_vocabulary(language, topic):
    """Generate 10 vocabulary words based on language and topic."""

    prompt = f"""
    Generate 10 vocabulary words in {language}
    related to the topic {topic}.

    Return each word on a separate line in this format:
    word|translation|sentence|sentence_translation

    Do not include numbering or extra text.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    vocabulary = []

    for line in response.text.strip().splitlines():
        parts = line.split("|")

        if len(parts) == 4:
            vocabulary.append({
                "word": parts[0].strip(),
                "translation": parts[1].strip(),
                "sentence": parts[2].strip(),
                "sentence_translation": parts[3].strip()
            })

    return vocabulary
def generate_quiz(vocabulary):
    """Generate 5 quiz questions based on the vocabulary."""

    prompt = f"""
    Using the following vocabulary:
    {vocabulary}

    Generate 5 vocabulary quiz questions.
    Each question should have a correct answer.

    Return each question on a separate line
    in this format:
    question|answer

    Do not include numbering, headings or extra text.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    quiz = []

    for line in response.text.strip().splitlines():
        parts = line.split("|")

        if len(parts) == 2:
            quiz.append({
                "question": parts[0].strip(),
                "answer": parts[1].strip()
            })

    return quiz

def create_database():
    """Create a database to store learning sessions."""

    conn = sqlite3.connect("vocabulary.db")
    cursor = conn.cursor()

    cursor.execute(""" CREATE TABLE IF NOT EXISTS sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        language TEXT,
        topic TEXT,
        vocabulary TEXT,
        score INTEGER,
        total_questions INTEGER)""")
    conn.commit()
    conn.close()
def save_session(language, topic, vocabulary, score, total_questions):
    """Save the learning session in the database."""

    conn = sqlite3.connect("vocabulary.db")
    cursor = conn.cursor()
    vocabulary_text = []

    for item in vocabulary:
        vocabulary_text.append("|".join([
            item["word"],
            item["translation"],
            item["sentence"],
            item["sentence_translation"]
        ]))

    vocabulary_text = "\n".join(vocabulary_text)
    cursor.execute("""
        INSERT INTO sessions
        (language, topic, vocabulary, score, total_questions)
        VALUES (?, ?, ?, ?, ?)
    """, (language, topic, vocabulary_text, score, total_questions))

    conn.commit()
    conn.close()
def load_sessions():
    """Retrieve saved learning sessions from the database."""

    conn = sqlite3.connect("vocabulary.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM sessions")
    sessions = cursor.fetchall()

    conn.close()

    return sessions
def get_saved_vocabulary(vocabulary):
    """Convert saved vocabulary into a Python list."""
    words = []

    for line in vocabulary.splitlines():
        parts = line.split("|")

        if len(parts) == 4:
            words.append({
                "word": parts[0],
                "translation": parts[1],
                "sentence": parts[2],
                "sentence_translation": parts[3]
            })

    return words
if __name__ == "__main__":
    create_database()
    saved_sessions = load_sessions()

    for session in saved_sessions:
        print(session[1], session[2],session[4], "/", session[5])

    language = input("Enter a language: ")
    topic = input("Enter a topic: ")

    vocabulary = generate_vocabulary(language, topic)

    for item in vocabulary:
        print(item)

    print("total words:", len(vocabulary))
    quiz = generate_quiz(vocabulary)

    print("\nQuiz Questions:")

    score = 0

    for question in quiz:
        print(question["question"])

        user_answer = input("Your answer: ")

        if user_answer.strip().lower() == question["answer"].strip().lower():
            print("Correct!")
            score += 1
        else:
            print("Incorrect!")
            print("Correct answer:", question["answer"])

    print("Your final score:", score, "/", len(quiz))
    save_session(language, topic, vocabulary, score, len(quiz))
    print("Session saved successfully!")