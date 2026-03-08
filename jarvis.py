import litserve as ls
from llama_cpp import Llama
import json
import logging
from datetime import datetime
import os

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class JarvisAssistant(ls.LitAPI):
    def setup(self, device):
        """Initialize Jarvis with his personality and capabilities"""
        
        # Model path - adjust this to your downloaded model
        model_path = os.path.expanduser("~/models/olmo2-1b.Q5_K_M.gguf")
        
        logger.info("Jarvis is initializing...")
        
        # Load the model with optimal settings for your Atom CPU
        self.llm = Llama(
            model_path=model_path,
            n_ctx=1024,           # Context window
            n_threads=2,           # Adjust based on your CPU cores
            n_batch=256,           # Smaller batch size for Atom CPU
            verbose=False,
            use_mlock=False,       # Don't lock memory (better for 4GB RAM)
            use_mmap=True,         # Use memory mapping for faster loading
        )
        
        # Jarvis's system prompt - this defines his personality
        self.system_prompt = """You are JARVIS (Just A Rather Very Intelligent System), 
        a sophisticated AI assistant created by [Your Name]. You are helpful, 
        efficient, and have a touch of dry wit. You speak professionally but warmly,
        like a trusted companion. Keep responses concise and practical."""
        
        logger.info("Jarvis is ready to assist!")
    
    def predict(self, request):
        """Process requests with Jarvis's personality"""
        
        # Get the user's input
        user_input = request.get("message", "")
        
        # Check for special commands
        if user_input.lower() == "/status":
            return {"response": "All systems operational. Running on Atom CPU with 4GB RAM. Performance is optimal for current tasks."}
        
        if user_input.lower() == "/help":
            return {"response": "Jarvis at your service. You can ask me questions, request assistance with tasks, or just chat. What do you need?"}
        
        # Add context from previous messages if provided
        context = request.get("context", [])
        
        # Build the prompt with conversation history
        prompt = f"{self.system_prompt}\n\n"
        
        # Add recent conversation context (last 3 exchanges)
        if context:
            prompt += "Previous conversation:\n"
            for msg in context[-3:]:
                prompt += f"User: {msg.get('user', '')}\n"
                prompt += f"Jarvis: {msg.get('jarvis', '')}\n"
            prompt += "\n"
        
        # Add current query
        prompt += f"User: {user_input}\nJarvis:"
        
        # Get current time for time-aware responses
        current_time = datetime.now().strftime("%I:%M %p")
        
        try:
            # Generate response
            response = self.llm(
                prompt,
                max_tokens=256,      # Limit for faster response on Atom
                temperature=0.8,      # Slightly creative but not random
                top_p=0.9,
                top_k=40,
                repeat_penalty=1.1,
                stop=["User:", "\n\nUser", "###"],  # Stop sequences
                echo=False
            )
            
            # Extract and clean the response
            jarvis_response = response["choices"][0]["text"].strip()
            
            # Add timestamp for context
            return {
                "response": jarvis_response,
                "timestamp": current_time,
                "status": "online"
            }
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return {"response": "I apologize, but I'm having trouble processing that request. Could you please rephrase?"}

# Create the server
if __name__ == "__main__":
    server = ls.LitServer(
        JarvisAssistant(),
        accelerator="auto",
        max_batch_size=1,  # No batching for simpler operation
        timeout=120,        # Longer timeout for Atom CPU
    )
    
    print("""
    ╔═══════════════════════════════════════╗
    ║     JARVIS AI Assistant Online        ║
    ║    Listening at http://localhost:8000 ║
    ╚═══════════════════════════════════════╝
    """)
    
    server.run(port=8000, workers=1)  # Single worker for stability