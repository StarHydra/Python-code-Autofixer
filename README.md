# Autofixer: Veteran Python Code Analyzer, Fixer & Optimizer

Autofixer is a production-grade, double-sided application (CLI & Web Frontend) designed to analyze Python scripts, identify syntax/runtime/logical errors, automatically generate corrected versions, and deliver expert-level algorithmic optimization advice. 

The engine behaves as a seasoned veteran in Python programming, algorithms, and data structures. It uses the Gemini API key from your `.env` configuration file.

---

## What the Application Does

- **Identifies Bugs**: Flags syntax mistakes, runtime exceptions (e.g. `NameError`, `ZeroDivisionError`), logical flaws, and PEP 8 style violations.
- **Auto-Fixes Code**: Produces clean, fully-corrected versions of source files, placing fixes side-by-side or exporting them as a new file rather than overwriting original source code.
- **Finds Optimizations**: Analyzes time and space complexity ($O$-notation) and replaces inefficient structures (e.g. nested lists for membership checks, manual loops) with optimal Pythonic tools (e.g. `set` lookups, `collections.Counter`, list comprehensions).
- **Comprehensive Logging**: Generates standard log files containing detailed step-by-step reports of identified errors, veteran rationales, complexity shifts, and fixes.

---

## How It Was Made

Autofixer is built using a modern, robust, and lightweight Python stack:
1. **Google GenAI SDK (`google-genai`)**: The core analyzer connects directly to Gemini models. It uses a low-temperature system instruction configured with structured JSON schemas for precise, reliable parsing.
2. **Resilience & Fallback Architecture**: The analyzer handles free-tier rate limits (429) and demand spikes (503) by cycling through a configured list of fallback models (`gemini-2.5-flash` → `gemini-2.5-pro` → `gemini-3.5-flash` → `gemini-3.1-flash-lite`) using exponential backoff retries.
3. **Flask Server Backend**: Handles API communications and hosts a lightweight local server to deliver static resources and route requests.
4. **Futuristic Cyberpunk UI**: The web frontend is styled with custom vanilla CSS featuring neon cyan/magenta styling tokens, glassmorphism, responsive grid boundaries, and custom glowing scrollbars.
5. **Interactive Frontend Utility**: Handles async API interactions, drag-and-drop file uploads, copies source-code buffers, and constructs dynamic logs and diff comparisons in real-time.

---

## Installation & Setup

Ensure you have **`uv`** (modern Python package installer) or standard Python installed. 

1. Place your API key in a `.env` file in the project root:
   ```env
   GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
   ```
2. Build and install the package locally in editable mode:
   ```bash
   uv pip install -e .
   ```

---

## How to Use the Application

### 1. Command Line Interface (CLI)
You can run the analyzer directly against any python file:
```bash
uv run autofixer <path_to_target_python_file>
```
*Options:*
- `-o, --output`: Specify path to write the fixed python code (defaults to `<original_filename>_fixed.py`).
- `-l, --log`: Specify path to write the log report (defaults to `log` in the current folder).
- `-m, --model`: The Gemini model to target (defaults to `gemini-2.5-flash`).

### 2. Web Frontend
To run the interactive sci-fi neon web dashboard:
1. Run the web shortcut command:
   ```bash
   uv run autofixer-web
   ```
2. Open your web browser and navigate to:
   **[http://localhost:5000](http://localhost:5000)**
3. **Usage Steps**:
   - Paste code directly into the **Source Code** editor or click **Upload .py** to load a file.
   - Choose your Gemini model from the header controls.
   - Click **Run Analysis**.
   - Review changes in the **Fixed Code** tab, copy the code, or click **Download .py**.
   - Explore detailed logs inside the **Analysis Report** tab and click **Download Log** to save a local report.

---

## How to Uninstall

If you no longer wish to use Autofixer, clean up by following these steps:

1. Stop any running server tasks in your terminal (press `Ctrl + C`).
2. Remove the virtual environment and clean up cache:
   ```bash
   # Remove the local virtual environment folder
   rm -Force -Recurse .venv
   ```
3. Remove the local folder containing the source files or delete the folder from your file explorer.
