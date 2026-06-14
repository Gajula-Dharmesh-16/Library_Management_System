
from flask import Flask, render_template, request, redirect, url_for, flash
import os
import threading

app = Flask(__name__)
app.secret_key = "library_secure_secret_key"

BOOKS_FILE = "books.txt"
ISSUED_FILE = "issued_books.txt"

file_lock = threading.Lock()

# Create files if not present
for file_path in [BOOKS_FILE, ISSUED_FILE]:
    if not os.path.exists(file_path):
        with open(file_path, "w", encoding="utf-8"):
            pass


# ==================================================
# Helper Functions
# ==================================================

def load_books(file_path):
    books = []

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()

                if "|" in line:
                    title, author = line.split("|", 1)

                    books.append({
                        "title": title,
                        "author": author
                    })

    except FileNotFoundError:
        pass

    return books


def save_books(file_path, books):
    with open(file_path, "w", encoding="utf-8") as file:
        for book in books:
            file.write(
                f"{book['title']}|{book['author']}\n"
            )


# ==================================================
# Dashboard
# ==================================================

@app.route('/')
def home():

    with file_lock:
        available_books = load_books(BOOKS_FILE)
        issued_books = load_books(ISSUED_FILE)

    total_books = len(available_books) + len(issued_books)

    return render_template(
        "index.html",
        total_books=total_books,
        available_books=len(available_books),
        issued_books=len(issued_books)
    )


# ==================================================
# View Available Books
# ==================================================

@app.route('/books')
def books():

    query = request.args.get(
        "query",
        ""
    ).strip().lower()

    with file_lock:
        all_books = load_books(BOOKS_FILE)

    if query:
        all_books = [
            book
            for book in all_books
            if query in book["title"].lower()
            or query in book["author"].lower()
        ]

    all_books.sort(
        key=lambda x: x["title"].lower()
    )

    return render_template(
        "books.html",
        books=all_books,
        query=query
    )


# ==================================================
# View Issued Books
# ==================================================

@app.route('/issued')
def issued():

    with file_lock:
        issued_books = load_books(ISSUED_FILE)

    return render_template(
        "issued_books.html",
        books=issued_books
    )


# ==================================================
# Add Book
# ==================================================

@app.route('/add', methods=['GET', 'POST'])
def add_book():

    if request.method == 'POST':

        title = request.form.get(
            "title",
            ""
        ).strip()

        author = request.form.get(
            "author",
            ""
        ).strip()

        if not title or not author:
            flash(
                "Both Title and Author are required!",
                "danger"
            )
            return redirect(
                url_for("add_book")
            )

        with file_lock:

            books = load_books(
                BOOKS_FILE
            )

            duplicate = next(
                (
                    book
                    for book in books
                    if book["title"].lower() == title.lower()
                    and book["author"].lower() == author.lower()
                ),
                None
            )

            if duplicate:
                flash(
                    "Book already exists!",
                    "warning"
                )
                return redirect(
                    url_for("add_book")
                )

            with open(
                BOOKS_FILE,
                "a",
                encoding="utf-8"
            ) as file:

                file.write(
                    f"{title}|{author}\n"
                )

        flash(
            f"'{title}' added successfully!",
            "success"
        )

        return redirect(
            url_for("books")
        )

    return render_template(
        "add_book.html"
    )


# ==================================================
# Issue Book
# ==================================================

@app.route('/issue', methods=['GET', 'POST'])
def issue_book():

    if request.method == 'POST':

        target_title = request.form.get(
            "book_title",
            ""
        ).strip()

        if not target_title:
            flash(
                "Enter a valid book title!",
                "danger"
            )
            return redirect(
                url_for("issue_book")
            )

        with file_lock:

            available_books = load_books(
                BOOKS_FILE
            )

            issued_books = load_books(
                ISSUED_FILE
            )

            found_book = next(
                (
                    book
                    for book in available_books
                    if book["title"].lower()
                    == target_title.lower()
                ),
                None
            )

            if found_book:

                available_books.remove(
                    found_book
                )

                issued_books.append(
                    found_book
                )

                save_books(
                    BOOKS_FILE,
                    available_books
                )

                save_books(
                    ISSUED_FILE,
                    issued_books
                )

                flash(
                    f"'{found_book['title']}' issued successfully!",
                    "success"
                )

                return redirect(
                    url_for("issued")
                )

        flash(
            "Book not found or already issued!",
            "danger"
        )

    return render_template(
        "issue_book.html"
    )


# ==================================================
# Return Book
# ==================================================

@app.route('/return', methods=['GET', 'POST'])
def return_book():

    if request.method == 'POST':

        target_title = request.form.get(
            "book_title",
            ""
        ).strip()

        if not target_title:
            flash(
                "Enter a valid book title!",
                "danger"
            )
            return redirect(
                url_for("return_book")
            )

        with file_lock:

            available_books = load_books(
                BOOKS_FILE
            )

            issued_books = load_books(
                ISSUED_FILE
            )

            found_book = next(
                (
                    book
                    for book in issued_books
                    if book["title"].lower()
                    == target_title.lower()
                ),
                None
            )

            if found_book:

                issued_books.remove(
                    found_book
                )

                available_books.append(
                    found_book
                )

                save_books(
                    ISSUED_FILE,
                    issued_books
                )

                save_books(
                    BOOKS_FILE,
                    available_books
                )

                flash(
                    f"'{found_book['title']}' returned successfully!",
                    "success"
                )

                return redirect(
                    url_for("books")
                )

        flash(
            "Book not found in issued books!",
            "danger"
        )

    return render_template(
        "return_book.html"
    )


# ==================================================
# Run Application
# ==================================================

if __name__ == "__main__":
    app.run(
        debug=True
    )
