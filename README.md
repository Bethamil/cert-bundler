# Certificate Bundle Script

A Python script that processes all `.pem` and `.crt` certificate files in a directory, resolves their complete certificate chains using `cert-chain-resolver`, and saves the bundled certificates in a `bundles` subdirectory.

## Prerequisites

- **Python 3.13+**: This project requires Python 3.13 or higher
- **uv**: Fast Python package installer and resolver (optional but recommended)

## Installation

This project uses `uv` for dependency management. If you don't have `uv` installed:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Install project dependencies (this will automatically install `cert-chain-resolver`):

```bash
uv sync
```

The `cert-chain-resolver` tool will be installed automatically as a dependency and will be available when running the script with `uv run`.

## Usage

Run the script with a directory containing `.pem` or `.crt` files:

```bash
uv run main.py /path/to/your/certificates/
```

Or process the current directory:
```bash
uv run main.py
```

You can also run it directly with Python:
```bash
python main.py /path/to/your/certificates/
```

### Appending a Root Certificate

Some clients require the full chain including the root certificate. Use `--root-cert` to append a root CA certificate to every bundle:

```bash
uv run main.py /path/to/your/certificates/ --root-cert /path/to/root-ca.pem
```

The root certificate is appended after the resolved chain, resulting in a complete leaf → intermediates → root bundle.

### Example

Given a directory structure:
```
certificates/
├── cert1.pem
├── cert2.pem
└── server.crt
```

Running:
```bash
uv run main.py certificates/
```

Will produce:
```
certificates/
├── cert1.pem
├── cert2.pem
├── server.crt
└── bundles/
    ├── cert1.bundle.pem
    ├── cert2.bundle.pem
    └── server.bundle.crt
```

## How It Works

1. **Scans directory**: Finds all `.pem` and `.crt` files in the specified folder
2. **Resolves chains**: Uses `cert-chain-resolver` to resolve the complete certificate chain for each certificate
3. **Appends root** *(optional)*: If `--root-cert` is provided, appends the root certificate to each bundle
4. **Saves bundles**: Creates a `bundles/` subdirectory and saves bundled certificates with `.bundle.pem` or `.bundle.crt` extension (matching the original file extension)
5. **Skips existing**: Automatically skips files that already have `.bundle.pem` or `.bundle.crt` in their name

## Command Reference

```bash
# Process specific folder
uv run main.py <folder-path>

# Process current directory
uv run main.py

# Append a root certificate to every bundle
uv run main.py <folder-path> --root-cert <root-cert-file>

# Show help
uv run main.py --help
```

## Error Handling

The script handles common errors:
- Missing `cert-chain-resolver` tool
- Invalid or unprocessable certificate files
- Non-existent directories
- Missing `.pem` or `.crt` files

Error messages are displayed with appropriate symbols (✓ for success, ✗ for errors).

## Project Structure

```
.
├── main.py              # Main script
├── pyproject.toml       # Project configuration
└── README.md           # This file
```

