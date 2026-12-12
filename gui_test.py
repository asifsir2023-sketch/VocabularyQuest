# Name: Azmaeen Atiq
# Course: CIS 117
# Final Project: Vocabulary Quest
# Description: This is a GUI application that allows users to learn new vocabulary words in different languages.
# The application generates vocabulary words, example sentences, and quiz questions using the Gemini API.
# It also saves the user's learning sessions in a SQLite database for future reference.

from tkinter import *
from tkinter import simpledialog, messagebox
from vocabulary_quiz import generate_vocabulary, generate_quiz, create_database, save_session, load_sessions, get_saved_vocabulary

class Window():

   def __init__(self):
      """Initialize the main GUI window and its components."""

      self.window = Tk()
      self.vocabulary = []
      self.window.title("Vocabulary Quest")
      self.my_label = Label(self.window, text="Enter language: ").grid(row=1, column=0, sticky=W)
      self.text_entry = Entry(self.window, width=20)
      self.text_entry.grid(row=2, column=0, sticky=W)
      Label(self.window, text="Enter topic: ").grid(row=1, column=1, sticky=W)
      self.topic_entry = Entry(self.window, width=20)
      self.topic_entry.grid(row=2, column=1, sticky=W)
      Button(self.window, text="SUBMIT", width=6, command=self.handle_click).grid(row=3, column=0, sticky=W)
      Button(self.window, text="View History", command=self.view_history).grid(row=3, column=1, sticky=W)
      Button(self.window, text="Start Quiz", command=self.start_quiz).grid(row=4, column=0, sticky=W)
      self.output = Text(self.window, width=75, height=20, wrap=WORD)
      self.output.grid(row=5, column=0, columnspan=2, sticky=W)
      self.window.mainloop()

   def handle_click(self):
       """Generate and display vocabulary words based on user input for language and topic."""
    
       self.language = self.text_entry.get()
       self.topic = self.topic_entry.get()

       self.vocabulary = generate_vocabulary(self.language, self.topic)
       for item in self.vocabulary:
           self.output.insert(END, "Word: " + item["word"] + "\n")
           self.output.insert(END, "Translation: " + item["translation"] + "\n")
           self.output.insert(END, "Example Sentence: " + item["sentence"] + "\n")
           self.output.insert(END, "English Translation: " + item["sentence_translation"] + "\n\n")

   def start_quiz(self):
        """Start the quiz based on the generated vocabulary."""
        if not self.vocabulary:
            messagebox.showerror("Error", "Please generate vocabulary first.")
            return
        quiz = generate_quiz(self.vocabulary)
        
        self.output.insert(END, "\nQuiz Questions:\n")
        score = 0
        for question in quiz:
            self.output.insert(END, "Question: " + question["question"] + "\n")
            answer = simpledialog.askstring("Quiz", question["question"])  
            if answer is not None and answer.strip().lower() == question["answer"].strip().lower():
                score += 1
                self.output.insert(END, "Correct!\n")
            else:
                self.output.insert(END, "Correct answer: " + question["answer"] + "\n")
        self.output.insert(END, "\nFinal Score: " + str(score) + "/" + str(len(quiz)) + "\n")

        save_session(self.language, self.topic, self.vocabulary, score, len(quiz))   
        self.output.insert(END, "\nSession saved successfully!\n")

   def view_history(self):
       """Display the saved learning sessions from the database."""

       sessions = load_sessions()
       self.output.insert(END, "\nSaved Learning Sessions:\n")
       for session in sessions:
           self.output.insert(END, f"Language: {session[1]}, Topic: {session[2]}, Score: {session[4]}/{session[5]}\n")
           vocabulary = get_saved_vocabulary(session[3])
           for item in vocabulary:
                self.output.insert(END, item["word"] + " - " + item["translation"] + "\n")
if __name__ == "__main__":
    create_database()
    main_window = Window()