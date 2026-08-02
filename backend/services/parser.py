import filetype
import docx
import pdfplumber
import zipfile


def detect_file_type(file_path):
    with open(file_path, 'rb') as file_obj:
        detected = filetype.guess(file_obj.read(261))

    if detected is None:
        if zipfile.is_zipfile(file_path):
            return detect_zip_document_type(file_path)
        raise ValueError('Unable to detect file type')

    file_extension = detected.extension.lower()
    if file_extension == 'zip' and zipfile.is_zipfile(file_path):
        return detect_zip_document_type(file_path)

    return file_extension


def detect_zip_document_type(file_path):
    with zipfile.ZipFile(file_path) as archive:
        names = set(archive.namelist())

    if 'word/document.xml' in names:
        return 'docx'

    raise ValueError('Unsupported zip-based document format')


def extract_text(file_path, file_type=None):
    if file_type is None:
        file_type = detect_file_type(file_path)

    file_type = file_type.lower().lstrip('.')

    if file_type == 'docx':
        return parse_docx(file_path)
    if file_type == 'pdf':
        return parse_pdf(file_path)

    raise ValueError(f'Unsupported file format: {file_type}')


def parse_docx(path):
    doc = docx.Document(path)
    text = [paragraph.text for paragraph in doc.paragraphs]
    for table in doc.tables:
        for row in table.rows:
            text.append(' | '.join(cell.text for cell in row.cells))
    return '\n'.join(text)


def parse_pdf(path):
    text = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text.append(page_text)
    return '\n'.join(text)