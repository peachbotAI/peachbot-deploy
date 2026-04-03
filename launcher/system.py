import os
import sys
import time
import platform
import random
from datetime import datetime

from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
from collections import deque
# 
from rich.table import Table
from rich.live import Live
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn
from rich import box
from rich.prompt import Prompt
from rich.align import Align

from src.signal.generator import SignalGenerator

# Import PeachBot Core Modules
try:
    from configs.deploy_config import load_env
    from launcher.run_kg import load_kg
    from launcher.run_core import run_core
    from launcher.run_fila import run as run_fila
    from launcher.run_edge import run as run_edge
    from src.utils.logger import log_cycle, log_anomaly, log_event
    from src.utils.replay import parse_runtime_log, group_by_cycle
    from configs.system_config import load_system_config
except ImportError as e:
    print(f"Error: Missing dependency or module: {e}")
    sys.exit(1)



VERSION = "3.1.0"
SCREEN_WIDTH = 105
SCREEN_HEIGHT = 32

class PeachBotSystem:
    def __init__(self):
        self.console = Console(width=SCREEN_WIDTH, height=SCREEN_HEIGHT)
        self.start_time = None

        # ---------- LOAD ENV CONFIG ----------
        self.config = load_env("environments/dev.env")

        # ---------- LOAD SYSTEM CONFIG (STRICT) ----------
        self.sys_config = load_system_config()

        # ---------- VALIDATE REQUIRED CONFIG ----------
        required_keys = ["NODES", "DASHBOARD", "ANOMALY", "SEVERITY"]

        for key in required_keys:
            if key not in self.sys_config:
                raise RuntimeError(f"[CONFIG ERROR] Missing required section: {key}")

        # ---------- HARDWARE ----------
        self.hardware = self.get_hardware()

        # ---------- EXTRACT CONFIG ----------
        dashboard_cfg = self.sys_config["DASHBOARD"]
        anomaly_cfg = self.sys_config["ANOMALY"]
        nodes_cfg = self.sys_config["NODES"]
        severity_cfg = self.sys_config["SEVERITY"]

        # ---------- VALIDATE NODE CONFIG ----------
        if not nodes_cfg:
            raise RuntimeError("[CONFIG ERROR] NODES section is empty")

        for node, cfg in nodes_cfg.items():
            if "threshold" not in cfg:
                raise RuntimeError(f"[CONFIG ERROR] Missing threshold for node: {node}")

        # ---------- NODE LIST ----------
        self.nodes = list(nodes_cfg.keys())

        # ---------- NODE CONFIG ----------
        self.node_config = {
            node: {
                "threshold": float(nodes_cfg[node]["threshold"])
            }
            for node in self.nodes
        }

        # ---------- STATE BUFFERS ----------
        history_size = dashboard_cfg["history_size"]
        timeline_size = anomaly_cfg["timeline_size"]

        self.history = {
            node: deque(maxlen=history_size)
            for node in self.nodes
        }

        self.timeline = deque(maxlen=timeline_size)

        # ---------- CACHE SEVERITY ----------
        for level in ["LOW", "MEDIUM", "HIGH"]:
            if level not in severity_cfg:
                raise RuntimeError(f"[CONFIG ERROR] Missing severity level: {level}")

        self.severity = {
            "LOW": float(severity_cfg["LOW"]),
            "MEDIUM": float(severity_cfg["MEDIUM"]),
            "HIGH": float(severity_cfg["HIGH"]),
        }

        self.signal_gen = SignalGenerator(self.sys_config)

    def get_severity(self, value, threshold):
        delta = value - threshold

        if delta <= 0:
            return "OK"

        if delta <= self.severity["LOW"]:
            return "LOW"
        elif delta <= self.severity["MEDIUM"]:
            return "MEDIUM"
        else:
            return "HIGH"

    def render_graph(self, values):
        bars = "▁▂▃▄▅▆▇█"

        if not values:
            return ""

        min_v = min(values)
        max_v = max(values)

        if max_v == min_v:
            return bars[0] * len(values)

        result = ""
        for v in values:
            idx = int((v - min_v) / (max_v - min_v) * (len(bars) - 1))
            result += bars[idx]

        return result


    def build_graph_panel(self):
        table = Table(box=box.SIMPLE, expand=True)
        table.add_column("NODE", style="bold cyan")
        table.add_column("TREND", style="green")

        for node, values in self.history.items():
            graph = self.render_graph(list(values))
            table.add_row(f"PB-{node}", graph)

        return Panel(
            table,
            title="[bold white]SIGNAL TRENDS[/]",
            border_style="green",
            padding=(1, 1)
        )
    
    def build_timeline_panel(self):
        table = Table(box=box.SIMPLE, expand=True)

        table.add_column("TIME", style="dim", width=8)
        table.add_column("NODE", style="cyan")
        table.add_column("VALUE", justify="right")
        table.add_column("SEVERITY", justify="center")

        for entry in reversed(self.timeline):
            severity = entry["severity"]

            # ---------- COLOR ----------
            if severity == "LOW":
                sev_display = "[yellow]LOW[/]"
            elif severity == "MEDIUM":
                sev_display = "[bold yellow]MEDIUM[/]"
            elif severity == "HIGH":
                sev_display = "[bold red]HIGH[/]"
            else:
                sev_display = severity

            table.add_row(
                entry["time"],
                entry["node"],
                f"{entry['value']:.2f}",
                sev_display
            )

        return Panel(
            table,
            title="[bold white]ANOMALY TIMELINE[/]",
            border_style="red",
            padding=(1, 1)
        )

    def set_window_size(self):
        """Standardizes terminal window dimensions."""
        if os.name == "nt":
            os.system(f'mode con: cols={SCREEN_WIDTH} lines={SCREEN_HEIGHT}')
        else:
            sys.stdout.write(f"\x1b[8;{SCREEN_HEIGHT};{SCREEN_WIDTH}t")
            sys.stdout.flush()

    def get_hardware(self):

        cpu = platform.processor()

        # ---------- MEMORY (CROSS-PLATFORM SAFE) ----------
        total_mem = "N/A"
        avail_mem = "N/A"

        try:
            if hasattr(os, "sysconf"):  # Linux / Unix
                total_mem = os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES')
                avail_mem = os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_AVPHYS_PAGES')

            elif platform.system() == "Windows":
                import ctypes

                class MEMORYSTATUSEX(ctypes.Structure):
                    _fields_ = [
                        ("dwLength", ctypes.c_ulong),
                        ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong),
                        ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong),
                        ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong),
                        ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
                    ]

                stat = MEMORYSTATUSEX()
                stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
                ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))

                total_mem = stat.ullTotalPhys
                avail_mem = stat.ullAvailPhys

            # Convert to GB
            total_mem = f"{round(total_mem / (1024**3), 2)} GB"
            avail_mem = f"{round(avail_mem / (1024**3), 2)} GB"

        except Exception:
            total_mem = "Unavailable"
            avail_mem = "Unavailable"

        return {
            "OS": platform.system(),
            "ARCH": platform.machine(),
            "CPU": cpu[:35] + "..." if len(cpu) > 35 else cpu,
            "RAM_TOTAL": total_mem,
            "RAM_AVAILABLE": avail_mem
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
            "[yellow]For Testing and validation only[/]",
            f"[green]UPTIME: {uptime}[/]"
        )
        return Panel(header, box=box.DOUBLE, border_style="magenta")

    def build_system_info(self):
        table = Table.grid(padding=(0, 1))
        table.add_column(style="bold white", width=14)
        table.add_column(style="cyan")

        # ---------- BASIC ----------
        table.add_row("ENV", str(self.config.get("ENV", "UNKNOWN")))
        table.add_row("MODE", str(self.sys_config.get("HARDWARE", {}).get("mode", "UNKNOWN")))

        # ---------- HARDWARE ----------
        table.add_row("OS", self.hardware["OS"])
        table.add_row("ARCH", self.hardware["ARCH"])
        table.add_row("CPU", self.hardware["CPU"])

        # ---------- MEMORY ----------
        table.add_row(
            "RAM",
            f"{self.hardware.get('RAM_AVAILABLE', 'N/A')} / {self.hardware.get('RAM_TOTAL', 'N/A')}"
        )

        # ---------- SYSTEM ----------
        table.add_row("NODES", str(len(self.nodes)))
        table.add_row("REFRESH", f"{self.sys_config['DASHBOARD']['refresh_rate']} s")

        return Panel(
            table,
            title="[bold white]SYSTEM INFO[/]",
            border_style="cyan",
            padding=(1, 2)
        )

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
        menu_table.add_row("[bold cyan]2[/] Replay Logs")
        menu_table.add_row("[bold yellow]3[/] Setup / Configuration")
        menu_table.add_row("[bold red]4[/] Exit PeachBot")

        self.console.print("\n")
        self.console.print(Align.center(Panel(menu_table, title="[bold white]MAIN MENU[/]")))
        return Prompt.ask("\n[bold cyan]Select Choice[/]", choices=["1", "2", "3", "4"], default="1")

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
        # layout["body"].split_row(
        #     Layout(name="telemetry", ratio=2),
        #     Layout(name="info", ratio=1)
        # )
        # layout["body"].split_row(
        #     Layout(name="left", ratio=2),
        #     Layout(name="info", ratio=1)
        # )

        layout["body"].split_row(
            Layout(name="left", ratio=2),
            Layout(name="right", ratio=1)
        )

        layout["right"].split_column(
            Layout(name="info", ratio=2),
            Layout(name="timeline", ratio=1)
        )

        layout["left"].split_column(
            Layout(name="telemetry", ratio=2),
            Layout(name="graph", ratio=1)
        )

        with Live(layout, refresh_per_second=4, screen=True):
            try:
                refresh_rate = self.sys_config["DASHBOARD"]["refresh_rate"]

                while True:
                    try:
                        # ---------- FILA ----------
                        fila = run_fila(self.config)

                        # ---------- TABLE INIT ----------
                        table = Table(box=box.SIMPLE, expand=True, border_style="magenta")
                        table.add_column("NODE ID", style="bold cyan")
                        table.add_column("VALUE", justify="right")
                        table.add_column("DECISION", justify="center", style="yellow")
                        table.add_column("STATUS", justify="center")

                        # ---------- NODE LOOP ----------
                        for i, node in enumerate(self.nodes):

                            # ---------- SIGNAL ----------
                            val = self.signal_gen.next(i)

                            # ---------- HISTORY ----------
                            self.history[node].append(val)

                            # ---------- CORE ----------
                            state = run_core(
                                {"signal": "bio", "value": val},
                                kg,
                                self.config
                            )

                            edge = run_edge(state, fila, self.config)
                            decision = str(edge.get("decision", "N/A"))

                            # ---------- THRESHOLD ----------
                            threshold = self.node_config[node]["threshold"]

                            # ---------- SEVERITY ----------
                            severity = self.get_severity(val, threshold)

                            if severity == "OK":
                                status_display = "[bold green]OK[/]"
                            elif severity == "LOW":
                                status_display = "[yellow]LOW[/]"
                            elif severity == "MEDIUM":
                                status_display = "[bold yellow]MEDIUM[/]"
                            else:
                                status_display = "[bold red]HIGH[/]"

                            # ---------- TABLE ----------
                            table.add_row(
                                f"PB-{node}",
                                f"{val:.2f}",
                                decision,
                                status_display
                            )

                            # ---------- LOGGING ----------
                            log_cycle(node, val, decision, severity)

                            # ---------- EVENT / TIMELINE ----------
                            if severity != "OK":
                                log_anomaly(node, val)

                                self.timeline.append({
                                    "time": datetime.now().strftime("%H:%M:%S"),
                                    "node": node,
                                    "value": val,
                                    "severity": severity
                                })

                        # ---------- UI UPDATE ----------
                        layout["header"].update(self.build_header())

                        layout["telemetry"].update(
                            Panel(
                                table,
                                title="[bold white]LIVE TELEMETRY[/]",
                                border_style="magenta",
                                padding=(1, 1)
                            )
                        )

                        layout["graph"].update(self.build_graph_panel())
                        layout["info"].update(self.build_system_info())
                        layout["timeline"].update(self.build_timeline_panel())

                        layout["footer"].update(
                            Panel(
                                Align.center(
                                    "[italic dim]Monitoring Active | Press CTRL+C to return to menu[/]"
                                ),
                                border_style="cyan"
                            )
                        )

                    except Exception as loop_error:
                        layout["footer"].update(
                            Panel(f"[bold red]ERROR: {loop_error}[/]", border_style="red")
                        )

                    time.sleep(refresh_rate)

            except KeyboardInterrupt:
                pass
            
    def run_replay(self):
        self.start_time = datetime.now()

        try:
            events = parse_runtime_log("logs/runtime.log")
            cycles = group_by_cycle(events)
        except Exception as e:
            self.console.print(f"[red]Replay failed: {e}[/]")
            time.sleep(2)
            return

        layout = Layout()
        layout.split_column(
            Layout(name="header", size=5),
            Layout(name="body", ratio=1),
            Layout(name="footer", size=3)
        )

        layout["body"].split_row(
            Layout(name="left", ratio=2),
            Layout(name="info", ratio=1)
        )

        layout["left"].split_column(
            Layout(name="telemetry", ratio=2),
            Layout(name="graph", ratio=1)
        )

        with Live(layout, refresh_per_second=2, screen=True):
            try:
                for cycle in cycles:

                    table = Table(box=box.SIMPLE, expand=True, border_style="magenta")
                    table.add_column("NODE ID", style="bold cyan")
                    table.add_column("VALUE", justify="right")
                    table.add_column("DECISION", justify="center", style="yellow")
                    table.add_column("STATUS", justify="center")

                    for event in cycle:
                        node = event["node"]
                        val = event["value"]

                        self.history[node].append(val)

                        display = "[bold green]OK[/]" if event["status"] == "OK" else "[bold red]ANOMALY[/]"

                        table.add_row(
                            f"PB-{node}",
                            f"{val:.2f}",
                            event["decision"],
                            display
                        )

                    layout["header"].update(self.build_header())
                    layout["telemetry"].update(
                        Panel(table, title="[bold white]REPLAY TELEMETRY[/]", border_style="magenta")
                    )
                    layout["graph"].update(self.build_graph_panel())
                    layout["info"].update(self.build_system_info())
                    layout["footer"].update(
                        Panel(Align.center("[italic dim]Replay Mode | CTRL+C to return[/]"), border_style="cyan")
                    )

                    time.sleep(self.sys_config["REPLAY"]["speed"])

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
                self.run_replay()
                self.console.clear()
                self.show_splash()

            elif choice == "3":
                self.console.print("\n[bold yellow][!] Setup Mode Active: No changes detected.[/]")
                time.sleep(1.5)
                self.console.clear()
                self.show_splash()

            elif choice == "4":
                self.console.print("\n[bold red]System De-synchronized. Goodbye.[/]")
                break

if __name__ == "__main__":
    try:
        app = PeachBotSystem()
        app.execute()
    except Exception as fatal:
        print(f"FATAL SYSTEM ERROR: {fatal}")