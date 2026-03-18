#!/usr/bin/env python3
"""
Script to bundle certificates using cert-chain-resolver.

For each .pem or .crt file in a folder, resolves the certificate chain and saves
the bundle in a 'bundles' subdirectory within the same folder.
"""

import argparse
import subprocess
import sys
from pathlib import Path


def resolve_cert_chain(input_pem: Path, output_pem: Path, root_cert: Path | None = None) -> bool:
    """
    Resolve certificate chain using cert-chain-resolver.

    Args:
        input_pem: Path to input certificate file
        output_pem: Path to output bundle file
        root_cert: Optional path to a root certificate to append to the bundle

    Returns:
        True if successful, False otherwise
    """
    try:
        # Run cert-chain-resolver command
        result = subprocess.run(
            ['cert-chain-resolver', str(input_pem)],
            capture_output=True,
            text=True,
            check=True
        )

        chain = result.stdout

        # Append root certificate if provided
        if root_cert is not None:
            root_pem = root_cert.read_text()
            if not chain.endswith('\n'):
                chain += '\n'
            chain += root_pem

        # Write output to bundle file
        output_pem.write_text(chain)
        suffix = f" (+ root: {root_cert.name})" if root_cert else ""
        print(f"✓ Bundled: {input_pem.name} -> bundles/{output_pem.name}{suffix}")
        return True

    except subprocess.CalledProcessError as e:
        print(f"✗ Error processing {input_pem.name}: {e.stderr}", file=sys.stderr)
        return False
    except FileNotFoundError:
        print("✗ Error: cert-chain-resolver not found. Please install it first.", file=sys.stderr)
        return False
    except Exception as e:
        print(f"✗ Unexpected error processing {input_pem.name}: {e}", file=sys.stderr)
        return False


def get_bundle_filename(cert_file: Path, bundles_dir: Path) -> Path:
    """
    Generate bundle filename from certificate filename.
    
    Examples:
    - cert.pem -> bundles/cert.bundle.pem
    - cert.crt -> bundles/cert.bundle.crt
    """
    stem = cert_file.stem
    extension = cert_file.suffix  # Keep original extension (.pem or .crt)
    return bundles_dir / f"{stem}.bundle{extension}"


def bundle_certificates(folder_path: Path, root_cert: Path | None = None) -> int:
    """
    Bundle all .pem and .crt files in the given folder.

    Args:
        folder_path: Path to folder containing certificates
        root_cert: Optional path to a root certificate to append to each bundle

    Returns:
        Number of successfully processed certificates
    """
    if not folder_path.exists():
        print(f"✗ Error: Folder '{folder_path}' does not exist.", file=sys.stderr)
        return 0

    if not folder_path.is_dir():
        print(f"✗ Error: '{folder_path}' is not a directory.", file=sys.stderr)
        return 0

    if root_cert is not None:
        if not root_cert.exists():
            print(f"✗ Error: Root certificate '{root_cert}' does not exist.", file=sys.stderr)
            return 0
        if not root_cert.is_file():
            print(f"✗ Error: Root certificate '{root_cert}' is not a file.", file=sys.stderr)
            return 0

    # Find all .pem and .crt files
    pem_files = list(folder_path.glob("*.pem"))
    crt_files = list(folder_path.glob("*.crt"))
    cert_files = pem_files + crt_files

    if not cert_files:
        print(f"ℹ No .pem or .crt files found in '{folder_path}'")
        return 0

    # Create bundles directory
    bundles_dir = folder_path / "bundles"
    bundles_dir.mkdir(exist_ok=True)

    print(f"Found {len(cert_files)} certificate file(s) in '{folder_path}'")
    print(f"Bundles will be saved to: {bundles_dir}")
    if root_cert:
        print(f"Root certificate: {root_cert}")
    print()

    success_count = 0
    for cert_file in cert_files:
        # Skip bundle files (avoid re-processing)
        if '.bundle.pem' in cert_file.name or '.bundle.crt' in cert_file.name:
            continue

        bundle_file = get_bundle_filename(cert_file, bundles_dir)
        if resolve_cert_chain(cert_file, bundle_file, root_cert):
            success_count += 1

    print()
    print(f"Successfully bundled {success_count} out of {len(cert_files)} certificate(s)")
    return success_count


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Bundle certificates using cert-chain-resolver",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                                      # Process current directory
  %(prog)s /path/to/your/certificates/
  %(prog)s /path/to/certs/ --root-cert /path/to/root.pem
        """
    )
    parser.add_argument(
        'folder',
        type=Path,
        nargs='?',
        default=Path('.'),
        help='Folder containing certificate files (.pem or .crt). Defaults to current directory.'
    )
    parser.add_argument(
        '--root-cert',
        type=Path,
        default=None,
        metavar='FILE',
        help='Path to a root certificate (.pem or .crt) to append to each bundle.'
    )

    args = parser.parse_args()

    # Resolve to absolute path
    folder_path = args.folder.resolve()
    root_cert = args.root_cert.resolve() if args.root_cert else None
    success_count = bundle_certificates(folder_path, root_cert)
    sys.exit(0 if success_count > 0 else 1)


if __name__ == '__main__':
    main()
