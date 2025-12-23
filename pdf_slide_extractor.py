#!/usr/bin/env python3
"""
PDF Slide Extractor
Extracts specific slides from multiple PDFs and consolidates them into one document.
"""

import os
import sys
from pypdf import PdfReader, PdfWriter
from pathlib import Path


def list_pdfs_in_directory(directory="."):
    """Find all PDF files in the specified directory."""
    pdf_files = list(Path(directory).glob("*.pdf"))
    return sorted(pdf_files)


def get_pdf_info(pdf_path):
    """Get information about a PDF file."""
    try:
        reader = PdfReader(pdf_path)
        return {
            'path': pdf_path,
            'pages': len(reader.pages),
            'valid': True
        }
    except Exception as e:
        return {
            'path': pdf_path,
            'pages': 0,
            'valid': False,
            'error': str(e)
        }


def parse_page_selection(selection_str, max_pages):
    """
    Parse page selection string like "1,3,5-7,10" into list of page numbers.
    Returns 0-indexed page numbers.
    """
    pages = set()
    
    # Handle "all" keyword
    if selection_str.strip().lower() == "all":
        return list(range(max_pages))
    
    parts = selection_str.split(',')
    for part in parts:
        part = part.strip()
        if '-' in part:
            # Range like "5-7"
            try:
                start, end = part.split('-')
                start = int(start.strip())
                end = int(end.strip())
                # Convert to 0-indexed
                for i in range(start - 1, end):
                    if 0 <= i < max_pages:
                        pages.add(i)
            except ValueError:
                print(f"Warning: Invalid range '{part}', skipping")
        else:
            # Single page
            try:
                page_num = int(part.strip())
                # Convert to 0-indexed
                if 1 <= page_num <= max_pages:
                    pages.add(page_num - 1)
            except ValueError:
                print(f"Warning: Invalid page number '{part}', skipping")
    
    return sorted(list(pages))


def interactive_mode(pdf_files):
    """Interactive mode to select pages from each PDF."""
    selections = {}
    
    print("\n" + "="*60)
    print("INTERACTIVE MODE")
    print("="*60)
    print("\nFor each PDF, enter the pages you want to extract.")
    print("Format: 1,3,5-7,10  (or 'all' for all pages, or 'skip' to skip)")
    print("="*60 + "\n")
    
    for pdf_path in pdf_files:
        info = get_pdf_info(pdf_path)
        
        if not info['valid']:
            print(f"❌ {pdf_path.name}: ERROR - {info['error']}")
            continue
        
        print(f"\n📄 {pdf_path.name}")
        print(f"   Total pages: {info['pages']}")
        
        while True:
            selection = input(f"   Select pages (1-{info['pages']}): ").strip()
            
            if selection.lower() == 'skip':
                print("   ⏭️  Skipped")
                break
            
            pages = parse_page_selection(selection, info['pages'])
            
            if pages:
                selections[pdf_path] = pages
                print(f"   ✓ Selected {len(pages)} page(s): {[p+1 for p in pages]}")
                break
            else:
                print("   ⚠️  No valid pages selected. Try again or enter 'skip'.")
    
    return selections


def batch_mode(pdf_files, config_file):
    """Batch mode using a configuration file."""
    selections = {}
    
    print(f"\nReading configuration from: {config_file}")
    
    try:
        with open(config_file, 'r') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                
                # Skip empty lines and comments
                if not line or line.startswith('#'):
                    continue
                
                # Parse line: "filename.pdf: 1,3,5-7"
                if ':' not in line:
                    print(f"Warning: Line {line_num} invalid format, skipping")
                    continue
                
                filename, pages_str = line.split(':', 1)
                filename = filename.strip()
                pages_str = pages_str.strip()
                
                # Find matching PDF file
                pdf_path = None
                for pdf in pdf_files:
                    if pdf.name == filename:
                        pdf_path = pdf
                        break
                
                if not pdf_path:
                    print(f"Warning: PDF '{filename}' not found, skipping")
                    continue
                
                # Get page count and parse selection
                info = get_pdf_info(pdf_path)
                if not info['valid']:
                    print(f"Warning: Cannot read '{filename}', skipping")
                    continue
                
                pages = parse_page_selection(pages_str, info['pages'])
                if pages:
                    selections[pdf_path] = pages
                    print(f"✓ {filename}: {len(pages)} page(s)")
    
    except FileNotFoundError:
        print(f"Error: Configuration file '{config_file}' not found")
        sys.exit(1)
    
    return selections


def extract_and_merge(selections, output_file):
    """Extract selected pages and merge into output PDF."""
    writer = PdfWriter()
    total_pages = 0
    
    print("\n" + "="*60)
    print("EXTRACTING PAGES")
    print("="*60)
    
    for pdf_path, page_numbers in selections.items():
        reader = PdfReader(pdf_path)
        print(f"\n📄 {pdf_path.name}")
        
        for page_num in page_numbers:
            writer.add_page(reader.pages[page_num])
            total_pages += 1
            print(f"   ✓ Page {page_num + 1}")
    
    # Write output
    with open(output_file, 'wb') as output:
        writer.write(output)
    
    print("\n" + "="*60)
    print(f"✅ SUCCESS!")
    print(f"   Extracted {total_pages} page(s) from {len(selections)} PDF(s)")
    print(f"   Output: {output_file}")
    print("="*60 + "\n")


def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Extract specific slides from PDFs and consolidate them.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode (default)
  python pdf_slide_extractor.py
  
  # Specify PDF directory
  python pdf_slide_extractor.py --dir ./presentations
  
  # Batch mode with config file
  python pdf_slide_extractor.py --config selections.txt
  
  # Custom output filename
  python pdf_slide_extractor.py --output my_slides.pdf

Config file format (selections.txt):
  # Lines starting with # are comments
  presentation1.pdf: 1,3,5-7
  presentation2.pdf: all
  presentation3.pdf: 2,4,10-15
        """
    )
    
    parser.add_argument('--dir', default='.', 
                        help='Directory containing PDF files (default: current directory)')
    parser.add_argument('--config', 
                        help='Configuration file for batch mode')
    parser.add_argument('--output', default='consolidated_slides.pdf',
                        help='Output PDF filename (default: consolidated_slides.pdf)')
    
    args = parser.parse_args()
    
    # Find PDF files
    print("Searching for PDF files...")
    pdf_files = list_pdfs_in_directory(args.dir)
    
    if not pdf_files:
        print(f"No PDF files found in '{args.dir}'")
        sys.exit(1)
    
    print(f"Found {len(pdf_files)} PDF file(s):\n")
    for pdf in pdf_files:
        info = get_pdf_info(pdf)
        if info['valid']:
            print(f"  ✓ {pdf.name} ({info['pages']} pages)")
        else:
            print(f"  ❌ {pdf.name} (ERROR: {info['error']})")
    
    # Get selections
    if args.config:
        selections = batch_mode(pdf_files, args.config)
    else:
        selections = interactive_mode(pdf_files)
    
    if not selections:
        print("\n⚠️  No pages selected. Exiting.")
        sys.exit(0)
    
    # Extract and merge
    extract_and_merge(selections, args.output)


if __name__ == '__main__':
    main()
