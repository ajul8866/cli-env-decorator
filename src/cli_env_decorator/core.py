import os
import signal
import sys
import time
from typing import Dict, Optional, Set

from .config import Configuration, Config
from .environment import EnvironmentVariables, EnvironmentVariablesManager
from .exceptions import CliDecoratorError, ConfigError, InvalidEnvironmentError
from .renderer import Renderer
from .terminal import Terminal
from .io import clear_line


class DecoratorCore:
    """Core logic for managing the CLI decorator lifecycle."""

    def __init__(
        self,
        config: Optional[Configuration] = None,
        terminal: Optional[Terminal] = None,
        renderer: Optional[Renderer] = None,
        env_manager: Optional[EnvironmentVariablesManager] = None,
    ):
        self._config = config or Config()
        self._terminal = terminal or Terminal()
        self._renderer = renderer or Renderer(self._terminal)
        self._env_manager = env_manager or EnvironmentVariablesManager(self._config)
        self._active_keys: Set[str] = set()
        self._env_vars: Optional[EnvironmentVariables] = None

    def start(self, env_file_path: Optional[str] = None) -> None:
        """Initialize and start the decorator."""
        try:
            self._load_environment_variables(env_file_path)
            self._setup_signal_handlers()
            self._display_initial_state()
        except ConfigError as e:
            raise CliDecoratorError(f"Configuration error: {e}") from e
        except InvalidEnvironmentError as e:
            raise CliDecoratorError(f"Environment loading failed: {e}") from e
        except CliDecoratorError as e:
            raise CliDecoratorError(f"Failed to start decorator: {e}") from e

    def stop(self) -> None:
        """Clean up and stop the decorator."""
        try:
            if self._env_vars is not None and not self._env_vars.empty:
                self._terminal.restore_cursor()
                clear_line()
                self._terminal.flush()
        finally:
            self._active_keys.clear()
            self._env_vars = None

    def update(self, changes: Dict[str, str]) -> None:
        """Update display for specific key changes."""
        if not changes:
            return
        
        try:
            self._terminal.move_to_last_line()
            clear_line()
            display_vars = self._filter_variables()
            self._renderer.render(display_vars, self._active_keys)
            self._terminal.flush()
        except Exception as e:
            self._terminal.print_error(f"Failed to update display: {e}")

    def reload_config(self) -> None:
        """Reload configuration and refresh display."""
        try:
            self._config.reload()
            self._env_vars = self._env_manager.load_from_file()
            if self._env_vars is not None and not self._env_vars.empty:
                self._terminal.move_to_last_line()
                clear_line()
                display_vars = self._filter_variables()
                self._renderer.render(display_vars, self._active_keys)
                self._terminal.flush()
        except (ConfigError, InvalidEnvironmentError) as e:
            self._terminal.print_error(f"Failed to reload configuration: {e}")

    def watch(self, poll_interval: float = 5.0) -> None:
        """Watch environment file for changes and update display."""
        if not self._env_vars or not hasattr(self._env_vars, 'path') or not self._env_vars.path:
            self._terminal.print_error("Cannot watch: no valid environment file loaded")
            return

        self._terminal.print_info(f"Watching for changes in {self._env_vars.path}...")
        last_mtime = self._get_file_mtime(self._env_vars.path)

        try:
            while True:
                time.sleep(poll_interval)
                if not self._env_vars or not self._env_vars.path:
                    break
                    
                current_mtime = self._get_file_mtime(self._env_vars.path)
                if current_mtime != last_mtime:
                    self._terminal.print_info("Environment file changed, reloading...")
                    self._load_environment_variables(self._env_vars.path)
                    self._display_initial_state()
                    last_mtime = current_mtime
        except KeyboardInterrupt:
            self._terminal.print_info("Stopping watcher...")
        except Exception as e:
            self._terminal.print_error(f"Error watching file: {e}")

    def _load_environment_variables(self, env_file_path: Optional[str] = None) -> None:
        """Load environment variables from file."""
        self._env_vars = self._env_manager.load_from_file(env_file_path)
        if self._env_vars is None:
            raise InvalidEnvironmentError("Failed to load environment variables")
        
        if self._env_vars.empty:
            self._terminal.print_warning(
                f"No displayable environment variables found in {env_file_path or 'default path'}"
            )
        else:
            self._terminal.print_info(f"Loaded {len(self._env_vars.data)} variables from {self._env_vars.path}")
            
    def _setup_signal_handlers(self) -> None:
        """Setup signal handlers for graceful shutdown."""
        for sig in (signal.SIGTERM, signal.SIGINT):
            signal.signal(sig, self._signal_handler)

    def _signal_handler(self, signum, frame) -> None:
        """Handle shutdown signals."""
        self._terminal.print_info("\nReceived shutdown signal, cleaning up...")
        self.stop()
        sys.exit(0)

    def _filter_variables(self) -> Dict[str, str]:
        """Filter variables based on configuration."""
        if self._env_vars is None:
            return {}
            
        display_vars = {}
        if not self._config.display_keys:
            display_vars = self._env_vars.data
        else:
            for key in self._config.display_keys:
                if key in self._env_vars.data:
                    display_vars[key] = self._env_vars.data[key]

        self._active_keys = set(display_vars.keys())
        return display_vars

    def _get_file_mtime(self, path: str) -> float:
        """Get file modification time safely."""
        try:
            return os.path.getmtime(path)
        except OSError:
            return -1.0

    def _display_initial_state(self) -> None:
        """Display the initial state of variables."""
        if self._env_vars is not None and not self._env_vars.empty:
            display_vars = self._filter_variables()
            self._renderer.render(display_vars, self._active_keys)
            self._terminal.flush()
