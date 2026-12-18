"""
main.py — Application entry point.
"""
import sys


def main():
    try:
        from gui import App
        app = App()
        app.run()
    except Exception as e:
        import traceback
        print("CRITICAL ERROR:", e)
        traceback.print_exc()
        input("Press Enter to exit...")
        sys.exit(1)


if __name__ == "__main__":
    main()
