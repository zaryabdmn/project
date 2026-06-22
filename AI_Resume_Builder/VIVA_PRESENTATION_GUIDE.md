# AI Resume Builder - Viva and Presentation Guide

## 1. Project Overview

The AI Resume Builder is a web-based final semester project that helps users create, manage, improve, preview, and download professional resumes. It provides user authentication, resume CRUD operations, AI-powered resume generation through Gemini, local AI-style suggestions, multiple resume templates, dark/light theme support, and PDF export.

The main purpose of this system is to reduce the time and difficulty involved in writing a professional resume. A user can enter basic details, generate improved resume content, review the result, save it, and download a PDF.

## 2. Problem Statement

Many students and job seekers struggle to write a clear and professional resume. They may not know what sections to include, how to write a good career objective, which skills to mention, or how to format the resume. This project solves that problem by providing a simple resume builder with AI assistance, templates, preview, and PDF download.

## 3. Objectives

- Allow users to register, log in, and securely manage their own resumes.
- Provide a structured form for entering resume information.
- Use Gemini AI to generate or improve resume content.
- Show local improvement suggestions such as summary, skills, and tips.
- Provide resume preview with different templates.
- Allow users to edit, delete, and download resumes as PDF files.
- Store user and resume data locally using SQLite.
- Provide a clean and responsive interface using Flask, Jinja2, Bootstrap, CSS, and JavaScript.

## 4. Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Backend | Python | Main programming language |
| Web Framework | Flask | Routing, request handling, session management, rendering templates |
| Template Engine | Jinja2 | Dynamic HTML rendering |
| Database | SQLite | Local database for users and resumes |
| Authentication | Werkzeug Security | Password hashing and password verification |
| Frontend | HTML, CSS, Bootstrap | User interface and responsive layout |
| JavaScript | Vanilla JS | Theme toggle, alert dismiss, mobile menu fallback |
| AI Integration | Google GenAI SDK | Gemini resume generation |
| PDF Export | Custom Python PDF generator | Creates downloadable resume PDFs without an external PDF library |

## 5. Project Structure

```text
AI_Resume_Builder/
  main.py
  database.py
  ai_helper.py
  pdf_generator.py
  requirements.txt
  README.md
  run_project.bat
  VIVA_PRESENTATION_GUIDE.md
  database/
    resume_builder.db
  static/
    css/
      bootstrap-lite.css
      style.css
    js/
      app.js
  templates/
    base.html
    index.html
    login.html
    register.html
    dashboard.html
    resume_form.html
    preview.html
```

## 6. Main Files and Their Purpose

| File | Purpose |
|---|---|
| `main.py` | Main Flask application. Contains routes, authentication flow, resume CRUD, AI generation calls, preview, and PDF download logic. |
| `database.py` | Creates and connects to SQLite database. Defines `users` and `resumes` tables. |
| `ai_helper.py` | Handles Gemini integration and local suggestion generation. |
| `pdf_generator.py` | Builds a PDF resume manually using Python and returns it as an in-memory file. |
| `requirements.txt` | Lists required Python packages. |
| `run_project.bat` | Windows helper script to install dependencies and run the project. |
| `templates/base.html` | Common layout used by all pages. Includes navbar, CSS, JS, and flash messages. |
| `templates/index.html` | Landing page for unauthenticated users. |
| `templates/register.html` | User registration page. |
| `templates/login.html` | User login page. |
| `templates/dashboard.html` | Shows all resumes created by the logged-in user. |
| `templates/resume_form.html` | Create/edit resume form and Gemini generation button. |
| `templates/preview.html` | Resume preview page with suggestions and PDF download option. |
| `static/css/style.css` | Custom project styling, colors, cards, templates, forms, and theme styles. |
| `static/css/bootstrap-lite.css` | Local Bootstrap-like fallback styling. |
| `static/js/app.js` | Theme switcher, mobile menu fallback, and alert close behavior. |

## 7. Application Flow

### Normal User Flow

1. User opens the home page.
2. User creates an account or logs in.
3. After login, user is redirected to the dashboard.
4. User clicks `Create Resume`.
5. User fills basic information and resume sections.
6. User can either:
   - Save the resume directly, or
   - Click `Generate With Gemini` to improve/generate resume content.
7. User reviews the generated content.
8. User saves the resume.
9. User is redirected to the preview page.
10. User can edit, download PDF, or return to dashboard.
11. User can delete old resumes from the dashboard.

### AI Generation Flow

1. User enters available resume details in the form.
2. User clicks `Generate With Gemini`.
3. Flask collects the form data using `form_data()`.
4. `generate_ai_resume_response()` calls `generate_resume_with_gemini()` from `ai_helper.py`.
5. Gemini receives the current resume data as JSON.
6. Gemini returns improved JSON content.
7. The app merges generated content with the original user data.
8. The form is shown again with generated content filled in.
9. User reviews and saves the resume.

### PDF Download Flow

1. User clicks `Download PDF`.
2. Flask route `/resume/<resume_id>/download` checks if the resume belongs to the logged-in user.
3. The resume data is sent to `build_pdf()` in `pdf_generator.py`.
4. A PDF file is created in memory using `BytesIO`.
5. Flask sends the file to the browser as an attachment.

## 8. Backend Explanation

The backend is written in Flask. Flask handles URLs, form submissions, sessions, database access, and template rendering.

Important backend features:

- `app = Flask(__name__)` creates the Flask application.
- `SECRET_KEY` is used for secure sessions and flash messages.
- `login_required` is a custom decorator that protects private pages.
- `current_user()` fetches the logged-in user from the database.
- `inject_user()` makes `current_user` available in all templates.
- `form_data()` collects all resume form fields into a dictionary.
- `get_resume_or_404()` ensures users can only access their own resumes.

## 9. Flask Routes

| Route | Methods | Purpose |
|---|---|---|
| `/` | GET | Landing page. Redirects logged-in users to dashboard. |
| `/register` | GET, POST | Creates a new user account. |
| `/login` | GET, POST | Logs in an existing user. |
| `/logout` | GET | Clears the session and logs out the user. |
| `/dashboard` | GET | Shows resumes of the logged-in user. |
| `/resume/new` | GET, POST | Creates a new resume or generates AI content. |
| `/resume/<resume_id>/edit` | GET, POST | Edits an existing resume or regenerates AI content. |
| `/resume/<resume_id>` | GET | Shows resume preview and suggestions. |
| `/resume/<resume_id>/delete` | POST | Deletes a resume. |
| `/resume/<resume_id>/download` | GET | Downloads the resume as a PDF. |

## 10. Database Design

The project uses SQLite. The database file is stored at:

```text
database/resume_builder.db
```

The database is initialized automatically when `main.py` runs.

### Users Table

| Column | Type | Description |
|---|---|---|
| `id` | INTEGER PRIMARY KEY | Unique user ID |
| `name` | TEXT | Full name of the user |
| `email` | TEXT UNIQUE | User email used for login |
| `password_hash` | TEXT | Hashed password |
| `created_at` | TEXT | Account creation time |

### Resumes Table

| Column | Type | Description |
|---|---|---|
| `id` | INTEGER PRIMARY KEY | Unique resume ID |
| `user_id` | INTEGER | Owner of the resume |
| `title` | TEXT | Resume title |
| `template` | TEXT | Selected template: classic, modern, or compact |
| `full_name` | TEXT | Candidate name |
| `email` | TEXT | Candidate email |
| `phone` | TEXT | Candidate phone |
| `address` | TEXT | Candidate address |
| `linkedin` | TEXT | LinkedIn profile |
| `portfolio` | TEXT | Portfolio link |
| `career_objective` | TEXT | Summary or objective |
| `education` | TEXT | Education details |
| `experience` | TEXT | Job or internship experience |
| `projects` | TEXT | Projects |
| `skills` | TEXT | Skills |
| `certifications` | TEXT | Certifications |
| `languages` | TEXT | Languages |
| `interests` | TEXT | Interests |
| `created_at` | TEXT | Creation time |
| `updated_at` | TEXT | Last update time |

Relationship:

- One user can have many resumes.
- Each resume belongs to one user.
- `resumes.user_id` is a foreign key referencing `users.id`.

## 11. Authentication and Security

The project uses session-based authentication.

Important security points:

- Passwords are not stored directly.
- `generate_password_hash()` converts the password into a secure hash before saving.
- `check_password_hash()` verifies the entered password during login.
- `session["user_id"]` stores the logged-in user's ID.
- `login_required` protects private routes.
- Resume queries always include both `resume_id` and `user_id`, so users cannot access other users' resumes.
- Flash messages show success, warning, and error messages.

## 12. AI Integration

AI functionality is implemented in `ai_helper.py`.

There are two types of AI-related features:

### Gemini Resume Generation

The app uses the Google GenAI SDK. The API key is read from the environment variable:

```text
GEMINI_API_KEY
```

Optional model variable:

```text
GEMINI_MODEL
```

Default model used by the code:

```text
gemini-3.5-flash
```

The prompt instructs Gemini to:

- Improve resume content.
- Preserve factual information.
- Avoid inventing personal details.
- Return valid JSON only.
- Keep skills comma-separated.
- Keep other sections in short resume-friendly text.

### Local Suggestions

The preview page also shows local suggestions generated without API calls:

- Suggested professional summary.
- Recommended skills based on keywords such as developer, designer, data, marketing, and teacher.
- Improvement tips based on missing or weak sections.

These are generated by:

- `suggest_summary()`
- `suggest_skills()`
- `improvement_tips()`
- `build_suggestions()`

## 13. PDF Generation

PDF export is implemented in `pdf_generator.py`.

The system does not use an external PDF library. It manually creates a simple PDF structure using:

- PDF objects
- Pages
- Fonts
- Text positions
- Cross-reference table
- Trailer

Important helper functions:

- `_escape_pdf_text()` escapes characters that can break PDF text syntax.
- `_wrap()` wraps long text into multiple lines.
- `_section()` adds resume sections only when they contain content.
- `build_pdf()` creates and returns the final PDF as a `BytesIO` object.

This PDF is then sent to the user using Flask's `send_file()`.

## 14. Frontend Explanation

The frontend uses Jinja2 templates with Bootstrap classes and custom CSS.

### Template Inheritance

All pages extend `base.html`. This avoids repetition because the navbar, CSS links, JavaScript links, and flash message area are defined once.

Example:

```jinja2
{% extends "base.html" %}
{% block content %}
...
{% endblock %}
```

### Main UI Pages

- `index.html`: Home page with project introduction and calls to action.
- `register.html`: Signup form.
- `login.html`: Login form.
- `dashboard.html`: List of user resumes.
- `resume_form.html`: Resume create/edit form.
- `preview.html`: Resume preview, suggestions, edit button, and download button.

### Styling

The project uses:

- Bootstrap CDN for layout and components.
- Local `bootstrap-lite.css` as fallback styles.
- Custom `style.css` for project branding and theme.

The primary color is defined using CSS variables:

```css
--primary: #006b0b;
```

The `.text-primary` class is overridden in custom CSS so it uses the project primary color.

### JavaScript

`static/js/app.js` handles:

- Dark/light theme toggle.
- Saving selected theme in `localStorage`.
- Mobile navbar collapse fallback.
- Alert dismiss behavior.

## 15. Resume Templates

The project supports three template styles:

- `classic`
- `modern`
- `compact`

The selected template is stored in the `template` column of the `resumes` table. On the preview page, the template value is used as a CSS class:

```html
<article class="resume-paper template-{{ resume.template }}">
```

The final appearance is controlled through CSS classes such as:

- `.resume-paper`
- `.template-modern`
- `.template-compact`

## 16. Important Validations

Registration:

- Name, email, and password are required.
- Password and confirm password must match.
- Password must be at least 6 characters.
- Email must be unique.

Login:

- Email and password are checked against stored user data.
- Password is verified using hash comparison.

Resume:

- Resume title is required.
- Full name is required.
- Email is required.

AI Generation:

- If `GEMINI_API_KEY` is missing, the app shows an error.
- If Gemini SDK is not installed, the app shows an installation message.
- If Gemini generation fails, the original form data is preserved.

## 17. How to Run the Project

Install dependencies:

```bash
pip install -r requirements.txt
```

Set Gemini API key in PowerShell:

```powershell
$env:GEMINI_API_KEY="your_api_key_here"
```

Run the app:

```bash
python main.py
```

Open:

```text
http://127.0.0.1:5000
```

On Windows, you can also run:

```text
run_project.bat
```

## 18. Dependencies

From `requirements.txt`:

```text
Flask==3.0.3
Werkzeug==3.0.3
google-genai
```

Purpose:

- Flask: Web framework.
- Werkzeug: Password hashing and security helpers.
- google-genai: Gemini API integration.

## 19. Presentation Script

Good opening:

> My project is an AI Resume Builder System built using Python Flask, SQLite, Jinja2, Bootstrap, JavaScript, and Gemini AI. The system allows users to create an account, build resumes, generate improved content using AI, preview resumes, receive improvement suggestions, and download resumes as PDF files.

Feature explanation:

> The user first registers or logs in. After authentication, the dashboard displays all resumes belonging to that user. The user can create a new resume by filling a structured form. If the user wants help, they can click Generate With Gemini. The AI improves resume sections while preserving factual information. After reviewing, the user can save the resume, preview it, edit it, delete it, or download it as a PDF.

Technical explanation:

> The backend is developed in Flask. SQLite stores users and resumes. Passwords are stored securely using Werkzeug password hashing. Jinja2 is used for dynamic templates. The Gemini API is integrated through the Google GenAI SDK. PDF generation is implemented manually in Python using BytesIO and PDF syntax, so the app does not depend on a separate PDF library.

Closing:

> This project demonstrates full-stack web development concepts including authentication, database design, CRUD operations, API integration, template rendering, client-side interactivity, and file generation.

## 20. Common Viva Questions and Answers

### What is the main purpose of this project?

The main purpose is to help users create professional resumes quickly using structured forms, AI-generated content, suggestions, templates, and PDF export.

### Which framework did you use?

I used Flask, a lightweight Python web framework.

### Why did you use Flask?

Flask is simple, flexible, and suitable for small to medium web applications. It allows easy routing, template rendering, session handling, and integration with SQLite.

### Which database is used?

SQLite is used. It stores data in a local file named `resume_builder.db`.

### Why SQLite?

SQLite is lightweight, easy to set up, and suitable for local or academic projects. It does not require a separate database server.

### How is authentication handled?

Authentication is handled using Flask sessions. When a user logs in successfully, the user's ID is stored in the session.

### Are passwords stored directly?

No. Passwords are hashed using Werkzeug's `generate_password_hash()` before storing them in the database.

### How do you verify passwords?

During login, `check_password_hash()` compares the stored hash with the entered password.

### How do you protect private pages?

The project uses a custom `login_required` decorator. If a user is not logged in, they are redirected to the login page.

### How do you make sure one user cannot access another user's resume?

Resume queries include both the resume ID and the logged-in user's ID. This ensures a user can only access resumes where `user_id` matches their session ID.

### How is Gemini AI used?

Gemini is used to generate or improve resume content. The app sends current resume data to Gemini and expects structured JSON in return.

### Where is the Gemini API key stored?

The API key is read from the environment variable `GEMINI_API_KEY`. It is not stored in the database.

### What happens if the API key is missing?

The app shows an error message asking the user to add `GEMINI_API_KEY`.

### What is Jinja2 used for?

Jinja2 is used to render dynamic HTML templates. It allows variables, loops, conditions, and template inheritance.

### What is template inheritance?

Template inheritance means common layout code is placed in `base.html`, and other pages extend it. This reduces repeated code.

### How is PDF generated?

The app manually creates a PDF file using Python. It builds PDF objects, pages, text, fonts, and sends the result as a downloadable file.

### Which resume sections are supported?

The supported sections are career objective, education, experience, projects, skills, certifications, languages, and interests.

### What are CRUD operations in this project?

CRUD means Create, Read, Update, and Delete. Users can create resumes, view them, edit them, and delete them.

### What are the limitations of the project?

- SQLite is best for small-scale usage, not high-traffic production systems.
- PDF design is simple because it is generated manually.
- Gemini generation depends on internet access and a valid API key.
- The project currently does not include email verification.

### What future improvements can be added?

- More resume templates.
- Better PDF styling.
- Profile photo support.
- Admin panel.
- Email verification.
- Resume sharing link.
- Export to DOCX.
- More advanced AI feedback.
- Deployment on a cloud server.

## 21. Strengths of the Project

- Complete authentication system.
- Secure password hashing.
- User-specific resume management.
- AI content generation.
- Local suggestion engine.
- PDF download.
- Responsive UI.
- Dark/light theme support.
- Simple database design.
- Easy to run on a local machine.

## 22. Limitations

- The database is local SQLite, so it is not ideal for many concurrent users.
- The generated PDF layout is basic.
- AI generation needs a configured Gemini API key.
- The project does not currently include automated tests.
- The app runs in Flask debug mode for local development.

## 23. Future Scope

- Deploy the app online.
- Add a stronger production database such as PostgreSQL or MySQL.
- Add more professional resume templates.
- Add drag-and-drop section ordering.
- Add DOCX export.
- Add resume score or ATS checker.
- Add profile image upload.
- Add admin dashboard.
- Add automated testing.
- Improve PDF layout using a dedicated PDF library.

## 24. Key Points to Remember for Viva

- Entry point: `main.py`
- Database file: `database/resume_builder.db`
- Database setup: `init_db()` in `database.py`
- Main tables: `users`, `resumes`
- Authentication: Flask sessions and Werkzeug password hashing
- Protected route logic: `login_required`
- AI file: `ai_helper.py`
- Gemini function: `generate_resume_with_gemini()`
- Suggestion function: `build_suggestions()`
- PDF file: `pdf_generator.py`
- PDF function: `build_pdf()`
- Base layout: `templates/base.html`
- Resume form: `templates/resume_form.html`
- Preview page: `templates/preview.html`
- Custom styling: `static/css/style.css`
- JavaScript: `static/js/app.js`

## 25. One-Minute Summary

The AI Resume Builder is a Flask-based web application that helps users create professional resumes. It includes signup, login, dashboard, resume creation, editing, preview, deletion, AI generation using Gemini, local improvement suggestions, multiple templates, dark/light theme support, and PDF download. SQLite is used for storage, Jinja2 for templates, Bootstrap and CSS for frontend design, Werkzeug for secure password hashing, and custom Python code for PDF generation.
