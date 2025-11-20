import speech_recognition as sr
import sqlite3
import pyttsx3
import pyaudio
import sys

# Handle UTF-8 Encoding
try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    import codecs
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.buffer, errors="replace")

# Initialize Text-to-Speech engine
engine = pyttsx3.init()

# List available microphones to debug issues
def list_microphones():
    microphones = sr.Microphone.list_microphone_names()
    return microphones

# Function to capture voice input
def get_voice_input():
    recognizer = sr.Recognizer()
    
    # List microphones and select one (change index if needed)
    microphones = list_microphones()
    mic_index = 0  # Change this if the default microphone isn't working

    # Ensure microphone exists
    if not microphones:
        print("No microphone found! Please check your device settings.")
        return None

    try:
        with sr.Microphone(device_index=mic_index) as source:
            print("\nUsing microphone:", microphones[mic_index])
            print("Adjusting for ambient noise... Please wait")
            recognizer.adjust_for_ambient_noise(source, duration=1.5)  # Increased duration
            print("🎙️ Listening... Speak now!")

            audio = recognizer.listen(source, timeout=5)  # 5-second timeout
            text = recognizer.recognize_google(audio)
            print(f"🗣️ User said: {text}")
            return text.lower()
    except sr.UnknownValueError:
        print("Sorry, I couldn't understand.")
        return None
    except sr.RequestError:
        print("Speech Recognition API unavailable.")
        return None
    except sr.WaitTimeoutError:
        print("No speech detected. Try again.")
        return None
    except AssertionError as e:
        print(f"Microphone error: {e}")
        return None
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None

# Function to get data from database
def get_data_from_db(query):
    conn = sqlite3.connect("Bill.sql")  
    cursor = conn.cursor()

    # Convert both query and database names to lowercase for case-insensitive search
    cursor.execute("SELECT amount, bill_date, status FROM bills WHERE LOWER(customer_name) = LOWER(?)", (query,))
    result = cursor.fetchone()

    conn.close()

    if result:
        amount, bill_date, status = result
        return f"{query.capitalize()} has a bill of INR {amount} from {bill_date}. Status: {status}."  
    else:
        return f"No bill found for {query}."

# Function to speak text output
def speak_text(text):
    engine.say(text)
    engine.runAndWait()

# Main chatbot function
def chat():
    print("\nChatbot is Active!! To Stop, Say 'EXIT'...\n")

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

# Run chatbot
chat()
