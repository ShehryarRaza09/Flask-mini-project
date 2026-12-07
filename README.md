# Flask Task Manager

A small to-do / task manager built with **Flask** and **SQLite**.

## Features

- Add, edit and delete tasks (title + optional description)
- Mark tasks as completed (and undo)
- Pending tasks are listed first
- Data stored in a local SQLite database (`database.db`, created automatically)

## Setup

```bash
git clone https://github.com/ShehryarRaza09/Flask-mini-project.git
cd Flask-mini-project

python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux

pip install -r requirements.txt
```

## Run

```bash
python app.py
```

Then open http://127.0.0.1:5000. Set `FLASK_DEBUG=0` to turn off debug mode.

## Tests

```bash
pip install pytest
pytest
```

## Project Structure

```
app.py              Flask routes and SQLite access
templates/          Jinja2 templates (base, index, add, edit)
static/style.css    Styles
tests/              pytest tests using Flask's test client
```

## Routes

| Method | URL | Action |
|---|---|---|
| GET | `/` | List tasks |
| GET / POST | `/add` | Add a task |
| GET / POST | `/edit/<id>` | Edit a task |
| POST | `/complete/<id>` | Toggle completed |
| POST | `/delete/<id>` | Delete a task |
