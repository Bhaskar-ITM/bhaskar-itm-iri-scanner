# GEMINI.md

## Project Overview

This directory contains a set of Python scripts for automating Nmap scans and generating penetration test reports. The scripts are designed to run a series of predefined Nmap scans against a list of target IP addresses, consolidate the results, and then generate a formatted DOCX report.

The project consists of the following main components:

*   `automate_scan_report.py`: The main script that orchestrates the entire process, from running scans to generating and organizing reports.
*   `Nmap_Script_Corn.py`: This script executes a series of Nmap scans against a hardcoded list of target IPs. The scans include SSL cipher enumeration, brute force tests, DoS vulnerability checks, and more.
*   `X3.py`: A script that takes the raw Nmap scan output and converts it into a professional DOCX report, complete with custom styling, a table of contents, and a vulnerability summary.

The `pen1/` directory appears to be a location for storing the generated reports and other artifacts from security audits.

## Building and Running

The primary way to use this project is by running the `automate_scan_report.py` script. This will execute the entire workflow of scanning, reporting, and organizing the output.

**To run the full automation:**

```bash
python automate_scan_report.py
```

This command will:
1.  Execute all the Nmap scans defined in `Nmap_Script_Corn.py`.
2.  Save the raw scan output to `all_scans_report.txt`.
3.  Generate a DOCX report named `penetration_test_report_<timestamp>.docx`.
4.  Create a new directory named `security_reports_<timestamp>`.
5.  Move the `all_scans_report.txt` and the DOCX report into the newly created directory.

**Individual scripts can also be run:**

*   **Run only the Nmap scans:**
    ```bash
    python Nmap_Script_Corn.py
    ```
*   **Generate a DOCX report from an existing scan file:**
    ```bash
    python X3.py all_scans_report.txt -o report.docx
    ```

## Development Conventions

The project follows a set of coding conventions as outlined in `AGENTS.md`.

*   **Language:** Python 3+
*   **Libraries:** The project uses the following key third-party libraries:
    *   `rich`: For formatted console output.
    *   `python-docx`: For creating and manipulating DOCX files.
*   **Code Style:**
    *   **Imports:** Standard library imports are placed before third-party library imports.
    *   **Naming:** `snake_case` for variables and functions, `PascalCase` for classes.
    *   **Error Handling:** `try...except` blocks are used to catch and log errors.
    *   **Logging:** The `logging` module is used for logging information and errors.
*   **File Encoding:** UTF-8 is the standard file encoding.
