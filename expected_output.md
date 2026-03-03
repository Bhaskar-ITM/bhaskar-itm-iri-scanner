When you run `python automate_scan_report.py`, you should see several distinct output messages and panels in your terminal, indicating the script's progress. Here's a breakdown of what to expect:

1.  **Automation Start:**
    You'll first see a panel indicating the start of the entire automation process:
    ```
    🚀 Nmap Security Scan & Report Automation
    ```

2.  **Nmap Scan Phase:**
    The script will then announce the start of Nmap scans:
    ```
    🔍 Starting Nmap Security Scans
    ```
    Following this, for each Nmap scan being performed on each target, you'll see panels like:
    ```
    <SCAN_TITLE> → Target: <IP_ADDRESS>
    ```
    And then the raw output from the Nmap scan for that target will be displayed. This part can be quite verbose and will show the results of the Nmap commands.

3.  **Nmap Scan Completion:**
    Once all Nmap scans are finished, you'll see a success message:
    ```
    ✅ Nmap scans completed
    ```

4.  **DOCX Report Generation Phase:**
    The script will then proceed to generate the DOCX report, indicated by:
    ```
    📄 Generating DOCX Report
    ```

5.  **DOCX Report Generation Completion:**
    Upon successful report generation, you'll see:
    ```
    ✅ DOCX report generated: penetration_test_report_<timestamp>.docx
    ```

6.  **File Organization Phase:**
    Next, the script will create a folder to organize the generated files:
    ```
    📁 Organizing Reports
    ```
    And confirm the folder creation:
    ```
    📁 Created reports folder: security_reports_<timestamp>
    ```
    Then, it will show messages as it moves the generated files into this folder:
    ```
    📦 Moved <filename> → <folder_name>/
    ```

7.  **Overall Automation Completion:**
    Finally, a message indicating the successful completion of the entire automation, along with a list of the contents in the newly created reports folder:
    ```
    🎉 Automation Completed Successfully!

    📁 Reports Folder: security_reports_<timestamp>/
    📄 DOCX Report: penetration_test_report_<timestamp>.docx
    📊 Raw Scans: all_scans_report.txt

    📋 Folder contents: <list of files in the folder>
    ```

Please note that the Nmap scanning phase can take a significant amount of time, depending on network conditions and the number of targets. During this time, you will see a lot of output from the Nmap scans.
