import logging
import pdfplumber

def check_pdf_type(pdf_file):
    """Peeks at the PDF pages to check if they contain selectable digital text."""
    try:
        with pdfplumber.open(pdf_file) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text and text.strip():
                    return "digital"
        return "scanned"
    except Exception as e:
        logging.error(f"Error classifying file {pdf_file.name}: {e}")
        return "scanned"

def extract_pdf_data(pdf_file):    
    if not pdf_file.exists():
        logging.error(f"Error: File not found at {pdf_file}")
        return None

    extracted_data = []
    try:
        with pdfplumber.open(pdf_file) as pdf:
            logging.info(f"--- Processing: {pdf_file.name} ({len(pdf.pages)} pages) ---")
            for index, page in enumerate(pdf.pages):
                page_num = index + 1
                try:
                    text = page.extract_text()
                    content = text if text else ""
                except Exception as page_err:
                    logging.error(f"Failed to extract text from page {page_num}: {page_err}")
                    content = ""

                extracted_data.append({
                    "page": page_num,
                    "content": content
                })
        return extracted_data
    except Exception as e:
        logging.error(f"Fatal error opening or processing PDF: {e}")
        return None
