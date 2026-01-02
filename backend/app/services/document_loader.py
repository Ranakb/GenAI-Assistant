from pathlib import Path

def load_text_documents(folder_path: str):
    documents = []
    for file_path in Path(folder_path).glob("*.txt"):
        with open(file_path, "r", encoding="utf-8") as f:
            documents.append({
                "text": f.read(),
                "metadata": {"source": file_path.name}
            })
    return documents
