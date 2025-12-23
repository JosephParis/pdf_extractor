# PDF Slide Extractor

A Python script to extract specific slides from multiple PDFs and consolidate them into a single document.

## Installation

Make sure you have Python 3 installed, then install the required package:

```bash
pip install pypdf
```

## Quick Start

### Interactive Mode (Easiest)

1. Put all your PDF files in one folder
2. Open a terminal in that folder
3. Run:
   ```bash
   python pdf_slide_extractor.py
   ```
4. The script will show each PDF and ask which pages you want
5. Enter page numbers like: `1,3,5-7,10` (or `all` for all pages)
6. Your consolidated PDF will be saved as `consolidated_slides.pdf`

### Batch Mode (Faster for many PDFs)

1. Create a configuration file (see `selections_template.txt`)
2. List which pages to extract from each PDF:
   ```
   lecture1.pdf: 1,5,10-15
   lecture2.pdf: 3,7,20
   presentation.pdf: all
   ```
3. Run:
   ```bash
   python pdf_slide_extractor.py --config selections.txt
   ```

## Usage Examples

### Basic usage (current directory)
```bash
python pdf_slide_extractor.py
```

### Specify PDF directory
```bash
python pdf_slide_extractor.py --dir ./my_presentations
```

### Batch mode with config file
```bash
python pdf_slide_extractor.py --config my_selections.txt
```

### Custom output filename
```bash
python pdf_slide_extractor.py --output important_slides.pdf
```

### Combine options
```bash
python pdf_slide_extractor.py --dir ./lectures --config selections.txt --output final.pdf
```

## Page Selection Format

When selecting pages, you can use:
- **Single pages**: `1,3,5` → pages 1, 3, and 5
- **Ranges**: `5-10` → pages 5 through 10
- **Combined**: `1,3,5-7,10` → pages 1, 3, 5, 6, 7, and 10
- **All pages**: `all` → all pages in the PDF
- **Skip**: `skip` → skip this PDF

## Configuration File Format

```
# This is a comment
filename1.pdf: 1,3,5-7
filename2.pdf: all
filename3.pdf: 2,4,10-15
```

- Lines starting with `#` are comments
- Format: `filename.pdf: page_selection`
- The filename must match exactly (including extension)

## Tips

1. **Preview PDFs first**: Look at your PDFs to know which pages you want
2. **Start simple**: Try interactive mode first to get familiar
3. **Use batch mode for repeated tasks**: Save your selections to a config file
4. **Test with a few files first**: Before processing dozens of PDFs
5. **Keep originals**: The script doesn't modify your original PDFs

## Troubleshooting

**"No PDF files found"**
- Make sure you're in the right directory, or use `--dir` to specify the folder

**"Cannot read PDF"**
- The PDF might be corrupted or password-protected
- Try opening it in a PDF viewer to verify it works

**"Invalid page number"**
- Pages are numbered starting from 1 (not 0)
- Make sure the page numbers don't exceed the PDF's page count

## Output

The script creates a single PDF with all your selected pages in order:
1. Pages from first PDF (in the order you selected)
2. Pages from second PDF (in the order you selected)
3. And so on...

Default output: `consolidated_slides.pdf`

## Need Help?

Run with `--help` to see all options:
```bash
python pdf_slide_extractor.py --help
```
