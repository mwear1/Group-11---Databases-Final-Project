USE university_project;

CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('admin', 'instructor', 'student') NOT NULL,
    student_id VARCHAR(5) UNIQUE,
    instructor_id VARCHAR(5) UNIQUE,
    FOREIGN KEY (student_id) REFERENCES student(ID)
        ON DELETE CASCADE,
    FOREIGN KEY (instructor_id) REFERENCES instructor(ID)
        ON DELETE CASCADE,
    CHECK (
        (role = 'admin' AND student_id IS NULL AND instructor_id IS NULL)
        OR (role = 'student' AND student_id IS NOT NULL AND instructor_id IS NULL)
        OR (role = 'instructor' AND instructor_id IS NOT NULL AND student_id IS NULL)
    )
);
