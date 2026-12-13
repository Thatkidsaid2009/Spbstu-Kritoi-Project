CREATE TABLE IF NOT EXISTS books (
    id            SERIAL PRIMARY KEY,
    title         VARCHAR(255) NOT NULL,
    inv_number    VARCHAR(50) UNIQUE NOT NULL,
    category      VARCHAR(100) NOT NULL,
    received_date DATE NOT NULL,
    location      VARCHAR(100) NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_books_title    ON books (title);
CREATE INDEX IF NOT EXISTS idx_books_category ON books (category);