import os
import sys
import time
import platform
import random
from datetime import datetime

from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
# 
from rich.table import Table
from rich.live import Live
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn
from rich import box
from rich.prompt import Prompt
from rich.align import Align

# Import PeachBot Core Modules
try:
    from configs.deploy_config import load_env
    from launcher.run_kg import load_kg
    from launcher.run_core import run_core
    from launcher.run_fila import run as run_fila
    from launcher.run_edge import run as run_edge
except ImportError as e:
    print(f"Error: Missing dependency or module: {e}")
    sys.exit(1)

VERSION = "2.1.0"
SCREEN_WIDTH = 105
SCREEN_HEIGHT = 32

class PeachBotSystem:
    def __init__(self):
        self.console = Console(width=SCREEN_WIDTH, height=SCREEN_HEIGHT)
        self.start_time = None
        # Load environment configuration
        try:
            self.config = load_env("environments/dev.env")
        except Exception:
            self.config = {"ENV": "DEV_FALLBACK"}
            
        self.hardware = self.get_hardware()

    def set_window_size(self):
        """Standardizes terminal window dimensions."""
        if os.name == "nt":
            os.system(f'mode con: cols={SCREEN_WIDTH} lines={SCREEN_HEIGHT}')
        else:
            sys.stdout.write(f"\x1b[8;{SCREEN_HEIGHT};{SCREEN_WIDTH}t")
            sys.stdout.flush()

    def get_hardware(self):
        cpu = platform.processor()
        return {
            "OS": platform.system(),
            "ARCH": platform.machine(),
            "CPU": cpu[:35] + "..." if len(cpu) > 35 else cpu
        }

    def build_header(self):
        uptime = str(datetime.now() - self.start_time).split(".")[0] if self.start_time else "0:00:00"
        header = Table.grid(expand=True)
        header.add_column(justify="left")
        header.add_column(justify="right")

        header.add_row(
            f"[bold magenta]PEACHBOT FRAMEWORK[/] [white]v{VERSION}[/]",
            f"[cyan]{datetime.now().strftime('%H:%M:%S')}[/]"
        )
        header.add_row(
            "[yellow]Developed by Swapin Vidya[/]",
            f"[green]UPTIME: {uptime}[/]"
        )
        return Panel(header, box=box.DOUBLE, border_style="magenta")

    def build_system_info(self):
        table = Table.grid(padding=(0, 1))
        table.add_column(style="bold white", width=12)
        table.add_column(style="cyan")

        table.add_row("ENV", str(self.config.get("ENV", "UNKNOWN")))
        table.add_row("MODE", "EDGE_DEPLOY")
        table.add_row("OS", self.hardware["OS"])
        table.add_row("ARCH", self.hardware["ARCH"])
        table.add_row("CPU", self.hardware["CPU"])
        return Panel(table, title="[bold white]SYSTEM INFO[/]", border_style="cyan", padding=(1, 2))

    def show_splash(self):
        self.set_window_size()
        self.console.clear()
        banner = (
                "[bold magenta]"
                "██████╗ ███████╗ █████╗  ██████╗██╗  ██╗██████╗  ██████╗ ████████╗\n"
                "██╔══██╗██╔════╝██╔══██╗██╔════╝██║  ██║██╔══██╗██╔═══██╗╚══██╔══╝\n"
                "██████╔╝█████╗  ███████║██║     ███████║██████╔╝██║   ██║   ██║   \n"
                "██╔═══╝ ██╔══╝  ██╔══██║██║     ██╔══██║██╔══██╗██║   ██║   ██║   \n"
                "██║     ███████╗██║  ██║╚██████╗██║  ██║██████╔╝╚██████╔╝   ██║   \n"
                "╚═╝     ╚══════╝╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝╚═════╝  ╚═════╝    ╚═╝   "
                "[/]"
            )
        self.console.print("\n")
        self.console.print(Align.center(Panel(banner, border_style="magenta", padding=(1, 5))))
        self.console.print("[yellow]PeachBot Research & Innovation[/]", justify="center")
        self.console.print("\n")

        with Progress(
            SpinnerColumn(),
            TextColumn("[cyan]{task.description}"),
            BarColumn(style="grey35", complete_style="magenta"),
            console=self.console,
            transient=True
        ) as progress:
            task = progress.add_task("Booting PeachBot Neural Core...", total=100)
            while not progress.finished:
                time.sleep(0.01)
                progress.update(task, advance=2)

    def menu(self):
        menu_table = Table(show_header=False, box=box.ROUNDED, border_style="cyan", width=40)
        menu_table.add_row("[bold green]1[/] Run Framework System")
        menu_table.add_row("[bold yellow]2[/] Setup / Configuration")
        menu_table.add_row("[bold red]3[/] Exit PeachBot")

        self.console.print("\n")
        self.console.print(Align.center(Panel(menu_table, title="[bold white]MAIN MENU[/]")))
        return Prompt.ask("\n[bold cyan]Select Choice[/]", choices=["1", "2", "3"], default="1")

    def run_dashboard(self):
        self.start_time = datetime.now()
        
        # Initialize Knowledge Graph
        with self.console.status("[bold yellow]Loading Knowledge Graph..."):
            kg = load_kg(self.config)

        layout = Layout()
        layout.split_column(
            Layout(name="header", size=5),
            Layout(name="body", ratio=1),
            Layout(name="footer", size=3)
        )
        layout["body"].split_row(
            Layout(name="telemetry", ratio=2),
            Layout(name="info", ratio=1)
        )

        with Live(layout, refresh_per_second=4, screen=True):
            try:
                while True:
                    try:
                        # 1. Fetch Dynamic Data from Launcher
                        fila = run_fila(self.config)

                        # 2. Build Telemetry Table
                        table = Table(box=box.SIMPLE, expand=True, border_style="magenta")
                        table.add_column("NODE ID", style="bold cyan")
                        table.add_column("VALUE", justify="right")
                        table.add_column("DECISION", justify="center", style="yellow")
                        table.add_column("STATUS", justify="center")

                        for i, node in enumerate(["ALPHA", "BRAVO", "CHARLIE"]):
                            # Simulate/Fetch live signal
                            val = round(1.0 + i * 0.3 + (time.time() % 1.5), 2)
                            
                            # 3. Core Processing
                            state = run_core({"signal": "bio", "value": val}, kg, self.config)
                            edge = run_edge(state, fila, self.config)

                            status = "[bold green]OK[/]" if val <= 1.8 else "[bold red]ANOMALY[/]"
                            table.add_row(f"PB-{node}", f"{val:.2f}", str(edge.get("decision", "N/A")), status)

                        # 4. Update UI Components
                        layout["header"].update(self.build_header())
                        layout["telemetry"].update(Panel(table, title="[bold white]LIVE TELEMETRY[/]", border_style="magenta", padding=(1, 1)))
                        layout["info"].update(self.build_system_info())
                        layout["footer"].update(Panel(Align.center("[italic dim]Monitoring Active | Press CTRL+C to return to menu[/]"), border_style="cyan"))

                    except Exception as loop_error:
                        # Prevent the UI from crashing if run_core/run_edge fails momentarily
                        layout["footer"].update(Panel(f"[bold red]ERROR: {loop_error}[/]", border_style="red"))

                    time.sleep(0.4)

            except KeyboardInterrupt:
                pass

    def execute(self):
        self.show_splash()
        while True:
            choice = self.menu()
            if choice == "1":
                self.run_dashboard()
                self.console.clear()
                self.show_splash()
            elif choice == "2":
                self.console.print("\n[bold yellow][!] Setup Mode Active: No changes detected.[/]")
                time.sleep(1.5)
                self.console.clear()
                self.show_splash()
            elif choice == "3":
                self.console.print("\n[bold red]System De-synchronized. Goodbye.[/]")
                break

if __name__ == "__main__":
    try:
        app = PeachBotSystem()
        app.execute()
    except Exception as fatal:
        print(f"FATAL SYSTEM ERROR: {fatal}")