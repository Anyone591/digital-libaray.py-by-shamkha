

import streamlit as st
import json
import os
from datetime import datetime, timedelta

DATA_FILE = "library_data.json"
class Book:
    def __init__(self, book_id, title, author, total_copies, available_copies=None):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.total_copies = total_copies
        self.available_copies = available_copies if available_copies is not None else total_copies

    def to_dict(self):
        return self.__dict__

    @staticmethod
    def from_dict(data):
        return Book(**data)

class Library:
    def __init__(self):
        self.books = {}
        self.borrow_records = {}
        self.load_data()

    def load_data(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
                self.books = {bid: Book.from_dict(b) for bid, b in data.get("books", {}).items()}
                self.borrow_records = data.get("borrow_records", {})

    def save_data(self):
        with open(DATA_FILE, "w") as f:
            json.dump({
                "books": {bid: b.to_dict() for bid, b in self.books.items()},
                "borrow_records": self.borrow_records
            }, f, indent=4)

    def add_book(self, book_id, title, author, copies):
        if book_id in self.books:
            return False
        self.books[book_id] = Book(book_id, title, author, copies)
        self.save_data()
        return True

    def borrow_book(self, book_id, user):
        book = self.books.get(book_id)
        if not book or book.available_copies <= 0:
            return None
        book.available_copies -= 1
        due_date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
        self.borrow_records.setdefault(user, {})[book_id] = {
            "title": book.title,
            "due_date": due_date
        }
        self.save_data()
        return due_date

    def return_book(self, book_id, user):
        if user in self.borrow_records and book_id in self.borrow_records[user]:
            self.books[book_id].available_copies += 1
            del self.borrow_records[user][book_id]
            if not self.borrow_records[user]:
                del self.borrow_records[user]
            self.save_data()
            return True
        return False


st.set_page_config(page_title="Digital Library", layout="centered")
st.title("📚 Digital Library Management System")

library = Library()

menu = st.sidebar.radio("Menu", [
    "Add Book",
    "Search Book",
    "Borrow Book",
    "Return Book",
    "View All Books",
    "Borrowed Records"
])

if menu == "Add Book":
    st.subheader("Add New Book")
    book_id = st.text_input("Book ID")
    title = st.text_input("Title")
    author = st.text_input("Author")
    copies = st.number_input("Total Copies", min_value=1, step=1)

    if st.button("Add Book"):
        if library.add_book(book_id, title, author, copies):
            st.success("Book added successfully")
        else:
            st.error("Book ID already exists")

elif menu == "Search Book":
    st.subheader("Search Book")
    keyword = st.text_input("Enter title or author keyword")
    if keyword:
        results = [b for b in library.books.values()
                   if keyword.lower() in b.title.lower()
                   or keyword.lower() in b.author.lower()]
        if results:
            for b in results:
                st.write(f"**{b.title}** by {b.author} | {b.available_copies}/{b.total_copies}")
        else:
            st.warning("No books found")

elif menu == "Borrow Book":
    st.subheader("Borrow Book")
    user = st.text_input("Your Name")
    book_id = st.text_input("Book ID")

    if st.button("Borrow"):
        due = library.borrow_book(book_id, user)
        if due:
            st.success(f"Book borrowed. Due date: {due}")
        else:
            st.error("Book not available")

# ---------------- Return Book ----------------
elif menu == "Return Book":
    st.subheader("Return Book")
    user = st.text_input("Your Name")
    book_id = st.text_input("Book ID")

    if st.button("Return"):
        if library.return_book(book_id, user):
            st.success("Book returned successfully")
        else:
            st.error("No borrow record found")

elif menu == "View All Books":
    st.subheader("All Books")
    if library.books:
        for b in library.books.values():
            st.write(f"**{b.title}** | {b.author} | {b.available_copies}/{b.total_copies}")
    else:
        st.info("Library is empty")

elif menu == "Borrowed Records":
    st.subheader("Borrowed Book Records")
    if library.borrow_records:
        for user, books in library.borrow_records.items():
            st.markdown(f"### {user}")
            for bid, info in books.items():
                st.write(f"{info['title']} (Due: {info['due_date']})")
    else:
        st.info("No borrowed books")
        