"""
Script to start Smart Canteen and generate a public live HTTPS link
that can be opened on ANY mobile phone anywhere in the world!
"""
import os
import sys
import time
import threading
import webbrowser
from app import app

def start_public_link():
    try:
        from pyngrok import ngrok
        print("\n⏳ Generating Public Internet Link...")
        public_url = ngrok.connect(5000).public_url
        print("\n" + "=" * 65)
        print(" 🚀 PUBLIC INTERNET LINK (SHARE THIS WITH ANYONE):")
        print(f" 👉 {public_url}")
        print("=" * 65)
        print(" (Ye link aap WhatsApp par kisi ko bhi bhej sakte hain,")
        print("  wo apne phone ke Chrome me direct open kar sakte hain!)")
        print("=" * 65 + "\n")
    except Exception as e:
        print(f"\n[Note] Public Tunnel requires free ngrok token: {e}")
        print("Option: Aap same Wi-Fi link ya Render.com se bhi permanent link bana sakte hain.\n")

if __name__ == '__main__':
    threading.Thread(target=start_public_link, daemon=True).start()
    app.run(debug=False, host='0.0.0.0', port=5000)
