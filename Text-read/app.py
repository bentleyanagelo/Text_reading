import os
from flask import Flask, render_template, request
from PyPDF2 import PdfReader
from docx import Document
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "uploads"
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB limit

ALLOWED_EXTENSIONS = {"txt", "pdf", "docx"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def read_txt(path):
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception as e:
        raise ValueError(f"Error reading text file: {str(e)}")


def read_pdf(path):
    try:
        reader = PdfReader(path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text
    except Exception as e:
        raise ValueError(f"Error reading PDF file: {str(e)}")


def read_docx(path):
    try:
        doc = Document(path)
        return "\n".join(p.text for p in doc.paragraphs)
    except Exception as e:
        raise ValueError(f"Error reading DOCX file: {str(e)}")


@app.route("/", methods=["GET", "POST"])
def index():
    extracted_text = ""
    error_message = ""
    success_message = ""

    if request.method == "POST":
        file = request.files.get("file")

        if not file or file.filename == "":
            error_message = "Please select a file."
        elif not allowed_file(file.filename):
            error_message = "Invalid file type. Allowed: TXT, PDF, DOCX"
        else:
            try:
                filename = secure_filename(file.filename)
                path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
                file.save(path)

                ext = filename.rsplit(".", 1)[1].lower()
                try:
                    if ext == "txt":
                        extracted_text = read_txt(path)
                    elif ext == "pdf":
                        extracted_text = read_pdf(path)
                    elif ext == "docx":
                        extracted_text = read_docx(path)
                    success_message = f"Successfully extracted text from {filename}"
                finally:
                    # Clean up the uploaded file
                    if os.path.exists(path):
                        os.remove(path)
            except ValueError as e:
                error_message = str(e)
            except Exception as e:
                error_message = f"An unexpected error occurred: {str(e)}"

    return render_template("index.html", text=extracted_text, error=error_message, success=success_message)


if __name__ == "__main__":
    os.makedirs("uploads", exist_ok=True)
    app.run(debug=True)
