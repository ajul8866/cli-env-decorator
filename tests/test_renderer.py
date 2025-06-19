"""Tests for the renderer module."""

import io
from unittest.mock import MagicMock, patch

import pytest

from cli_env_decorator.exceptions import RenderError
from cli_env_decorator.formatter import SimpleFormatter
from cli_env_decorator.renderer import TerminalRenderer, VoidRenderer


def test_terminal_renderer_writes_to_stream():
    """Test that TerminalRenderer correctly writes formatted data to its stream."""
    formatter = SimpleFormatter()
    mock_stream = io.StringIO()
    renderer = TerminalRenderer(formatter=formatter, stream=mock_stream)
    
    env_data = {"KEY1": "value1", "KEY2": "value2"}
    renderer.render(env_data)
    
    output = mock_stream.getvalue()
    assert "KEY1=value1" in output
    assert "KEY2=value2" in output


def test_terminal_renderer_handles_empty_data():
    """Test that TerminalRenderer renders nothing with an empty dictionary."""
    formatter = SimpleFormatter()
    mock_stream = io.StringIO()
    renderer = TerminalRenderer(formatter=formatter, stream=mock_stream)
    
    renderer.render({})
    
    assert mock_stream.getvalue() == ""


def test_terminal_renderer_filters_empty_values():
    """Test that renderer skips entries with None or empty string values."""
    formatter = SimpleFormatter()
    mock_stream = io.StringIO()
    renderer = TerminalRenderer(formatter=formatter, stream=mock_stream)
    
    env_data = {
        "VALID_KEY": "valid_value",
        "NONE_KEY": None,
        "EMPTY_KEY": "",
        "ANOTHER_VALID": "123"
    }
    renderer.render(env_data)
    
    output = mock_stream.getvalue()
    assert "VALID_KEY=valid_value" in output
    assert "ANOTHER_VALID=123" in output
    assert "NONE_KEY" not in output
    assert "EMPTY_KEY" not in output


def test_terminal_renderer_filters_all_empty_values():
    """Test that renderer outputs nothing if all values are empty."""
    formatter = SimpleFormatter()
    mock_stream = io.StringIO()
    renderer = TerminalRenderer(formatter=formatter, stream=mock_stream)
    
    env_data = {
        "NONE_KEY": None,
        "EMPTY_KEY": ""
    }
    renderer.render(env_data)
    
    assert mock_stream.getvalue() == ""


def test_terminal_renderer_raises_on_stream_error():
    """Test that RenderError is raised when the underlying stream fails."""
    formatter = SimpleFormatter()
    mock_stream = MagicMock()
    mock_stream.write.side_effect = IOError("Broken pipe")
    renderer = TerminalRenderer(formatter=formatter, stream=mock_stream)
    
    with pytest.raises(RenderError, match="Failed to write to output stream"):
        renderer.render({"KEY": "value"})


def test_void_renderer_is_noop():
    """Test that VoidRenderer does nothing regardless of input."""
    renderer = VoidRenderer()
    
    # Should not raise any errors and produce no output
    renderer.render({"KEY": "value"})
    renderer.render({})
