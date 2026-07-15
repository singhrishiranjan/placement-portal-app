import filetype
import docx
import pdfplumber
import zipfile

class ResumeParser:
    """
    Service to normalize various resume formats into clean, searchable plain text.
    """

    @staticmethod
    def detect_file_type(file_path):
        with open(file_path, 'rb') as file_obj:
            detected = filetype.guess(file_obj.read(261))

        if detected is None:
            if zipfile.is_zipfile(file_path):
                return ResumeParser._detect_zip_document_type(file_path)

            raise ValueError("Unable to detect file type")

        if detected.extension.lower() == 'zip':
            if zipfile.is_zipfile(file_path):
                return ResumeParser._detect_zip_document_type(file_path)

        return detected.extension.lower()

    @staticmethod
    def _detect_zip_document_type(file_path):
        with zipfile.ZipFile(file_path) as archive:
            names = set(archive.namelist())

        if 'word/document.xml' in names:
            return 'docx'

        raise ValueError("Unsupported zip-based document format")
    
    @staticmethod
    def extract_text(file_path, file_type=None):
        if file_type is None:
            file_type = ResumeParser.detect_file_type(file_path)

        file_type = file_type.lower().lstrip('.')

        if file_type == 'docx':
            return ResumeParser._parse_docx(file_path)
        elif file_type == 'pdf':
            return ResumeParser._parse_pdf(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_type}")

    @staticmethod
    def _parse_docx(path):
        doc = docx.Document(path)
        text = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                text.append(" | ".join([cell.text for cell in row.cells]))
        return "\n".join(text)

    @staticmethod
    def _parse_pdf(path):
        text = []
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text.append(page_text)
        return "\n".join(text)