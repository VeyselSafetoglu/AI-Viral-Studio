"""
main.py — Giriş noktası.
"""
import sys
from pathlib import Path

def main():
    try:
        from gui import App
        app = App()
        app.run()
    except Exception as e:
        import traceback
        print("KRITIK HATA:", e)
        traceback.print_exc()
        input("Devam etmek için Enter'a bas...")
        sys.exit(1)

if __name__ == "__main__":
    main()
