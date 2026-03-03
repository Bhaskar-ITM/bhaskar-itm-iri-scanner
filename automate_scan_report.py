#!/usr/bin/env python3

import subprocess
import sys
import os
import logging
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

# Initialize Rich Console
console = Console()

def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    return logging.getLogger(__name__)

def run_nmap_scans():
    """Execute Nmap scans using Nmap_Script_Corn.py"""
    logger = logging.getLogger(__name__)
    
    console.print(Panel("[bold cyan]🔍 Starting Nmap Security Scans[/bold cyan]", expand=False, border_style="bright_magenta"))
    
    try:
        # Run the Nmap script
        result = subprocess.run([sys.executable, "Nmap_Script_Corn.py"], 
                              capture_output=True, text=True, check=True)
        
        logger.info("Nmap scans completed successfully")
        console.print("[bold green]✅ Nmap scans completed[/bold green]")
        return True
        
    except subprocess.CalledProcessError as e:
        logger.error(f"Nmap scans failed: {e}")
        console.print(f"[bold red]❌ Nmap scans failed: {e}[/bold red]")
        if e.stdout:
            console.print(Markdown(f"```\n{e.stdout}\n```"), style="red")
        if e.stderr:
            console.print(Markdown(f"```\n{e.stderr}\n```"), style="red")
        return False
    except Exception as e:
        logger.error(f"Unexpected error during Nmap scans: {e}")
        console.print(f"[bold red]❌ Unexpected error: {e}[/bold red]")
        return False

def create_reports_folder():
    """Create a timestamped folder for organizing reports"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    folder_name = f"security_reports_{timestamp}"
    
    try:
        os.makedirs(folder_name, exist_ok=True)
        logger = logging.getLogger(__name__)
        logger.info(f"Created reports folder: {folder_name}")
        console.print(f"[bold green]📁 Created reports folder: {folder_name}[/bold green]")
        return folder_name
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.error(f"Failed to create reports folder: {e}")
        console.print(f"[bold red]❌ Failed to create reports folder: {e}[/bold red]")
        return None

def move_files_to_folder(folder_name, *files):
    """Move specified files to the reports folder"""
    logger = logging.getLogger(__name__)
    moved_files = []
    
    for file_path in files:
        if os.path.exists(file_path):
            try:
                destination = os.path.join(folder_name, file_path)
                os.rename(file_path, destination)
                moved_files.append(destination)
                logger.info(f"Moved {file_path} to {destination}")
                console.print(f"[dim]📦 Moved {file_path} → {folder_name}/[/dim]")
            except Exception as e:
                logger.error(f"Failed to move {file_path}: {e}")
                console.print(f"[bold red]❌ Failed to move {file_path}: {e}[/bold red]")
        else:
            console.print(f"[yellow]⚠️  File not found: {file_path}[/yellow]")
    
    return moved_files

def generate_docx_report(input_file="all_scans_report.txt", output_file=None):
    """Generate DOCX report using X3.py"""
    logger = logging.getLogger(__name__)
    
    if output_file is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"penetration_test_report_{timestamp}.docx"
    
    console.print(Panel(f"[bold cyan]📄 Generating DOCX Report[/bold cyan]\nInput: {input_file}\nOutput: {output_file}", 
                       expand=False, border_style="bright_magenta"))
    
    try:
        # Check if input file exists
        if not os.path.exists(input_file):
            logger.error(f"Input file not found: {input_file}")
            console.print(f"[bold red]❌ Input file not found: {input_file}[/bold red]")
            return False
        
        # Run the DOCX conversion script
        cmd = [sys.executable, "X3.py", input_file, "-o", output_file]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        
        logger.info(f"DOCX report generated successfully: {output_file}")
        console.print(f"[bold green]✅ DOCX report generated: {output_file}[/bold green]")
        
        if result.stdout:
            console.print(result.stdout)
        
        return output_file
        
    except subprocess.CalledProcessError as e:
        logger.error(f"DOCX generation failed: {e}")
        console.print(f"[bold red]❌ DOCX generation failed: {e}[/bold red]")
        if e.stdout:
            console.print(Markdown(f"```\n{e.stdout}\n```"), style="red")
        if e.stderr:
            console.print(Markdown(f"```\n{e.stderr}\n```"), style="red")
        return False
    except Exception as e:
        logger.error(f"Unexpected error during DOCX generation: {e}")
        console.print(f"[bold red]❌ Unexpected error: {e}[/bold red]")
        return False

def main():
    """Main automation function"""
    print("DEBUG: Inside main function")
    logger = setup_logging()
    
    console.print(Panel("[bold blue]🚀 Nmap Security Scan & Report Automation[/bold blue]", 
                       expand=False, border_style="blue"))
    
    print("DEBUG: About to call run_nmap_scans()")
    # Step 1: Run Nmap scans
    if not run_nmap_scans():
        console.print("[bold red]❌ Automation stopped due to Nmap scan failure[/bold red]")
        sys.exit(1)
    
    # Step 2: Generate DOCX report
    output_file = generate_docx_report()
    if not output_file:
        console.print("[bold red]❌ Automation stopped due to DOCX generation failure[/bold red]")
        sys.exit(1)
    
    # Step 3: Create reports folder and organize files
    console.print(Panel("[bold cyan]📁 Organizing Reports[/bold cyan]", expand=False, border_style="bright_magenta"))
    
    reports_folder = create_reports_folder()
    if not reports_folder:
        console.print("[bold red]❌ Automation stopped due to folder creation failure[/bold red]")
        sys.exit(1)
    
    # Move all generated files to the reports folder
    moved_files = move_files_to_folder(reports_folder, output_file, "all_scans_report.txt")
    
    # Success message
    console.print(Panel(f"[bold green]🎉 Automation Completed Successfully![/bold green]\n\n📁 Reports Folder: {reports_folder}/\n📄 DOCX Report: {output_file}\n📊 Raw Scans: all_scans_report.txt", 
                       expand=False, border_style="green"))
    
    logger.info(f"Full automation completed successfully. Reports saved in: {reports_folder}")
    
    # Show folder contents
    try:
        contents = os.listdir(reports_folder)
        console.print(f"[dim]📋 Folder contents: {', '.join(contents)}[/dim]")
    except Exception as e:
        logger.warning(f"Could not list folder contents: {e}")

if __name__ == "__main__":
    main()