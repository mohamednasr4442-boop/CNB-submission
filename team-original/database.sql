
-- Course Notice Board (CET 322, Member 1)
-- Creates the database and the announcements table.

CREATE DATABASE IF NOT EXISTS notice_board;

USE notice_board;

CREATE TABLE IF NOT EXISTS announcements (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sample test announcements
INSERT INTO announcements (title, content)
VALUES
(
    'Database Lecture',
    'The database lecture will be held on Thursday.'
),
(
    'Course Announcement',
    'Please review the course materials before the next class.'
);
