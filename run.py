"""
Direct Python launcher for Smart Canteen.
Double-clicking this file will start the server and open the browser.
"""
import os
import sys
import webbrowser
import threading

if __name__ == '__main__':
    from app import app
    def open_browser():
        webbrowser.open('http://127.0.0.1:5000')

    print("=======================================================")
    print(" 🍔 SMART CANTEEN - BUDGET FOOD RECOMMENDATION SYSTEM 🍜 ")
    print(" Server running at: http://127.0.0.1:5000")
    print(" Opening browser automatically...")
    print("=======================================================")
    threading.Timer(1.2, open_browser).start()
    app.run(debug=False, host='127.0.0.1', port=5000)
