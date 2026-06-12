import os
import io
import logging
import pdfplumber
import pypdf

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def clean_extracted_text(text: str) -> str:
    """
    Cleans raw extracted text by removing null bytes, standardizing whitespace, 
    and resolving encoding oddities.
    """
    if not text:
        return ""
    # Remove null bytes
    text = text.replace("\x00", " ")
    # Normalize line breaks and spaces
    lines = [line.strip() for line in text.splitlines()]
    # Filter out empty lines and join
    cleaned_text = "\n".join([line for line in lines if line])
    return cleaned_text

def extract_text_from_pdf(file_source) -> dict:
    """
    Extracts text from a PDF file path or a file-like bytes stream (e.g., Streamlit UploadedFile).
    
    Tries extraction using `pdfplumber` first, then falls back to `pypdf` if an error occurs.
    
    Parameters:
        file_source (str or bytes-like): File path or open file/BytesIO object.
        
    Returns:
        dict: A dictionary containing:
            - "success" (bool): True if extraction succeeded, False otherwise.
            - "text" (str): The cleaned text extracted.
            - "pages" (int): The number of pages processed.
            - "error" (str): Error message if any, or None.
            - "method" (str): The library used for successful extraction ('pdfplumber' or 'pypdf').
    """
    text_content = []
    num_pages = 0
    error_msg = None
    extraction_method = None

    # Handle file-like object vs file path
    is_bytes = isinstance(file_source, (bytes, io.BytesIO)) or hasattr(file_source, "read")
    
    # --- Try pdfplumber first ---
    try:
        if is_bytes:
            # If it's a file-like stream, reset pointer just in case
            if hasattr(file_source, "seek"):
                file_source.seek(0)
            pdf_doc = pdfplumber.open(file_source)
        else:
            pdf_doc = pdfplumber.open(file_source)
            
        with pdf_doc as pdf:
            num_pages = len(pdf.pages)
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_content.append(page_text)
                    
        extracted_str = "".join(text_content).strip()
        if extracted_str:
            logger.info(f"Successfully extracted text using pdfplumber ({num_pages} pages).")
            return {
                "success": True,
                "text": clean_extracted_text(extracted_str),
                "pages": num_pages,
                "error": None,
                "method": "pdfplumber"
            }
        else:
            logger.warning("pdfplumber returned empty text. Attempting fallback to pypdf.")
    except Exception as e:
        logger.warning(f"pdfplumber extraction failed: {str(e)}. Attempting fallback to pypdf.")
        error_msg = f"pdfplumber error: {str(e)}"

    # --- Fallback to pypdf ---
    try:
        if is_bytes:
            if hasattr(file_source, "seek"):
                file_source.seek(0)
            # Wrap bytes in BytesIO if it is raw bytes
            stream = file_source if hasattr(file_source, "read") else io.BytesIO(file_source)
            reader = pypdf.PdfReader(stream)
        else:
            reader = pypdf.PdfReader(file_source)
            
        num_pages = len(reader.pages)
        text_content = []
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_content.append(page_text)
                
        extracted_str = "".join(text_content).strip()
        if extracted_str:
            logger.info(f"Successfully extracted text using pypdf fallback ({num_pages} pages).")
            return {
                "success": True,
                "text": clean_extracted_text(extracted_str),
                "pages": num_pages,
                "error": None,
                "method": "pypdf"
            }
        else:
            logger.error("pypdf extraction returned empty text.")
            error_msg = f"{error_msg} | pypdf returned empty text." if error_msg else "pypdf returned empty text."
    except Exception as e:
        logger.error(f"pypdf fallback extraction failed: {str(e)}")
        error_msg = f"{error_msg} | pypdf error: {str(e)}" if error_msg else f"pypdf error: {str(e)}"

    return {
        "success": False,
        "text": "",
        "pages": 0,
        "error": f"Failed to parse PDF. File may be corrupted or contains unextractable content. Details: {error_msg}",
        "method": None
    }
