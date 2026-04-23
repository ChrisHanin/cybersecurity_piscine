CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username TEXT
);

INSERT INTO users (username) VALUES
('admin'),
('user1'),
('guest');