USE university_project;

# --------------------------------------------------------------------------------
# Instructor Procedures

DELIMITER $$

DROP PROCEDURE IF EXISTS CreateInstructor $$

CREATE PROCEDURE CreateInstructor(
    IN p_ID VARCHAR(5),
    IN p_name VARCHAR(20),
    IN p_dept_name VARCHAR(20),
    IN p_salary DECIMAL(8,2)
)
BEGIN
    INSERT INTO instructor (ID, name, dept_name, salary)
    VALUES (p_ID, p_name, p_dept_name, p_salary);
END $$

DROP PROCEDURE IF EXISTS GetInstructor $$

CREATE PROCEDURE GetInstructor(
    IN p_ID VARCHAR(5)
)
BEGIN
    SELECT * FROM instructor
    WHERE ID = p_ID;
END $$

DROP PROCEDURE IF EXISTS UpdateInstructor $$

CREATE PROCEDURE UpdateInstructor(
    IN p_ID VARCHAR(5),
    IN p_name VARCHAR(20),
    IN p_dept_name VARCHAR(20),
    IN p_salary DECIMAL(8,2)
)
BEGIN
    UPDATE instructor
    SET name = p_name,
        dept_name = p_dept_name,
        salary = p_salary
    WHERE ID = p_ID;
END $$

DROP PROCEDURE IF EXISTS DeleteInstructor $$

CREATE PROCEDURE DeleteInstructor(
    IN p_ID VARCHAR(5)
)
BEGIN
    DELETE FROM instructor
    WHERE ID = p_ID;
END $$

DELIMITER ;

# --------------------------------------------------------------------------------
# Student Procedures

DELIMITER $$

DROP PROCEDURE IF EXISTS CreateStudent $$

CREATE PROCEDURE CreateStudent(
    IN p_ID VARCHAR(5),
    IN p_name VARCHAR(20),
    IN p_dept_name VARCHAR(20),
    IN p_tot_cred DECIMAL(3,0)
)
BEGIN
    INSERT INTO student (ID, name, dept_name, tot_cred)
    VALUES (p_ID, p_name, p_dept_name, p_tot_cred);
END $$

DROP PROCEDURE IF EXISTS GetStudent $$

CREATE PROCEDURE GetStudent(
    IN p_ID VARCHAR(5)
)
BEGIN
    SELECT * FROM student
    WHERE ID = p_ID;
END $$

DROP PROCEDURE IF EXISTS UpdateStudent $$

CREATE PROCEDURE UpdateStudent(
    IN p_ID VARCHAR(5),
    IN p_name VARCHAR(20),
    IN p_dept_name VARCHAR(20),
    IN p_tot_cred DECIMAL(3,0)
)
BEGIN
    UPDATE student
    SET name = p_name,
        dept_name = p_dept_name,
        tot_cred = p_tot_cred
    WHERE ID = p_ID;
END $$

DROP PROCEDURE IF EXISTS DeleteStudent $$

CREATE PROCEDURE DeleteStudent(
    IN p_ID VARCHAR(5)
)
BEGIN
    DELETE FROM student
    WHERE ID = p_ID;
END $$

DELIMITER ;

# --------------------------------------------------------------------------------
# Department Procedures

DELIMITER $$

DROP PROCEDURE IF EXISTS CreateDepartment $$

CREATE PROCEDURE CreateDepartment(
    IN p_dept_name VARCHAR(20),
    IN p_building VARCHAR(15),
    IN p_budget DECIMAL(12,2)
)
BEGIN
    INSERT INTO department (dept_name, building, budget)
    VALUES (p_dept_name, p_building, p_budget);
END $$

DROP PROCEDURE IF EXISTS GetDepartment $$

CREATE PROCEDURE GetDepartment(
    IN p_dept_name VARCHAR(20)
)
BEGIN
    SELECT * FROM department
    WHERE dept_name = p_dept_name;
END $$

DROP PROCEDURE IF EXISTS UpdateDepartment $$

CREATE PROCEDURE UpdateDepartment(
    IN p_dept_name VARCHAR(20),
    IN p_building VARCHAR(15),
    IN p_budget DECIMAL(12,2)
)
BEGIN
    UPDATE department
    SET building = p_building,
        budget = p_budget
    WHERE dept_name = p_dept_name;
END $$

DROP PROCEDURE IF EXISTS DeleteDepartment $$

CREATE PROCEDURE DeleteDepartment(
    IN p_dept_name VARCHAR(20)
)
BEGIN
    DELETE FROM department
    WHERE dept_name = p_dept_name;
END $$

DELIMITER ;

# --------------------------------------------------------------------------------
# Course Procedures

DELIMITER $$

DROP PROCEDURE IF EXISTS CreateCourse $$

CREATE PROCEDURE CreateCourse(
    IN p_course_id VARCHAR(8),
    IN p_title VARCHAR(50),
    IN p_dept_name VARCHAR(20),
    IN p_credits DECIMAL(2,0)
)
BEGIN
    INSERT INTO course (course_id, title, dept_name, credits)
    VALUES (p_course_id, p_title, p_dept_name, p_credits);
END $$

DROP PROCEDURE IF EXISTS GetCourse $$

CREATE PROCEDURE GetCourse(
    IN p_course_id VARCHAR(8)
)
BEGIN
    SELECT * FROM course
    WHERE course_id = p_course_id;
END $$

DROP PROCEDURE IF EXISTS UpdateCourse $$

CREATE PROCEDURE UpdateCourse(
    IN p_course_id VARCHAR(8),
    IN p_title VARCHAR(50),
    IN p_dept_name VARCHAR(20),
    IN p_credits DECIMAL(2,0)
)
BEGIN
    UPDATE course
    SET title = p_title,
        dept_name = p_dept_name,
        credits = p_credits
    WHERE course_id = p_course_id;
END $$

DROP PROCEDURE IF EXISTS DeleteCourse $$

CREATE PROCEDURE DeleteCourse(
    IN p_course_id VARCHAR(8)
)
BEGIN
    DELETE FROM course
    WHERE course_id = p_course_id;
END $$

DELIMITER ;

# --------------------------------------------------------------------------------
# Classroom Procedures

DELIMITER $$

DROP PROCEDURE IF EXISTS CreateClassroom $$

CREATE PROCEDURE CreateClassroom(
    IN p_building VARCHAR(15),
    IN p_room_number VARCHAR(7),
    IN p_capacity DECIMAL(4,0)
)
BEGIN
    INSERT INTO classroom (building, room_number, capacity)
    VALUES (p_building, p_room_number, p_capacity);
END $$

DROP PROCEDURE IF EXISTS GetClassroom $$

CREATE PROCEDURE GetClassroom(
    IN p_building VARCHAR(15),
    IN p_room_number VARCHAR(7)
)
BEGIN
    SELECT * FROM classroom
    WHERE building = p_building AND room_number = p_room_number;
END $$

DROP PROCEDURE IF EXISTS UpdateClassroom $$

CREATE PROCEDURE UpdateClassroom(
    IN p_building VARCHAR(15),
    IN p_room_number VARCHAR(7),
    IN p_capacity DECIMAL(4,0)
)
BEGIN
    UPDATE classroom
    SET capacity = p_capacity
    WHERE building = p_building AND room_number = p_room_number;
END $$

DROP PROCEDURE IF EXISTS DeleteClassroom $$

CREATE PROCEDURE DeleteClassroom(
    IN p_building VARCHAR(15),
    IN p_room_number VARCHAR(7)
)
BEGIN
    DELETE FROM classroom
    WHERE building = p_building AND room_number = p_room_number;
END $$

DELIMITER ;

# --------------------------------------------------------------------------------
# Section Procedures

DELIMITER $$

DROP PROCEDURE IF EXISTS CreateSection $$

CREATE PROCEDURE CreateSection(
    IN p_course_id VARCHAR(8),
    IN p_sec_id VARCHAR(8),
    IN p_semester VARCHAR(6),
    IN p_year NUMERIC(4,0),
    IN p_building VARCHAR(15),
    IN p_room_number VARCHAR(7),
    IN p_time_slot_id VARCHAR(4)
)
BEGIN
    INSERT INTO section (course_id, sec_id, semester, year, building, room_number, time_slot_id)
    VALUES (p_course_id, p_sec_id, p_semester, p_year, p_building, p_room_number, p_time_slot_id);
END $$

DROP PROCEDURE IF EXISTS GetSection $$

CREATE PROCEDURE GetSection(
    IN p_course_id VARCHAR(8),
    IN p_sec_id VARCHAR(8),
    IN p_semester VARCHAR(6),
    IN p_year NUMERIC(4,0)
)
BEGIN
    SELECT * FROM section
    WHERE course_id = p_course_id AND sec_id = p_sec_id AND semester = p_semester AND year = p_year;
END $$

DROP PROCEDURE IF EXISTS UpdateSection $$

CREATE PROCEDURE UpdateSection(
    IN p_course_id VARCHAR(8),
    IN p_sec_id VARCHAR(8),
    IN p_semester VARCHAR(6),
    IN p_year NUMERIC(4,0),
    IN p_building VARCHAR(15),
    IN p_room_number VARCHAR(7),
    IN p_time_slot_id VARCHAR(4)
)
BEGIN
    UPDATE section
    SET building = p_building,
        room_number = p_room_number,
        time_slot_id = p_time_slot_id
    WHERE course_id = p_course_id AND sec_id = p_sec_id AND semester = p_semester AND year = p_year;
END $$

DROP PROCEDURE IF EXISTS DeleteSection $$

CREATE PROCEDURE DeleteSection(
    IN p_course_id VARCHAR(8),
    IN p_sec_id VARCHAR(8),
    IN p_semester VARCHAR(6),
    IN p_year NUMERIC(4,0)
)
BEGIN
    DELETE FROM section
    WHERE course_id = p_course_id AND sec_id = p_sec_id AND semester = p_semester AND year = p_year;
END $$

DROP PROCEDURE IF EXISTS GetSectionRoster $$

CREATE PROCEDURE GetSectionRoster(
    IN p_course_id VARCHAR(8),
    IN p_sec_id VARCHAR(8),
    IN p_semester VARCHAR(6),
    IN p_year NUMERIC(4,0)
)
BEGIN
    SELECT s.ID, s.name FROM student AS s
    JOIN takes AS t ON s.ID = t.ID
    WHERE t.course_id = p_course_id AND t.sec_id = p_sec_id AND t.semester = p_semester AND t.year = p_year;
END $$

DELIMITER ;

# --------------------------------------------------------------------------------
# Time Slot Procedures

DELIMITER $$

DROP PROCEDURE IF EXISTS CreateTimeSlot $$

CREATE PROCEDURE CreateTimeSlot(
    IN p_time_slot_id VARCHAR(4)
)
BEGIN
    INSERT INTO time_slot (time_slot_id)
    VALUES (p_time_slot_id);
END $$

DROP PROCEDURE IF EXISTS GetTimeSlot $$

CREATE PROCEDURE GetTimeSlot(
    IN p_time_slot_id VARCHAR(4)
)
BEGIN
    SELECT ts.time_slot_id, tm.day, tm.start_hr, tm.start_min, tm.end_hr, tm.end_min FROM time_slot AS ts
    LEFT JOIN time_slot_meeting AS tm ON ts.time_slot_id = tm.time_slot_id
    WHERE ts.time_slot_id = p_time_slot_id;
END $$

DROP PROCEDURE IF EXISTS DeleteTimeSlot $$

CREATE PROCEDURE DeleteTimeSlot(
    IN p_time_slot_id VARCHAR(4)
)
BEGIN
    DELETE FROM time_slot
    WHERE time_slot_id = p_time_slot_id;
END $$

DELIMITER ;

# --------------------------------------------------------------------------------
# Time Slot Meeting Procedures

DELIMITER $$

DROP PROCEDURE IF EXISTS CreateTimeSlotMeeting $$

CREATE PROCEDURE CreateTimeSlotMeeting(
    IN p_time_slot_id VARCHAR(4),
    IN p_day VARCHAR(1),
    IN p_start_hr NUMERIC(2,0),
    IN p_start_min NUMERIC(2,0),
    IN p_end_hr NUMERIC(2,0),
    IN p_end_min NUMERIC(2,0)
)
BEGIN
    INSERT INTO time_slot_meeting (time_slot_id, day, start_hr, start_min, end_hr, end_min)
    VALUES (p_time_slot_id, p_day, p_start_hr, p_start_min, p_end_hr, p_end_min);
END $$

DROP PROCEDURE IF EXISTS GetTimeSlotMeeting $$

CREATE PROCEDURE GetTimeSlotMeeting(
    IN p_time_slot_id VARCHAR(4),
    IN p_day VARCHAR(1)
)
BEGIN
    SELECT * FROM time_slot_meeting
    WHERE time_slot_id = p_time_slot_id AND day = p_day;
END $$

DROP PROCEDURE IF EXISTS UpdateTimeSlotMeeting $$

CREATE PROCEDURE UpdateTimeSlotMeeting(
    IN p_time_slot_id VARCHAR(4),
    IN p_day VARCHAR(1),
    IN p_start_hr NUMERIC(2,0),
    IN p_start_min NUMERIC(2,0),
    IN p_end_hr NUMERIC(2,0),
    IN p_end_min NUMERIC(2,0)
)
BEGIN
    UPDATE time_slot_meeting
    SET start_hr = p_start_hr,
        start_min = p_start_min,
        end_hr = p_end_hr,
        end_min = p_end_min
    WHERE time_slot_id = p_time_slot_id AND day = p_day;
END $$

DROP PROCEDURE IF EXISTS DeleteTimeSlotMeeting $$

CREATE PROCEDURE DeleteTimeSlotMeeting(
    IN p_time_slot_id VARCHAR(4),
    IN p_day VARCHAR(1)
)
BEGIN
    DELETE FROM time_slot_meeting
    WHERE time_slot_id = p_time_slot_id AND day = p_day;
END $$

DELIMITER ;

# --------------------------------------------------------------------------------
# Enrollment Procedures

DELIMITER $$

DROP PROCEDURE IF EXISTS EnrollStudent $$

CREATE PROCEDURE EnrollStudent(
    IN p_ID VARCHAR(5),
    IN p_course_id VARCHAR(8),
    IN p_sec_id VARCHAR(8),
    IN p_semester VARCHAR(6),
    IN p_year NUMERIC(4,0)
)
BEGIN
    INSERT INTO takes (ID, course_id, sec_id, semester, year, grade)
    VALUES (p_ID, p_course_id, p_sec_id, p_semester, p_year, NULL);
END $$

DROP PROCEDURE IF EXISTS DropEnrollment $$

CREATE PROCEDURE DropEnrollment(
    IN p_ID VARCHAR(5),
    IN p_course_id VARCHAR(8),
    IN p_sec_id VARCHAR(8),
    IN p_semester VARCHAR(6),
    IN p_year NUMERIC(4,0)
)
BEGIN
    DELETE FROM takes
    WHERE ID = p_ID AND course_id = p_course_id AND sec_id = p_sec_id AND semester = p_semester AND year = p_year;
END $$

DROP PROCEDURE IF EXISTS GetStudentEnrollments $$

CREATE PROCEDURE GetStudentEnrollments(
    IN p_ID VARCHAR(5)
)
BEGIN
    SELECT s.* FROM section AS s
    JOIN takes AS t ON s.course_id = t.course_id AND s.sec_id = t.sec_id AND s.semester = t.semester AND s.year = t.year
    WHERE t.ID = p_ID;
END $$

DELIMITER ;

# --------------------------------------------------------------------------------
# Teaching Assignment Procedures

DELIMITER $$

DROP PROCEDURE IF EXISTS AssignInstructor $$

CREATE PROCEDURE AssignInstructor(
    IN p_ID VARCHAR(5),
    IN p_course_id VARCHAR(8),
    IN p_sec_id VARCHAR(8),
    IN p_semester VARCHAR(6),
    IN p_year NUMERIC(4,0)
)
BEGIN
    INSERT INTO teaches (ID, course_id, sec_id, semester, year)
    VALUES (p_ID, p_course_id, p_sec_id, p_semester, p_year);
END $$

DROP PROCEDURE IF EXISTS RemoveInstructorAssignment $$

CREATE PROCEDURE RemoveInstructorAssignment(
    IN p_ID VARCHAR(5),
    IN p_course_id VARCHAR(8),
    IN p_sec_id VARCHAR(8),
    IN p_semester VARCHAR(6),
    IN p_year NUMERIC(4,0)
)
BEGIN
    DELETE FROM teaches
    WHERE ID = p_ID AND course_id = p_course_id AND sec_id = p_sec_id AND semester = p_semester AND year = p_year;
END $$

DROP PROCEDURE IF EXISTS GetInstructorSections $$

CREATE PROCEDURE GetInstructorSections(
    IN p_ID VARCHAR(5)
)
BEGIN
    SELECT s.* FROM section AS s
    JOIN teaches AS t ON s.course_id = t.course_id AND s.sec_id = t.sec_id AND s.semester = t.semester AND s.year = t.year
    WHERE t.ID = p_ID;
END $$

DELIMITER ;

# --------------------------------------------------------------------------------
# Grading Procedures

DELIMITER $$

DROP PROCEDURE IF EXISTS GiveGrade $$

CREATE PROCEDURE GiveGrade(
    IN p_ID VARCHAR(5),
    IN p_course_id VARCHAR(8),
    IN p_sec_id VARCHAR(8),
    IN p_semester VARCHAR(6),
    IN p_year NUMERIC(4,0),
    IN p_grade VARCHAR(2)
)
BEGIN
    UPDATE takes
    SET grade = p_grade
    WHERE ID = p_ID AND course_id = p_course_id AND sec_id = p_sec_id AND semester = p_semester AND year = p_year;
END $$

DROP PROCEDURE IF EXISTS GetStudentGrades $$

CREATE PROCEDURE GetStudentGrades(
    IN p_ID VARCHAR(5)
)
BEGIN
    SELECT t.course_id, c.title, t.sec_id, t.semester, t.year, t.grade FROM takes AS t
    JOIN course AS c ON t.course_id = c.course_id
    WHERE t.ID = p_ID AND t.grade IS NOT NULL;
END $$

DELIMITER ;

# --------------------------------------------------------------------------------
# Advisor Procedures

DELIMITER $$

DROP PROCEDURE IF EXISTS AssignAdvisor $$

CREATE PROCEDURE AssignAdvisor(
    IN p_s_ID VARCHAR(5),
    IN p_i_ID VARCHAR(5)
)
BEGIN
    INSERT INTO advisor (s_ID, i_ID)
    VALUES (p_s_ID, p_i_ID);
END $$

DROP PROCEDURE IF EXISTS RemoveAdvisor $$

CREATE PROCEDURE RemoveAdvisor(
    IN p_s_ID VARCHAR(5)
)
BEGIN
    DELETE FROM advisor
    WHERE s_ID = p_s_ID;
END $$

DELIMITER ;

# --------------------------------------------------------------------------------
# Prerequisite Procedures

DELIMITER $$

DROP PROCEDURE IF EXISTS AddPrerequisite $$

CREATE PROCEDURE AddPrerequisite(
    IN p_course_id VARCHAR(8),
    IN p_prereq_id VARCHAR(8)
)
BEGIN
    INSERT INTO prereq (course_id, prereq_id)
    VALUES (p_course_id, p_prereq_id);
END $$

DROP PROCEDURE IF EXISTS RemovePrerequisite $$

CREATE PROCEDURE RemovePrerequisite(
    IN p_course_id VARCHAR(8),
    IN p_prereq_id VARCHAR(8)
)
BEGIN
    DELETE FROM prereq
    WHERE course_id = p_course_id AND prereq_id = p_prereq_id;
END $$

DELIMITER ;

# --------------------------------------------------------------------------------
