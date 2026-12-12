
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS Author (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS Category (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS Publisher (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    city TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS Series (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS Book (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    publication_year INTEGER NOT NULL,

    publisher_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,

    series_id INTEGER,
    series_number INTEGER,

    FOREIGN KEY (publisher_id) REFERENCES Publisher(id),
    FOREIGN KEY (category_id) REFERENCES Category(id),
    FOREIGN KEY (series_id) REFERENCES Series(id),

    CHECK (series_number IS NULL OR series_number > 0),
    CHECK (series_number IS NULL OR series_id IS NOT NULL) --jeśli przypisano numer w serii, musi być przypisany do serii 
);

--mapowanie wiele-wiele (book - author)
CREATE TABLE IF NOT EXISTS BookAuthor (
    book_id INTEGER NOT NULL,
    author_id INTEGER NOT NULL,

    PRIMARY KEY (book_id, author_id), --zapobiega przypisaniu tego samego autora kilka razy do jednej książki

    FOREIGN KEY (book_id) REFERENCES Book(id),
    FOREIGN KEY (author_id) REFERENCES Author(id)
);
