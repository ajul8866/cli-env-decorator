"""Unit tests for the renderer module.

This module tests the functionality of the Renderer class, ensuring that
correctly formatted output is produced based on various inputs and
configurations.
"""

import unittest
from src.cli_env_decorator.renderer import Renderer
from src.cli_env_decorator.models import EnvEntry
from src.cli_env_decorator.defaults import DEFAULT_STYLE


class TestRenderer(unittest.TestCase):
    """Test cases for the Renderer class."""

    def setUp(self):
        """Set up a default renderer instance for testing."""
        self.renderer = Renderer()

    def test_render_with_default_style(self):
        """Tests rendering with a list of entries using default style."""
        entries = [
            EnvEntry(key='DATABASE_URL', value='postgres://user:pass@host/db'),
            EnvEntry(key='API_KEY', value='12345')
        ]
        output = self.renderer.render(entries)
        
        self.assertIn('DATABASE_URL', output)
        self.assertIn('API_KEY', output)
        self.assertIn('postgres://user:pass@host/db', output)
        self.assertIn('12345', output)
        # Check for default border characters
        self.assertIn('-' * DEFAULT_STYLE['width'], output)

    def test_render_with_empty_list(self):
        """Tests that rendering an empty list returns an empty string."""
        output = self.renderer.render([])
        self.assertEqual(output, '')

    def test_render_with_custom_style(self):
        """Tests rendering with a custom style configuration."""
        custom_style = {
            'border_char': '=',
            'width': 50,
            'key_style': {'color': 'blue'},
            'value_style': {'color': 'red'}
        }
        renderer = Renderer(style=custom_style)
        entries = [EnvEntry(key='CUSTOM_VAR', value='custom_value')]
        output = renderer.render(entries)
        
        self.assertIn('CUSTOM_VAR', output)
        self.assertIn('custom_value', output)
        # Check for custom border character and width
        self.assertIn('=' * custom_style['width'], output)
        self.assertNotIn('-' * DEFAULT_STYLE['width'], output)

    def test_render_partial_custom_style(self):
        """Tests rendering with a partial custom style, using defaults for missing parts."""
        partial_style = {'border_char': '*'}
        renderer = Renderer(style=partial_style)
        entries = [EnvEntry(key='TEST_VAR', value='test_value')]
        output = renderer.render(entries)

        self.assertIn('TEST_VAR', output)
        # Should use the custom border char
        self.assertIn('*' * DEFAULT_STYLE['width'], output)
        # Should not use the default border char
        self.assertNotIn('-' * DEFAULT_STYLE['width'], output)


if __name__ == '__main__':
    unittest.main()
