import os
from groq import Groq
import logging

# Set up logging
logging.basicConfig(level=logging.ERROR)

# Load API key securely
api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("API key for Groq is missing. Set GROQ_API_KEY as an environment variable.")

# Initialize client
try:
    client = Groq(api_key=api_key)
except Exception as e:
    logging.error("Failed to initialize Groq client: %s", e)
    raise

def chat_with_groq(message):
    try:
        # Ensure input message is valid
        if not isinstance(message, str) or not message.strip():
            raise ValueError("Input message must be a non-empty string.")
        
        # Call the Groq API
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": message}],
            model="llama3-8b-8192",
        )
        
        # Check response content
        if chat_completion and chat_completion.choices:
            return chat_completion.choices[0].message.content
        else:
            logging.error("Empty response received from Groq API.")
            return "Error: No response received from AI."

    except KeyError as e:
        logging.error("Response format error: %s", e)
        return "Error: Unexpected response format from AI."
    except Exception as e:
        logging.error("Failed to retrieve chat response: %s", e)
        return "Error: Could not retrieve response from AI."

if __name__ == "__main__":
    user_message = input("You: ")
    ai_reply = chat_with_groq(user_message)
    
    if ai_reply:
        print(f"Groq AI: {ai_reply}")
