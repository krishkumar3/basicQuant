import sys
import os
import traceback

# Add current directory to sys.path
sys.path.append(os.getcwd())

print("Attempting to import backend.strategy...")
try:
    from backend import strategy
    print("Successfully imported backend.strategy")
except Exception:
    traceback.print_exc()

print("\nAttempting to import backend.main...")
try:
    from backend import main
    print("Successfully imported backend.main")
except Exception:
    traceback.print_exc()
