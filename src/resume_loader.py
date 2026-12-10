from langchain_community.document_loaders import PyMuPDFLoader

sample_pdf_path = "resume_test.pdf"


def load_resume_text(pdf_path: str) -> str :
    pages = PyMuPDFLoader(file_path=pdf_path).load()
    return "\n".join(page.page_content for page in pages)


if __name__ == "__main__":
    resume_text = load_resume_text("resume_test.pdf")
    print(resume_text)


