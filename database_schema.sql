-- CP Tracker Arena - MySQL database setup
-- Run this in phpMyAdmin, MySQL Workbench, or the MySQL CLI.

CREATE DATABASE IF NOT EXISTS cptracker;
USE cptracker;

CREATE TABLE IF NOT EXISTS todo (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100),
    title VARCHAR(255),
    contest VARCHAR(50),
    index_letter VARCHAR(10),
    tag TEXT,
    problem_link TEXT,
    rating VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS contest_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100),
    contest_name VARCHAR(255),
    rank INT,
    total INT,
    organization VARCHAR(255)
);
