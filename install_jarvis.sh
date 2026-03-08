#!/bin/bash

echo "🤖 Installing Jarvis AI Assistant..."

# Create virtual environment
python3 -m venv jarvis-env
source jarvis-env/bin/activate

# Install required packages
pip install --upgrade pip
pip install litserve
pip install llama-cpp-python
pip install requests

# Optional voice packages
echo "Install voice support? (y/n)"
read -r install_voice
if [ "$install_voice" = "y" ]; then
    pip install speechrecognition pyttsx3
    # On Linux, you might need:
    # sudo apt-get install portaudio19-dev python3-pyaudio
fi

# Create models directory
mkdir -p ~/models

# Download a small model for Jarvis (135M version for fastest performance)
echo "Downloading Jarvis brain (small model for Atom CPU)..."
cd ~/models
wget -O smollm2-135m-instruct.Q8_0.gguf https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct-GGUF/resolve/main/SmolLM2-135M-Instruct.Q8_0.gguf

echo ""
echo "✅ Installation complete!"
echo ""
echo "To start Jarvis:"
echo "1. Terminal 1: python jarvis_server.py"
echo "2. Terminal 2: python jarvis_client.py"
echo ""
echo "Make sure to update the model path in jarvis_server.py to: ~/models/smollm2-135m-instruct.Q8_0.gguf"