-- Create database and least-privilege user (example; adjust for your setup)
CREATE DATABASE IF NOT EXISTS fittrack CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'fittrack_user'@'%' IDENTIFIED BY 'fittrack_password';
GRANT ALL PRIVILEGES ON fittrack.* TO 'fittrack_user'@'%';
FLUSH PRIVILEGES;
