# cli-env-decorator

A CLI tool to fetch and display environment secrets from a file into terminal decoration.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

## Features

- Reads environment variables from a specified source file (e.g., .env).
- Displays selected key-value pairs in a configurable, non-intrusive footer in the terminal.
- Supports variable grouping for .NET (e.g., 'ConnectionStrings:DefaultConnection').
- Allows customization of which variables are displayed and their formatting via a config file.
