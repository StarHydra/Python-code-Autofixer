import os
import sys
import argparse
from datetime import datetime
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from autofixer.analyzer import analyze_and_fix_code

console = Console()

def parse_args():
    parser = argparse.ArgumentParser(description="Veteran Python Code Error Analyzer, Fixer, and Optimizer")
    parser.add_argument("file", help="Path to the Python file to analyze")
    parser.add_argument("-o", "--output", help="Path to write the fixed python code. Defaults to <filename>_fixed.py")
    parser.add_argument("-l", "--log", default="log", help="Path to write the logs. Defaults to 'log'")
    parser.add_argument("-m", "--model", default="gemini-2.5-flash", help="Gemini model to use")
    return parser.parse_args()

def main():
    args = parse_args()
    
    # Load dotenv from current directory or environment
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        possible_dotenv_paths = [
            ".env",
            "../.env",
            "../../.env",
            os.path.expanduser("~/.gemini/antigravity/project_root/.env"),
        ]
        for path in possible_dotenv_paths:
            if os.path.exists(path):
                load_dotenv(path)
                api_key = os.getenv("GEMINI_API_KEY")
                if api_key:
                    break
                    
    if not api_key:
        console.print("[red]Error: GEMINI_API_KEY not found in environment or .env file.[/red]")
        sys.exit(1)
        
    if not os.path.exists(args.file):
        console.print(f"[red]Error: File '{args.file}' does not exist.[/red]")
        sys.exit(1)
        
    with open(args.file, "r", encoding="utf-8") as f:
        original_code = f.read()
        
    console.print(Panel(f"Analyzing [bold blue]{args.file}[/bold blue] using [bold green]{args.model}[/bold green]...", title="Autofixer"))
    
    try:
        result = analyze_and_fix_code(original_code, api_key, args.model)
    except Exception as e:
        console.print(f"[red]Failed to run analysis: {e}[/red]")
        sys.exit(1)
        
    has_errors = result.get("has_errors", False)
    errors = result.get("errors", [])
    optimizations = result.get("optimizations", [])
    fixed_code = result.get("fixed_code", "")
    
    # Determine output file path
    if args.output:
        output_path = args.output
    else:
        base, ext = os.path.splitext(args.file)
        output_path = f"{base}_fixed{ext}"
        
    changes_made = has_errors or len(optimizations) > 0 or fixed_code.strip() != original_code.strip()
    
    if changes_made:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(fixed_code)
        console.print(f"[green][SUCCESS] Fixed code written to: [bold]{output_path}[/bold][/green]")
    else:
        console.print("[yellow]No errors or optimizations needed. No new file created.[/yellow]")
        
    # Write to log file
    log_dir = os.path.dirname(args.log)
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)
        
    with open(args.log, "a", encoding="utf-8") as log_file:
        log_file.write("=" * 80 + "\n")
        log_file.write(f"PYTHON CODE ANALYZER & OPTIMIZER REPORT\n")
        log_file.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        log_file.write(f"Source File: {os.path.abspath(args.file)}\n")
        if changes_made:
            log_file.write(f"Destination File: {os.path.abspath(output_path)}\n")
        else:
            log_file.write(f"Destination File: None (No changes made)\n")
        log_file.write("-" * 80 + "\n\n")
        
        log_file.write("1. IDENTIFIED ERRORS & FIXES\n")
        log_file.write("-" * 30 + "\n")
        if errors:
            for err in errors:
                line_str = f"Line {err.get('line')}: " if err.get("line") else ""
                severity = f"[{err.get('severity', 'ERROR').upper()}] "
                log_file.write(f"- {severity}{line_str}{err.get('description')}\n")
                log_file.write(f"  Fix: {err.get('fix')}\n\n")
        else:
            log_file.write("No bugs or syntax errors were identified.\n\n")

        log_file.write("2. OPTIMIZATION ADVICE\n")
        log_file.write("-" * 30 + "\n")
        if optimizations:
            for opt in optimizations:
                log_file.write(f"- Suggestion: {opt.get('description')}\n")
                log_file.write(f"  Rationale: {opt.get('rationale')}\n")
                c_before = opt.get("complexity_before")
                c_after = opt.get("complexity_after")
                if c_before and c_after:
                    log_file.write(f"  Complexity: {c_before} -> {c_after}\n")
                log_file.write("\n")
        else:
            log_file.write("No optimization opportunities were identified.\n\n")
            
        log_file.write("=" * 80 + "\n\n")
        
    console.print(f"[green][SUCCESS] Details logged successfully to: [bold]{args.log}[/bold][/green]")
    
    if errors:
        err_table = Table(title="Errors Identified & Fixed", show_header=True, header_style="bold red")
        err_table.add_column("Line", style="dim", width=6)
        err_table.add_column("Severity", style="bold")
        err_table.add_column("Description")
        for err in errors:
            err_table.add_row(
                str(err.get("line") or "N/A"),
                err.get("severity", "ERROR").upper(),
                err.get("description")
            )
        console.print(err_table)
        
    if optimizations:
        opt_table = Table(title="Optimization Recommendations", show_header=True, header_style="bold green")
        opt_table.add_column("Optimization", style="bold")
        opt_table.add_column("Rationale")
        opt_table.add_column("Complexity Change", justify="center")
        for opt in optimizations:
            c_before = opt.get("complexity_before") or "N/A"
            c_after = opt.get("complexity_after") or "N/A"
            opt_table.add_row(
                opt.get("description"),
                opt.get("rationale"),
                f"{c_before} -> {c_after}" if c_before != "N/A" else "N/A"
            )
        console.print(opt_table)

if __name__ == "__main__":
    main()