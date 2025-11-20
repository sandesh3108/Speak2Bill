import speech_recognition as sr
import sqlite3
import pyttsx3
import pandas as pd
import google.generativeai as genai
import os

# Set up the Gemini API key
API_KEY = "AIzaSyAwDsihffOVlRjO3lTry7DsybcGa2-z9zY" # Replace with your Gemini API Key
genai.configure(api_key=API_KEY)

# Initialize Text-to-Speech engine
engine = pyttsx3.init()

def init_database():
    conn = sqlite3.connect("bills.db")
    cursor = conn.cursor()
    # Create tables if not exist (Add more tables as needed)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bills (
            id INTEGER PRIMARY KEY,
            customer_name TEXT,
            amount REAL,
            bill_date TEXT,
            status TEXT CHECK(status IN ('paid', 'pending', 'overdue'))
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            customer_name TEXT,
            product TEXT,
            price REAL,
            order_date TEXT
        )
    """)
    conn.commit()
    conn.close()

# Fetch table schema dynamically
def get_db_schema():
    conn = sqlite3.connect("bills.db")
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    schema = {}
    for table in tables:
        table_name = table[0]
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = [col[1] for col in cursor.fetchall()]
        schema[table_name] = columns
    
    conn.close()
    return schema

# Function to capture voice input
def get_voice_input():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        recognizer.adjust_for_ambient_noise(source)
        try:
            audio = recognizer.listen(source, timeout=5)
            text = recognizer.recognize_google(audio)
            print(f"User said: {text}")
            return text.lower()
        except sr.UnknownValueError:
            print("Sorry, I couldn't understand.")
            return None
        except sr.RequestError:
            print("API unavailable")
            return None
        except Exception as e:
            print(f"Error: {e}")
            return None

# Generate SQL query dynamically
def generate_sql_query(user_input, schema):
    prompt = f"""
    Generate an SQLite query based on the user's request:
    "{user_input}"
    
    The database has the following tables and columns:
    {schema}
    
    Example queries:
    - "Show pending bills for Ram" → SELECT amount, bill_date, status FROM bills WHERE customer_name='Ram' AND status='pending';
    - "Get all orders for John" → SELECT product, price, order_date FROM orders WHERE customer_name='John';
    
    Return only the query, nothing else.
    """

    model = genai.GenerativeModel("gemini-pro")
    response = model.generate_content(prompt)
    
    if response and hasattr(response, "text"):
        sql_query = response.text.strip().split("\n")[0]
        print(f"Generated SQL Query: {sql_query}")
        return sql_query
    return None

# Retrieve data from the database
def get_data_from_db(user_input, schema):
    sql_query = generate_sql_query(user_input, schema)
    if not sql_query:
        return "I couldn't generate a query for that request."
    
    conn = sqlite3.connect("bills.db")
    cursor = conn.cursor()
    
    try:
        cursor.execute(sql_query)
        results = cursor.fetchall()
        
        if results:
            df = pd.DataFrame(results, columns=[desc[0] for desc in cursor.description])
            response = f"Here is the result:\n{df.to_string(index=False)}"
        else:
            response = "No matching records found."
    except Exception as e:
        response = f"Error processing your request: {e}"
    finally:
        conn.close()
    
    return response

# Speak the text output
def speak_text(text):
    engine.say(text)
    engine.runAndWait()

# Main chatbot function
def chat():
    init_database()  # Initialize database
    schema = get_db_schema()  # Fetch schema
    print("Chatbot is Active! Say 'EXIT' to stop.")
    speak_text("Chatbot is active. How can I help you?")

    while True:
        user_input = get_voice_input()
        
        if not user_input:
            continue
            
        if "exit" in user_input:
            print("Goodbye!")
            speak_text("Goodbye!")
            break

        response = get_data_from_db(user_input, schema)
        print(f"Bot: {response}")
        speak_text(response.replace("\n", " "))  # Make it speech-friendly

# Start the chatbot
if __name__ == "__main__":
    chat()
