"""Interactive mode for selecting environment variables to display."""

from typing import List, Dict, Any, Tuple

from rich.console import Console
from rich.prompt import Confirm, Prompt
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

from .config import DecoratorConfig
from .environment import EnvLoader
from .renderer import Renderer
from .exceptions import InteractiveModeError


class InteractiveSelector:
    """Handles interactive selection of environment variables."""

    def __init__(self, env_loader: EnvLoader, config: DecoratorConfig, console: Console):
        """Initialize the interactive selector.
        
        Args:
            env_loader: The environment loader instance
            config: The decorator configuration
            console: The console instance for output
        """
        self.env_loader = env_loader
        self.config = config
        self.console = console
        self.renderer = Renderer(config, console)

    def run_interactive_selection(self) -> Dict[str, str]:
        """Run the interactive selection process.
        
        Returns:
            Dictionary of selected key-value pairs
            
        Raises:
            InteractiveModeError: If interactive selection fails
        """
        try:
            all_vars = self.env_loader.load_all()
            if not all_vars:
                self.console.print("\n[yellow]No environment variables found to select from.")
                return {}

            self.console.print(
                Panel(
                    Text("Interactive Variable Selection", style="bold blue"),
                    title="CLI Env Decorator"
                )
            )

            while True:
                choice = self._get_menu_choice()
                
                if choice == "select":
                    self._select_variables(all_vars)
                elif choice == "preview":
                    self._preview_selection(all_vars)
                elif choice == "apply":
                    selected_vars = self._get_selected_vars(all_vars)
                    if selected_vars:
                        return selected_vars
                    else:
                        self.console.print("[yellow]Please select at least one variable to apply.")
                elif choice == "quit":
                    return {}

        except Exception as e:
            raise InteractiveModeError(f"Interactive selection failed: {e}") from e

    def _get_menu_choice(self) -> str:
        """Get user's menu choice.
        
        Returns:
            The selected menu option
        """
        choices = ["select", "preview", "apply", "quit"]
        choice_map = {
            "1": "select",
            "2": "preview",
            "3": "apply",
            "4": "quit"
        }

        choice = Prompt.ask(
            "\n[b]What would you like to do?[/b]",
            choices=choices,
            default="select",
            show_choices=True
        )
        return choice

    def _select_variables(self, all_vars: Dict[str, Any]) -> None:
        """Display and allow selection of variables.
        
        Args:
            all_vars: Dictionary of all available environment variables
        """
        if not all_vars:
            self.console.print("[yellow]No environment variables available.")
            return

        table = Table(title="Available Environment Variables")
        table.add_column("#", style="cyan", width=4)
        table.add_column("Variable", style="green", no_wrap=True)
        table.add_column("Value", style="yellow")
        table.add_column("Selected", style="blue")

        for idx, (key, value) in enumerate(sorted(all_vars.items()), 1):
            is_selected = self._is_variable_selected(key)
            selected_mark = "✓" if is_selected else " "
            table.add_row(
                str(idx),
                key,
                str(value)[:50] + "..." if len(str(value)) > 50 else str(value),
                selected_mark
            )

        self.console.print(table)
        
        selection = Prompt.ask(
            "\nEnter variable numbers to toggle (comma-separated), or 'all'/'none':",
            default=""
        )

        if not selection:
            return

        keys = list(sorted(all_vars.keys()))
        if selection.lower() == "all":
            self.config.selected_keys = list(all_vars.keys())
            self.console.print("[green]All variables selected.")
        elif selection.lower() == "none":
            self.config.selected_keys = []
            self.console.print("[yellow]All selections cleared.")
        else:
            try:
                indices = [int(x.strip()) for x in selection.split(",")]
                for idx in indices:
                    if 1 <= idx <= len(keys):
                        key = keys[idx - 1]
                        self._toggle_variable_selection(key)
                    else:
                        self.console.print(f"[red]Invalid number: {idx}")
            except ValueError:
                self.console.print("[red]Invalid input. Please enter numbers separated by commas.")

    def _preview_selection(self, all_vars: Dict[str, Any]) -> None:
        """Preview the current selection.
        
        Args:
            all_vars: Dictionary of all available environment variables
        """
        selected_vars = self._get_selected_vars(all_vars)
        if not selected_vars:
            self.console.print("[yellow]No variables selected for preview.")
            return

        self.console.print("\n[bold]Preview of selected variables:[/bold]")
        self.renderer.render_footer(selected_vars)

    def _get_selected_vars(self, all_vars: Dict[str, Any]) -> Dict[str, str]:
        """Get the currently selected variables.
        
        Args:
            all_vars: Dictionary of all available environment variables
            
        Returns:
            Dictionary of selected key-value pairs
        """
        if not self.config.selected_keys:
            return {}
        return {
            k: str(v) for k, v in all_vars.items() 
            if k in self.config.selected_keys
        }

    def _is_variable_selected(self, key: str) -> bool:
        """Check if a variable is currently selected.
        
        Args:
            key: The variable key to check
            
        Returns:
            True if the variable is selected, False otherwise
        """
        return key in self.config.selected_keys

    def _toggle_variable_selection(self, key: str) -> None:
        """Toggle the selection state of a variable.
        
        Args:
            key: The variable key to toggle
        """
        if self._is_variable_selected(key):
            self.config.selected_keys.remove(key)
            self.console.print(f"[yellow]Deselected: {key}")
        else:
            self.config.selected_keys.append(key)
            self.console.print(f"[green]Selected: {key}")
