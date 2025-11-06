import os
import sys
from dotenv import load_dotenv
from src.orchestrator import run_pipeline

def main():
    load_dotenv()
    if len(sys.argv) < 2:
        print("Usage: python run.py <input_folder>")
        sys.exit(1)
    input_dir = sys.argv[1]
    os.makedirs("build/report", exist_ok=True)
    os.makedirs("build/artifacts", exist_ok=True)
    pdf_path = run_pipeline(input_dir)
    print(f"Report generated: {pdf_path}")

if __name__ == "__main__":
    main()
