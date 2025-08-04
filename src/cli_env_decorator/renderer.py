from __future__ import annotations

import logging
from typing import Dict, List, Optional, TextIO, Tuple

from cli_env_decorator.formatter import Formatter
from cli_env_decorator.models import Config, EnvEntry

logger = logging.getLogger(__name__)


class Renderer:
    """Renders the environment variables to the terminal output."""

    def __init__(self, config: Config, output_stream: TextIO):
        """Initializes the Renderer with configuration and output stream.

        Args:
            config: The application configuration.
            output_stream: The stream to write the rendered output to.
        """
        self._config = config
        self._output_stream = output_stream
        # Formatter is now a utility class used for specific formatting tasks
        self._formatter = Formatter(config)

    def render(self, env_vars: List[EnvEntry]) -> None:
        """Renders the given environment variables based on configuration.

        This is the main entry point for rendering. It handles the logic of
        determining which rendering mode to use (grouped, flat, etc.) and
        delegates to the appropriate helper methods.

        Args:
            env_vars: A list of environment entries to render.
        """
        if not env_vars:
            return

        try:
            if self._config.footer.enabled:
                self._render_as_footer(env_vars)
            elif self._config.banner.enabled:
                self._render_as_banner(env_vars)
            else:
                # Default behavior if no specific mode is enabled: print simple list
                self._render_as_simple_list(env_vars)
        except Exception as e:
            logger.error(f"An unexpected error occurred during rendering: {e}")
            # Fallback to a simple, direct print to ensure something is shown
            self._output_stream.write(
                f"\n[cli-env-decorator] Error rendering environment:\n{e}\n"
            )

    def _render_as_footer(self, env_vars: List[EnvEntry]) -> None:
        """Renders the environment variables as a non-intrusive footer."""
        lines = self._format_lines_for_display(env_vars)
        if not lines:
            return

        # Add separator and context
        separator = self._config.footer.separator
        prefix = self._config.footer.prefix
        suffix = self._config.footer.suffix

        self._output_stream.write(separator)
        self._output_stream.write(f"\n{prefix}")
        self._output_stream.write("\n".join(lines))
        self._output_stream.write(f"{suffix}\n")
        self._output_stream.write(separator)

    def _render_as_banner(self, env_vars: List[EnvEntry]) -> None:
        """Renders the environment variables as a startup banner."""
        lines = self._format_lines_for_display(env_vars)
        if not lines:
            return

        banner_char = self._config.banner.character
        max_len = max(len(line) for line in lines)
        border = banner_char * (max_len + 4)

        self._output_stream.write(f"\n{border}\n")
        self._output_stream.write(f"{banner_char} {lines[0].ljust(max_len)} {banner_char}\n")
        for line in lines[1:]:
            self._output_stream.write(f"{banner_char} {line.ljust(max_len)} {banner_char}\n")
        self._output_stream.write(f"{border}\n\n")

    def _render_as_simple_list(self, env_vars: List[EnvEntry]) -> None:
        """Renders environment variables as a simple list with key-value pairs."""
        lines = self._format_lines_for_display(env_vars, flat=True)
        if not lines:
            return

        self._output_stream.write("\n--- Environment Variables ---\n")
        self._output_stream.write("\n".join(lines))
        self._output_stream.write("\n---------------------------\n")

    def _format_lines_for_display(self, env_vars: List[EnvEntry], flat: bool = False) -> List[str]:
        """Formats environment variables into a list of strings for display.

        This method centralizes the formatting logic. It determines whether to
        group variables based on the .NET convention or keep them flat.

        Args:
            env_vars: The list of environment entries.
            flat: If True, ignores .NET grouping and formats as a flat list.

        Returns:
            A list of formatted string lines.
        """
        if flat or not self._config.formatting.use_grouping:
            return self._format_flat(env_vars)
        else:
            return self._format_grouped(env_vars)

    def _format_flat(self, env_vars: List[EnvEntry]) -> List[str]:
        """Formats the list of environment entries as flat key=value strings.

        Args:
            env_vars: The list of environment entries.

        Returns:
            A list of formatted strings.
        """
        lines = []
        for entry in env_vars:
            # Delegate the actual string formatting to the Formatter utility
            line = self._formatter.format_entry(entry)
            if line:
                lines.append(line)
        return lines

    def _format_grouped(self, env_vars: List[EnvEntry]) -> List[str]:
        """Formats environment entries by their .NET-style group (e.g., ConnectionStrings)."""
        groups: Dict[str, List[Tuple[str, str]]] = {}
        for entry in env_vars:
            key_parts = entry.key.split(":", 1)
            group_name = key_parts[0]
            sub_key = key_parts[1] if len(key_parts) > 1 else entry.key

            # Sanitize group name
            group_name = group_name.replace("_", " ").title().strip()
            groups.setdefault(group_name, []).append((sub_key, entry.value))

        if not groups:
            return []

        # Render groups
        lines = []
        sorted_group_names = sorted(groups.keys())
        for group_name in sorted_group_names:
            lines.append(f"  {group_name}:")  # Indent group name
            sorted_pairs = sorted(groups[group_name])
            for sub_key, value in sorted_pairs:
                lines.append(f"    {sub_key}={value}")  # Indent entries
        return lines
