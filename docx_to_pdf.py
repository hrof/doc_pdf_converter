#!/usr/bin/env python3
"""
DOCX to PDF Converter
Converts all DOCX files in a specified folder to PDF format.
"""

import os
import sys
from pathlib import Path
import subprocess
import argparse

def check_libreoffice():
    """Check if LibreOffice is installed and available."""
    try:
        result = subprocess.run(['libreoffice', '--version'], 
                              capture_output=True, text=True, timeout=10)
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False

def install_libreoffice():
    """Provide instructions for installing LibreOffice."""
    print("LibreOffice is required but not found.")
    print("To install LibreOffice, run:")
    print("sudo apt update && sudo apt install libreoffice")
    print("\nAlternatively, you can install just the headless version:")
    print("sudo apt update && sudo apt install libreoffice-writer")

def convert_docx_to_pdf(input_folder, output_folder=None):
    """
    Convert all DOCX files in the input folder to PDF.
    
    Args:
        input_folder (str): Path to folder containing DOCX files
        output_folder (str): Path to output folder (optional)
    """
    input_path = Path(input_folder)
    
    # Validate input folder
    if not input_path.exists():
        print(f"Error: Input folder '{input_folder}' does not exist.")
        return False
    
    if not input_path.is_dir():
        print(f"Error: '{input_folder}' is not a directory.")
        return False
    
    # Set output folder
    if output_folder:
        output_path = Path(output_folder)
        output_path.mkdir(parents=True, exist_ok=True)
    else:
        output_path = input_path
    
    # Find all DOCX files
    docx_files = list(input_path.glob("*.docx"))
    
    if not docx_files:
        print(f"No DOCX files found in '{input_folder}'")
        return True
    
    print(f"Found {len(docx_files)} DOCX file(s) to convert...")
    
    successful_conversions = 0
    failed_conversions = 0
    
    for docx_file in docx_files:
        print(f"Converting: {docx_file.name}", end=" ... ")
        
        try:
            # Use LibreOffice to convert DOCX to PDF
            cmd = [
                'libreoffice',
                '--headless',
                '--convert-to', 'pdf',
                '--outdir', str(output_path),
                str(docx_file)
            ]
            
            result = subprocess.run(cmd, 
                                  capture_output=True, 
                                  text=True, 
                                  timeout=60)
            
            if result.returncode == 0:
                print("✓ Success")
                successful_conversions += 1
            else:
                print("✗ Failed")
                print(f"  Error: {result.stderr.strip()}")
                failed_conversions += 1
                
        except subprocess.TimeoutExpired:
            print("✗ Failed (timeout)")
            failed_conversions += 1
        except Exception as e:
            print(f"✗ Failed ({str(e)})")
            failed_conversions += 1
    
    # Summary
    print(f"\nConversion Summary:")
    print(f"  Successful: {successful_conversions}")
    print(f"  Failed: {failed_conversions}")
    print(f"  Output folder: {output_path}")
    
    return failed_conversions == 0

def main():
    parser = argparse.ArgumentParser(
        description="Convert all DOCX files in a folder to PDF",
        epilog="Example: python3 docx_to_pdf.py /path/to/docx/files"
    )
    
    parser.add_argument(
        'input_folder',
        help='Path to folder containing DOCX files'
    )
    
    parser.add_argument(
        '-o', '--output',
        help='Output folder for PDF files (default: same as input folder)',
        metavar='OUTPUT_FOLDER'
    )
    
    parser.add_argument(
        '--check-deps',
        action='store_true',
        help='Check if required dependencies are installed'
    )
    
    args = parser.parse_args()
    
    # Check dependencies if requested
    if args.check_deps:
        if check_libreoffice():
            print("✓ LibreOffice is installed and available")
            return 0
        else:
            install_libreoffice()
            return 1
    
    # Check if LibreOffice is available
    if not check_libreoffice():
        install_libreoffice()
        return 1
    
    # Convert files
    success = convert_docx_to_pdf(args.input_folder, args.output)
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
