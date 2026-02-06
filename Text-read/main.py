import os
from fastapi import FastAPI, Request, UploadFile, File
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from PyPDF2 import PdfReader
from docx import Document
from pathlib import Path

app = FastAPI()

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

templates = Jinja2Templates(directory="templates")

ALLOWED_EXTENSIONS = {"txt", "pdf", "docx"}


def read_txt(path):
    return path.read_text(encoding="utf-8", errors="ignore")


def read_pdf(path):
    reader = PdfReader(str(path))
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text


def read_docx(path):
    doc = Document(str(path))
    return "\n".join(p.text for p in doc.paragraphs)


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "text": ""}
    )


@app.post("/", response_class=HTMLResponse)
async def upload_file(request: Request, file: UploadFile = File(...)):
    extracted_text = ""

    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        extracted_text = "Unsupported file type."
    else:
        file_path = UPLOAD_DIR / file.filename
        with open(file_path, "wb") as f:
            f.write(await file.read())

        if ext == "txt":
            extracted_text = read_txt(file_path)
        elif ext == "pdf":
            extracted_text = read_pdf(file_path)
        elif ext == "docx":
            extracted_text = read_docx(file_path)

    return templates.TemplateResponse(
        "index.html",
        {"request": request, "text": extracted_text}
    )
