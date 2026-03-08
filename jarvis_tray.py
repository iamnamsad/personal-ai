import subprocess
import sys
import os
from threading import Thread

try:
    import pystray
    from PIL import Image, ImageDraw
    import tkinter as tk
    from tkinter import scrolledtext
except ImportError:
    print("Please install: pip install pystray pillow")
    sys.exit(1)

class JarvisTray:
    def __init__(self):
        self.server_process = None
        self.create_tray()
    
    def create_image(self):
        # Create a simple icon (you can replace with your own)
        image = Image.new('RGB', (64, 64), color='darkblue')
        dc = ImageDraw.Draw(image)
        dc.text((10, 20), "J", fill='white')
        return image
    
    def start_server(self):
        if not self.server_process:
            self.server_process = subprocess.Popen(
                [sys.executable, "jarvis_server.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
    
    def stop_server(self):
        if self.server_process:
            self.server_process.terminate()
            self.server_process = None
    
    def open_chat(self):
        # Launch client in new terminal
        if sys.platform == "win32":
            subprocess.Popen(["start", "cmd", "/k", "python jarvis_client.py"], shell=True)
        else:
            subprocess.Popen(["xterm", "-e", "python jarvis_client.py"])
    
    def create_tray(self):
        menu = (
            pystray.MenuItem("Start Jarvis", self.start_server),
            pystray.MenuItem("Stop Jarvis", self.stop_server),
            pystray.MenuItem("Open Chat", self.open_chat),
            pystray.MenuItem("Exit", self.exit_app)
        )
        
        self.icon = pystray.Icon(
            "jarvis",
            self.create_image(),
            "Jarvis Assistant",
            menu
        )
    
    def exit_app(self):
        self.stop_server()
        self.icon.stop()
    
    def run(self):
        self.icon.run()

if __name__ == "__main__":
    JarvisTray().run()