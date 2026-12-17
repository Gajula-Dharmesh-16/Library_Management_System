# Library Management System

A web-based Library Management System built with Python and Flask. It lets a librarian manage a book collection and track which books are issued, using simple text files for storage.

## Features

- Add new books with a title and author, with a check for duplicates
- Search books by title or author
- Issue books to members and return them
- Track currently issued books
- Dashboard showing total, available and issued book counts
- Flash messages for success and error feedback

## Tech Stack

- Python
- Flask
- HTML, CSS and Bootstrap
- Text file storage with thread locking for safe file access

## Project Structure

- `app.py`: Flask routes and the core library logic
- `templates/`: HTML pages for the dashboard, books, issue, return and add forms
- `static/`: styling files
- `books.txt` and `issued_books.txt`: book data

## How to Run

```bash
pip install flask
python app.py
```

Then open `http://127.0.0.1:5000` in your browser.

## Author

Dharmesh Gajula
