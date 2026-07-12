# AI Resume Builder System

Final semester project built with Python, Flask, Jinja2, Bootstrap, JavaScript, and SQLite.

## Features

- User signup, login, and logout
- Secure password hashing
- User dashboard
- Create, edit, preview, download, and delete resumes
- Multiple resume templates
- Dark and light theme switcher
- AI-style suggestions for summary, skills, and improvements
- SQLite database stored at `database/resume_builder.db`
- Built-in PDF export without extra PDF libraries

## How to Run

1. Open this folder in VS Code.
2. Install Python 3.10 or newer from https://www.python.org/downloads/.
   During installation, tick **Add python.exe to PATH**.
3. Confirm Python works:

```bash
python --version
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Add your Gemini API key in the same terminal:

```powershell
$env:GEMINI_API_KEY="your_api_key_here"
```

Optional: choose a different Gemini model:

```powershell
$env:GEMINI_MODEL="gemini-3.5-flash"
```

6. Run the app:

```bash
python main.py
```

7. Open the browser at:

```text
http://127.0.0.1:5000
```

The SQLite database is created automatically after running the app. You can view it in VS Code using the SQLite Viewer extension.

On Windows, you can also double-click `run_project.bat`. It installs dependencies and starts the Flask server.

## Current Status

- Styling is integrated through `templates/base.html`.
- A local Bootstrap fallback lives at `static/css/bootstrap-lite.css`, so the layout still works if the CDN is blocked.
- Custom theme styling lives at `static/css/style.css`.
- Theme toggle, mobile menu, and alert dismiss behavior live at `static/js/app.js`.
- Gemini resume generation is integrated through `ai_helper.py` and the `Generate With Gemini` button on the resume form.
- Remaining setup on a new machine: install Python, install requirements, set `GEMINI_API_KEY`, then run `python main.py`.

## Gemini Resume Generation

1. Register or log in.
2. Go to Dashboard.
3. Click Create Resume.
4. Fill basic details and any rough resume notes you already have.
5. Click Generate With Gemini.
6. Review and edit the generated content.
7. Click Save Resume.

The app does not store your API key. It reads `GEMINI_API_KEY` from your environment when Flask is running.

## Project Structure
The Project Structure is following 

```text
AI_Resume_Builder/
  main.py
  database.py
  ai_helper.py
  pdf_generator.py
  requirements.txt
  README.md
  database/
    .gitkeep
  static/
    css/style.css
    js/app.js
  templates/
    base.html
    index.html
    login.html
    register.html
    dashboard.html
    resume_form.html
    preview.html
```
