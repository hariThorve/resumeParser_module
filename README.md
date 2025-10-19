# DocumentParser

This module provides functionality for parsing resumes and extracting relevant details from various document formats (DOCX, PDF). It is designed to help developers automate the extraction of candidate information for recruitment or HR applications.

## Features
- Parse DOCX and PDF resumes
- Extract candidate details (name, contact, education, experience, etc.)
- Organize parsed data for downstream processing


## Structure
- `DocumentParser.py`: Main logic for parsing resumes and extracting details
- `main.py`: Entry point for running the parser
- `resumes/`: Contains sample resumes for testing

## Usage
1. Place resumes in the `resumes/` directory
2. Run `main.py` to parse resumes
3. Use the frontend to upload resumes and view parsed details

## Environment Variables
- See `.sample.env` for required environment variables
- Copy `.sample.env` to `.env` and update values as needed

## Setup
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Configure environment variables
3. Run the parser:
   ```bash
   python main.py
   ```
