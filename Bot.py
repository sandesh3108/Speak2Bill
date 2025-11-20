import speech_recognition as sr
import sqlite3
import pyttsx3
import pyaudio
import sys

sys.stdout.reconfigure(encoding='utf-8')

# Initialize Text-to-Speech engine
engine = pyttsx3.init()

# Function to capture voice input
def get_voice_input():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)
        
        try:
            text = recognizer.recognize_google(audio)
            print(f"User said: {text}")
            return text.lower()
        except sr.UnknownValueError:
            print("Sorry, I couldn't understand.")
            return None
        except sr.RequestError:
            print("API unavailable")
            return None
        except sr.WaitTimeoutError:
            print("No speech detected. Try again.")
            return None

# Function to get data from database
def get_data_from_db(query):
    conn = sqlite3.connect("bills.db")  
    cursor = conn.cursor()

    cursor.execute("SELECT amount, bill_date, status FROM bills WHERE customer_name = ?", (query,))
    result = cursor.fetchone()

    conn.close()

    if result:
        amount, bill_date, status = result
        return f"{query} has a bill of INR {amount} from {bill_date}. Status: {status}."  # Replaced ₹ with INR
    else:
        return f"No bill found for {query}."


# Function to speak text output
def speak_text(text):
    engine.say(text)
    engine.runAndWait()

# Main chatbot function
def chat():
    print("Chatbot is Active!! To Stop Say EXIT...")

    while True:
        user_input = get_voice_input()

        if user_input:
            if "exit" in user_input:
                print("Goodbye!")
                speak_text("Goodbye!")
                break
            
            response = get_data_from_db(user_input)
            print(f"Bot: {response}")
            speak_text(response)

chat()
