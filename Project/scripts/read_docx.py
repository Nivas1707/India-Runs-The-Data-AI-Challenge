import zipfile
import xml.etree.ElementTree as ET
import os

def read_docx(file_path):
    if not os.path.exists(file_path):
        return f"File not found: {file_path}"
    try:
        with zipfile.ZipFile(file_path) as docx:
            tree = ET.parse(docx.open('word/document.xml'))
            root = tree.getroot()
            
            # Namespace map
            ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
            
            paragraphs = []
            for paragraph in root.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'):
                texts = [node.text for node in paragraph.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t') if node.text]
                if texts:
                    paragraphs.append("".join(texts))
            return "\n".join(paragraphs)
    except Exception as e:
        return f"Error reading {file_path}: {str(e)}"

# Read and print documents
challenge_dir = "/Users/nivasp/Documents/India Runs Ai Project/India_runs_data_and_ai_challenge"
docs = ["README.docx", "job_description.docx", "redrob_signals_doc.docx", "submission_spec.docx"]

for doc in docs:
    path = os.path.join(challenge_dir, doc)
    print(f"\n=========================================\n{doc}\n=========================================")
    text = read_docx(path)
    # Print first 2000 chars or write to file
    print(text[:4000])
    if len(text) > 4000:
        print("... [TRUNCATED] ...")
        # Save full text to txt file
        out_txt = os.path.join(challenge_dir, doc.replace(".docx", ".txt"))
        with open(out_txt, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"Saved full text to {out_txt}")
