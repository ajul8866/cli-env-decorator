"""Interactive selection of environment variables to display."""

from __future__ import annotations

from typing import Dict, List

from .io import IO


class Selector:
    """Handles interactive selection of environment variables."""

    def __init__(self, io: IO) -> None:
        """Initialize the selector.

        Args:
            io: An IO instance for user input/output.
        """
        self._io = io

    def select(self, items: List[str]) -> List[str]:
        """Prompt the user to select items from a list.

        Args:
            items: A list of items to choose from.

        Returns:
            A list of selected items.
        """
        # Ensure items are unique for display
        unique_items = sorted(list(set(items)))
        if not unique_items:
            self._io.error("No environment variables found to select.")
            return []

        self._io.write("Select environment variables to display (space to select, enter to confirm):\n")
        for i, item in enumerate(unique_items):
            self._io.write(f"  [{i + 1}] {item}")

        # Simple text input for selection, e.g., "1 3 5"
        selection_input = self._io.ask("Enter numbers separated by spaces: ")

        selected_indices = []
        if selection_input:
            try:
                # Convert input string to a list of integers
                selected_indices = [
                    int(num.strip()) - 1
                    for num in selection_input.split()
                    if num.strip().isdigit()
                ]
            except ValueError:
                self._io.error("Invalid input. Please enter numbers separated by spaces.")
                return self.select(items)  # Re-prompt on invalid input

        selected_items = []
        for index in selected_indices:
            if 0 <= index < len(unique_items):
                selected_items.append(unique_items[index])
            else:
                self._io.warn(f"Selection {index + 1} is out of range.")

        if not selected_items:
            self._io.warn("No items were selected.")
            return [] # Return empty list if nothing was selected

        return selected_items

    def prompt_for_groups(self, env_vars: Dict[str, str]) -> Dict[str, str]:
        """Prompt the user to select from .NET-style grouped variables.

        This method displays the groups found (e.g., 'ConnectionStrings')
        and allows the user to select a group to display all its keys.

        Args:
            env_vars: A dictionary of all environment variables.

        Returns:
            A dictionary of selected environment variables.
        """
        groups = {}
        for key in env_vars:
            if ":" in key:
                group_name = key.split(":")[0]
                groups.setdefault(group_name, []).append(key)

        if not groups:
            self._io.warn("No grouped environment variables found.")
            return {}

        self._io.write("\nFound variable groups:")
        for i, group_name in enumerate(sorted(groups.keys())):
            self._io.write(f"  [{i + 1}] {group_name}")

        selection_input = self._io.ask("Enter group number to select all its keys: ")

        selected_group_name = None
        try:
            if selection_input.isdigit():
                group_index = int(selection_input) - 1
                if 0 <= group_index < len(groups):
                    selected_group_name = sorted(groups.keys())[group_index]
        except ValueError:
            self._io.error("Invalid input.")
            return {}

        if not selected_group_name:
            self._io.warn("No group selected.")
            return {}

        selected_vars = {
            key: env_vars[key] for key in groups[selected_group_name]
        }

        self._io.success(f"Selected group '{selected_group_name}' with {len(selected_vars)} variables.")
        return selected_vars
