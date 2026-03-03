import subprocess
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

# Initialize Rich Console
console = Console()

# Dictionary of Nmap commands in specified order
nmap_commands = {
    1: ("SSL Cipher Enumeration", "nmap -sV --script ssl-enum-ciphers"),
    2: ("Brute Force Test", "nmap -Pn --script brute"),
    3: ("DoS Vulnerability Scan", "nmap --script dos"),
    4: ("Vulnerability & Exploit Scan", "nmap -Pn --script vuln,exploit"),
    5: ("HTTP Slowloris Check", "nmap --max-parallelism 750 -Pn --script http-slowloris"),
    6: ("Aggressive Scan", "nmap -T4 -A -v"),
}

# Hardcoded targets (no user input)
targets = [
    "3.135.76.30",
    "3.18.34.103",
    "18.221.192.236",
    "3.143.53.60",
    "3.138.164.20",
    "18.218.143.25",
    "3.143.178.28"
]

# Single output file for all scans
output_file = "all_scans_report.txt"

# Create file with main header
with open(output_file, "w") as file:
    file.write("=" * 80 + "\n")
    file.write("📊 NMAP SECURITY SCAN REPORT - ALL TARGETS\n")
    file.write("=" * 80 + "\n\n")

# Run all scans in specified order, append to single file
for key in sorted(nmap_commands.keys()):
    scan_title, scan_command = nmap_commands[key]
    
    # Write scan section header
    with open(output_file, "a") as file:
        file.write("\n" + "=" * 80 + "\n")
        file.write(f"📌 {key}. {scan_title.upper()}\n")
        file.write("=" * 80 + "\n\n")

    for target in targets:
        # Build command as list to avoid shell injection
        cmd_list = scan_command.split() + [target]

        console.print(Panel(f"[bold cyan]{scan_title}[/bold cyan] → Target: {target}", expand=False, border_style="bright_magenta"))

        try:
            result = subprocess.run(cmd_list, capture_output=True, text=True)

            if result.stdout:
                console.print(Markdown(f"```bash\n{result.stdout}\n```"), style="green")
            else:
                console.print("[bold red]No output received.[/bold red]")

            with open(output_file, "a") as file:
                file.write(f"[ Target: {target} ]\n" + "-" * 80 + "\n")
                file.write(result.stdout + "\n" + "-" * 80 + "\n\n")

        except Exception as e:
            console.print(f"[bold red]Error running {scan_title} on {target}:[/bold red] {e}")
            with open(output_file, "a") as file:
                file.write(f"[ Target: {target} ]\nError: {str(e)}\n" + "-" * 80 + "\n\n")

    console.print(f"\n✅ [bold green]Completed: {scan_title}[/bold green]\n")

# Final completion message
with open(output_file, "a") as file:
    file.write("\n" + "=" * 80 + "\n")
    file.write("✅ ALL SCANS COMPLETED\n")
    file.write("=" * 80 + "\n")

console.print(f"\n🎉 [bold green]All scans finished! Complete report saved to: {output_file}[/bold green]\n")

