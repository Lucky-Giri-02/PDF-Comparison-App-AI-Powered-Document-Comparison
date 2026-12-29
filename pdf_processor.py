import pdfplumber
import os
from typing import Dict

class PDFProcessor:
    @staticmethod
    def extract_text_from_pdf(pdf_path: str) -> str:
        """Extract text from a PDF file on disk using pdfplumber."""
        text = ""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for i, page in enumerate(pdf.pages):
                    text += f"--- PAGE {i+1} ---\n"
                    # Extract tables explicitly
                    tables = page.extract_tables()
                    if tables:
                        for table in tables:
                            text += "[TABLE START]\n"
                            for row in table:
                                # Clean None values and join with pipe
                                clean_row = [str(cell).replace('\n', ' ') if cell else "" for cell in row]
                                text += " | ".join(clean_row) + "\n"
                            text += "[TABLE END]\n\n"
                    
                    # Extract regular text
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            return f"Error reading PDF: {e}"
            
        return text.strip()

    @staticmethod
    def process_pdfs_folder(input_folder: str = "input_pdfs") -> Dict[str, str]:
        """Process all PDFs from a folder."""
        pdf_contents = {}
        if not os.path.exists(input_folder):
            return pdf_contents
            
        for filename in os.listdir(input_folder):
            if filename.lower().endswith(".pdf"):
                pdf_path = os.path.join(input_folder, filename)
                pdf_contents[filename] = PDFProcessor.extract_text_from_pdf(pdf_path)
        return pdf_contents