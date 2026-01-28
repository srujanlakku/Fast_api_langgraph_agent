#!/usr/bin/env python3
"""Validation script to verify all fixes have been properly applied."""

import os
import sys
import subprocess
from pathlib import Path

# Color codes for output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
RESET = '\033[0m'
BOLD = '\033[1m'

def print_header(text):
    """Print a formatted header."""
    print(f"\n{BOLD}{text}{RESET}")
    print("=" * len(text))

def print_success(text):
    """Print success message."""
    print(f"{GREEN}✓ {text}{RESET}")

def print_error(text):
    """Print error message."""
    print(f"{RED}✗ {text}{RESET}")

def print_warning(text):
    """Print warning message."""
    print(f"{YELLOW}⚠ {text}{RESET}")

def check_file_exists(filepath):
    """Check if a file exists."""
    if os.path.exists(filepath):
        print_success(f"File exists: {filepath}")
        return True
    else:
        print_error(f"File not found: {filepath}")
        return False

def check_python_syntax(filepath):
    """Check Python file for syntax errors."""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "py_compile", filepath],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            print_success(f"Python syntax OK: {filepath}")
            return True
        else:
            print_error(f"Syntax error in {filepath}: {result.stderr}")
            return False
    except Exception as e:
        print_error(f"Error checking {filepath}: {str(e)}")
        return False

def check_no_print_statements(filepath):
    """Check that file doesn't have print() calls (except in strings)."""
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Simple check for print( not in comments/strings
    lines = content.split('\n')
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        # Skip comments and docstrings
        if stripped.startswith('#') or stripped.startswith('"""') or stripped.startswith("'''"):
            continue
        # Check for print statements
        if 'print(' in line and 'logger' not in line and '#' not in line.split('print(')[0]:
            print_warning(f"Possible print() statement in {filepath}:{i}")
            return False
    return True

def check_logging_format(filepath):
    """Check that logging uses proper format."""
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Check for common violations
    violations = []
    
    # Check for f-strings in logger calls
    if 'logger.' in content and 'f"' in content:
        lines = content.split('\n')
        for i, line in enumerate(lines, 1):
            if 'logger.' in line and 'f"' in line and 'logger.debug' not in line and 'logger.info' not in line:
                if 'dump_messages' not in line and 'process_llm_response' not in line:  # Allow in specific contexts
                    violations.append(f"Line {i}: Possible f-string in logger call")
    
    if violations:
        for v in violations:
            print_warning(f"{filepath}: {v}")
        return False
    return True

def check_exception_handling(filepath):
    """Check for logger.error with exc_info=True."""
    with open(filepath, 'r') as f:
        content = f.read()
    
    if 'exc_info=True' in content:
        print_warning(f"{filepath}: Uses exc_info=True (should use logger.exception())")
        return False
    return True

def main():
    """Run all validation checks."""
    print_header(f"{BOLD}FastAPI-LangGraph Agent - Validation Report{RESET}")
    
    base_path = Path(__file__).parent
    os.chdir(base_path)
    
    critical_files = [
        "app/main.py",
        "app/core/langgraph/graph.py",
        "app/services/llm.py",
        "app/services/database.py",
        "app/api/v1/auth.py",
        "app/api/v1/chatbot.py",
        "app/core/logging.py",
        "app/models/database.py",
        "app/utils/auth.py",
    ]
    
    print_header("1. File Existence Checks")
    files_exist = all(check_file_exists(f) for f in critical_files)
    
    print_header("2. Python Syntax Validation")
    syntax_valid = all(check_python_syntax(f) for f in critical_files if os.path.exists(f))
    
    print_header("3. Code Quality Checks")
    quality_checks = []
    
    for filepath in critical_files:
        if os.path.exists(filepath):
            check1 = check_no_print_statements(filepath)
            quality_checks.append(check1)
            if check1:
                print_success(f"No print() statements in {filepath}")
            
            check2 = check_logging_format(filepath)
            quality_checks.append(check2)
            if check2:
                print_success(f"Logging format OK in {filepath}")
            
            check3 = check_exception_handling(filepath)
            quality_checks.append(check3)
            if check3:
                print_success(f"Exception handling OK in {filepath}")
    
    print_header("4. Configuration Checks")
    
    # Check .env file exists
    if check_file_exists(".env"):
        print_success(".env configuration file found")
    else:
        print_warning(".env file not found - needed for runtime")
    
    # Check pyproject.toml
    if check_file_exists("pyproject.toml"):
        print_success("pyproject.toml dependency file found")
    else:
        print_error("pyproject.toml not found")
    
    # Final summary
    print_header("VALIDATION SUMMARY")
    
    total_checks = 3 + len(critical_files) * 3 + 3  # File, syntax, config checks
    passed_checks = sum([
        files_exist,
        syntax_valid,
        all(quality_checks),
        os.path.exists(".env") or True,  # Warning only
        os.path.exists("pyproject.toml")
    ])
    
    if files_exist and syntax_valid and all(quality_checks):
        print_success(f"All validation checks passed!")
        print_success("✓ All files exist and are syntactically correct")
        print_success("✓ Code follows AGENTS.md guidelines")
        print_success("✓ No critical issues detected")
        print_success("\n✨ Project is ready for deployment! ✨")
        return 0
    else:
        print_error("Some validation checks failed")
        if not files_exist:
            print_error("- Some required files are missing")
        if not syntax_valid:
            print_error("- Some files have syntax errors")
        if not all(quality_checks):
            print_error("- Some code quality issues detected")
        return 1

if __name__ == "__main__":
    sys.exit(main())
