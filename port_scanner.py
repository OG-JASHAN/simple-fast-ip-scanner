import socket
import sys
import time
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.layout import Layout
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.live import Live
from rich import box
from rich.align import Align
from rich.text import Text
import ipaddress

# Initialize Rich Console
console = Console()

class TermuxScanner:
    def __init__(self, target, start_port=1, end_port=1024, threads=100):
        self.target = target
        self.start_port = start_port
        self.end_port = end_port
        self.threads = threads
        self.open_ports = []
        self.start_time = None
        self.end_time = None

    def get_service_name(self, port):
        try:
            return socket.getservbyport(port, 'tcp')
        except:
            return "unknown"

    def grab_banner(self, sock):
        try:
            sock.send(b'BannerCheck\r\n')
            banner = sock.recv(1024).decode().strip()
            return banner if banner else "No banner"
        except:
            return "N/A"

    def scan_port(self, port, progress, task_id):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(1.0)
                result = s.connect_ex((self.target, port))
                if result == 0:
                    service = self.get_service_name(port)
                    banner = self.grab_banner(s)
                    self.open_ports.append({
                        "port": port,
                        "service": service,
                        "banner": banner
                    })
        except Exception:
            pass
        finally:
            progress.update(task_id, advance=1)

    def run(self):
        self.start_time = datetime.now()
        ports = range(self.start_port, self.end_port + 1)
        
        # UI Layout Setup
        header_text = Text("⚡ TERMUX ELITE PORT SCANNER ⚡", style="bold cyan")
        header_panel = Panel(Align.center(header_text), box=box.DOUBLE, border_style="bright_blue")

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(bar_width=None, pulse_style="cyan"),
            TaskProgressColumn(),
            console=console,
            transient=True
        ) as progress:
            
            task_id = progress.add_task(f"[yellow]Scanning {self.target}...", total=len(ports))
            
            with ThreadPoolExecutor(max_workers=self.threads) as executor:
                futures = [executor.submit(self.scan_port, port, progress, task_id) for port in ports]
                for future in as_completed(futures):
                    pass

        self.end_time = datetime.now()
        self.display_results()

    def display_results(self):
        duration = self.end_time - self.start_time
        
        # Summary Panel
        summary_table = Table(show_header=False, box=None)
        summary_table.add_row("[cyan]Target Host:[/]", f"[white]{self.target}[/]")
        summary_table.add_row("[cyan]Ports Scanned:[/]", f"[white]{self.start_port} - {self.end_port}[/]")
        summary_table.add_row("[cyan]Duration:[/]", f"[white]{duration.total_seconds():.2f} seconds[/]")
        summary_table.add_row("[cyan]Status:[/]", "[bold green]✔ Scan Complete[/]")

        # Results Table
        results_table = Table(title="[bold cyan]Open Ports Discovery[/]", box=box.ROUNDED, border_style="bright_blue", expand=True)
        results_table.add_column("PORT", style="bold green", justify="right")
        results_table.add_column("PROTOCOL", style="dim")
        results_table.add_column("STATE", style="bold green")
        results_table.add_column("SERVICE", style="yellow")
        results_table.add_column("BANNER/VERSION", style="italic white")

        # Sort ports for display
        self.open_ports.sort(key=lambda x: x['port'])
        
        for p in self.open_ports:
            results_table.add_row(
                str(p['port']),
                "TCP",
                "OPEN",
                p['service'],
                p['banner']
            )

        if not self.open_ports:
            results_table.add_row("-", "-", "No open ports found", "-", "-")

        console.print("\n")
        console.print(Panel(summary_table, title="[bold white]Scan Summary[/]", border_style="bright_magenta", expand=False))
        console.print(results_table)
        console.print(Align.right(f"[dim]Finished at {self.end_time.strftime('%Y-%m-%d %H:%M:%S')}[/]"))

def main():
    try:
        console.clear()
        banner_text = """
[bold cyan]
  ██████╗  ██████╗ ██████╗ ████████╗   ███████╗ ██████╗ █████╗ ███╗   ██╗
  ██╔══██╗██╔═══██╗██╔══██╗╚══██╔══╝   ██╔════╝██╔════╝██╔══██╗████╗  ██║
  ██████╔╝██║   ██║██████╔╝   ██║      ███████╗██║     ███████║██╔██╗ ██║
  ██╔═══╝ ██║   ██║██╔══██╗   ██║      ╚════██║██║     ██╔══██║██║╚██╗██║
  ██║     ╚██████╔╝██║  ██║   ██║      ███████║╚██████╗██║  ██║██║ ╚████║
  ╚═╝      ╚═════╝ ╚═╝  ╚═╝   ╚═╝      ╚══════╝ ╚═════╝╚═╝  ╚═╝╚═╝  ╚═══╝
[/]
"""
        console.print(Align.center(banner_text))
        
        target_input = console.input("[bold yellow]❯ Enter Target IP or Hostname:[/] ").strip()
        if not target_input:
            console.print("[red]Error: Target cannot be empty.[/]")
            return

        try:
            target_ip = socket.gethostbyname(target_input)
            console.print(f"[green]✔ Host resolved to: {target_ip}[/]")
        except socket.gaierror:
            console.print(f"[red]✘ Error: Could not resolve hostname '{target_input}'.[/]")
            return

        port_range = console.input("[bold yellow]❯ Enter Port Range (e.g. 1-1000) [Default 1-1024]:[/] ").strip()
        if not port_range:
            start_p, end_p = 1, 1024
        else:
            try:
                start_p, end_p = map(int, port_range.split('-'))
            except ValueError:
                console.print("[red]Invalid range format. Using 1-1024.[/]")
                start_p, end_p = 1, 1024

        scanner = TermuxScanner(target_ip, start_p, end_p)
        scanner.run()

    except KeyboardInterrupt:
        console.print("\n[bold red]⚠ Scan interrupted by user. Exiting...[/]")
        sys.exit(0)
    except Exception as e:
        console.print(f"\n[bold red]Critical Error: {e}[/]")

if __name__ == "__main__":
    main()
