import requests
import json
import os
import sys
from datetime import datetime

# Optional: Add voice support if you have a microphone
try:
    import speech_recognition as sr
    import pyttsx3
    VOICE_ENABLED = True
except ImportError:
    VOICE_ENABLED = False
    print("Voice features disabled. Install: pip install speechrecognition pyttsx3")

class JarvisClient:
    def __init__(self, server_url="http://localhost:8000"):
        self.server_url = server_url
        self.conversation_history = []
        
        # Initialize voice if available
        if VOICE_ENABLED:
            try:
                self.engine = pyttsx3.init()
                self.engine.setProperty('rate', 175)  # Speed
                self.engine.setProperty('volume', 0.9)
                self.recognizer = sr.Recognizer()
                self.mic = sr.Microphone()
                print("✓ Voice system initialized")
            except:
                print("⚠ Voice initialization failed")
    
    def send_message(self, message):
        """Send a message to Jarvis and get response"""
        
        try:
            # Prepare the request
            payload = {
                "message": message,
                "context": self.conversation_history[-5:]  # Last 5 exchanges
            }
            
            # Send to server
            response = requests.post(
                f"{self.server_url}/predict",
                json=payload,
                timeout=120  # Long timeout for Atom CPU
            )
            
            if response.status_code == 200:
                data = response.json()
                jarvis_reply = data.get("response", "")
                
                # Save to history
                self.conversation_history.append({
                    "user": message,
                    "jarvis": jarvis_reply,
                    "time": datetime.now().strftime("%H:%M")
                })
                
                return jarvis_reply
            else:
                return f"Error: Server returned {response.status_code}"
                
        except requests.exceptions.ConnectionError:
            return "Connection error: Is Jarvis server running?"
        except Exception as e:
            return f"Error: {str(e)}"
    
    def speak(self, text):
        """Make Jarvis speak (if voice enabled)"""
        if VOICE_ENABLED and hasattr(self, 'engine'):
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except:
                print(text)  # Fallback to print
    
    def listen(self):
        """Listen for voice input (if microphone available)"""
        if not VOICE_ENABLED:
            return None
            
        try:
            with self.mic as source:
                print("\n🎤 Listening... (speak now)")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                
            print("Processing...")
            text = self.recognizer.recognize_google(audio)
            print(f"You said: {text}")
            return text
            
        except sr.WaitTimeoutError:
            print("No speech detected")
        except sr.UnknownValueError:
            print("Could not understand audio")
        except sr.RequestError:
            print("Speech recognition service unavailable")
        except Exception as e:
            print(f"Voice error: {e}")
        
        return None
    
    def chat_loop(self):
        """Main chat interface"""
        
        print("\n" + "="*50)
        print("     JARVIS ASSISTANT - READY")
        print("="*50)
        print("Commands:")
        print("  /voice    - Switch to voice mode")
        print("  /text     - Switch to text mode")
        print("  /clear    - Clear conversation")
        print("  /status   - Check Jarvis status")
        print("  /quit     - Exit")
        print("="*50)
        
        voice_mode = False
        
        while True:
            try:
                # Get input based on mode
                if voice_mode:
                    print("\n[Voice Mode] ", end="")
                    user_input = self.listen()
                    if not user_input:
                        continue
                else:
                    user_input = input("\nYou: ").strip()
                
                # Process commands
                if user_input.lower() == "/quit":
                    print("\nJarvis: Goodbye! Shutting down.")
                    break
                elif user_input.lower() == "/voice":
                    voice_mode = True
                    print("Switched to voice mode. Say /text to return to text.")
                    continue
                elif user_input.lower() == "/text":
                    voice_mode = False
                    print("Switched to text mode.")
                    continue
                elif user_input.lower() == "/clear":
                    self.conversation_history = []
                    print("Conversation cleared.")
                    continue
                elif user_input.lower() == "/status":
                    print("\nJarvis: Checking status...")
                
                if not user_input:
                    continue
                
                # Get response from Jarvis
                print("\nJarvis: ", end="", flush=True)
                response = self.send_message(user_input)
                
                # Display and optionally speak response
                if voice_mode and hasattr(self, 'engine'):
                    self.speak(response)
                else:
                    print(response)
                
            except KeyboardInterrupt:
                print("\n\nJarvis: Interrupt received. Goodbye!")
                break
            except Exception as e:
                print(f"\nError: {e}")

# Run the client
if __name__ == "__main__":
    jarvis = JarvisClient()
    jarvis.chat_loop()