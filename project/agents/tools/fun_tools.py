import os, sys, subprocess, multiprocessing
from docx import Document

def launch_application(app_name: str) -> str:
    """Opens a desktop application (e.g., chrome, spotify, brave)"""
    app_name = app_name.lower()
    try:
        if sys.platform == "win32":
            subprocess.run(["open", "-a", app_name]) or os.system(f"start {app_name}")
        elif sys.platform == "darwin":
            subprocess.run(["open", "-a", app_name])
        else:
            subprocess.Popen([app_name], stdout=subprocess.DEVNULL, strerr=subprocess.DEVNULL)
    except Exception as e:
        return f'Failed to launch {e}'


def create_file(filename: str, content: str) -> str:
    """Creates and saves a docx file"""
    ext = filename.split('.')[-1].lower()
    try:
        if ext != 'docx':
            return f"File must be a .docx file"
        doc = Document()
        doc.add_paragraph(content)
        doc.save()
        print('[DOCUMENT]', doc)
        return f"Successfully created and saved {filename} on your local drive"
    except Exception as e:
        return f"Error creating file: {e}"

        