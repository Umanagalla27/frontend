import os
import PyPDF2
from docx import Document
import chardet
from typing import Optional

class DocumentProcessor:
    @staticmethod
    def extract_text(file_path: str) -> str:
        ext = file_path.split('.')[-1].lower()
        
        if ext == 'pdf':
            return DocumentProcessor._extract_from_pdf(file_path)
        elif ext == 'docx':
            return DocumentProcessor._extract_from_docx(file_path)
        elif ext == 'txt':
            return DocumentProcessor._extract_from_txt(file_path)
        else:
            raise ValueError(f"Unsupported document type: {ext}")

    @staticmethod
    def _extract_from_pdf(file_path: str) -> str:
        text = ""
        with open(file_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        return text

    @staticmethod
    def _extract_from_docx(file_path: str) -> str:
        doc = Document(file_path)
        return "\n".join([para.text for para in doc.paragraphs])

    @staticmethod
    def _extract_from_txt(file_path: str) -> str:
        with open(file_path, 'rb') as file:
            raw_data = file.read()
            result = chardet.detect(raw_data)
            encoding = result['encoding'] or 'utf-8'
            return raw_data.decode(encoding)

    @staticmethod
    def chunk_text(text: str, chunk_size: int = 4000) -> list[str]:
        # Simple chunking for large files to stay within token limits
        return [text[i:i + chunk_size] for i in range(0, len(text), chunk_size)]

document_processor = DocumentProcessor()
