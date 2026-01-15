-- SQL Script để tạo các bảng theo database schema
-- Chạy script này trước khi import dữ liệu

-- Tạo bảng FACULTY
CREATE TABLE IF NOT EXISTS FACULTY (
    id BIGINT PRIMARY KEY,
    faculty_code VARCHAR(50) UNIQUE NOT NULL,
    faculty_name VARCHAR(255)
);

-- Tạo bảng PROGRAM
CREATE TABLE IF NOT EXISTS PROGRAM (
    id BIGINT PRIMARY KEY,
    program_code VARCHAR(50) NOT NULL,
    program_name VARCHAR(255),
    faculty_id BIGINT,
    FOREIGN KEY (faculty_id) REFERENCES FACULTY(id)
);

-- Tạo bảng AUTHOR
CREATE TABLE IF NOT EXISTS AUTHOR (
    id BIGINT PRIMARY KEY,
    full_name VARCHAR(255) NOT NULL,
    gender VARCHAR(20),
    nationality VARCHAR(100),
    author_type VARCHAR(50)
);

-- Tạo bảng PUBLICATION
CREATE TABLE IF NOT EXISTS PUBLICATION (
    id BIGINT PRIMARY KEY,
    title TEXT NOT NULL,
    source_title VARCHAR(255),
    document_type VARCHAR(100),
    doi VARCHAR(255),
    eid VARCHAR(255),
    cited_count INT,
    quality VARCHAR(10),
    top_flag BOOLEAN,
    indexing VARCHAR(50),
    published_date DATE,
    published_year INT,
    note TEXT,
    vnu_cooperation BOOLEAN,
    domestic_cooperation BOOLEAN,
    international_cooperation BOOLEAN
);

-- Tạo bảng PUBLICATION_AUTHOR (junction table)
CREATE TABLE IF NOT EXISTS PUBLICATION_AUTHOR (
    publication_id BIGINT NOT NULL,
    author_id BIGINT NOT NULL,
    author_order INT,
    is_corresponding BOOLEAN,
    is_vju_author BOOLEAN NOT NULL DEFAULT FALSE,
    is_first_vju_author BOOLEAN,
    is_corresponding_vju_author BOOLEAN,
    faculty_id BIGINT,
    program_id BIGINT,
    PRIMARY KEY (publication_id, author_id),
    FOREIGN KEY (publication_id) REFERENCES PUBLICATION(id),
    FOREIGN KEY (author_id) REFERENCES AUTHOR(id),
    FOREIGN KEY (faculty_id) REFERENCES FACULTY(id),
    FOREIGN KEY (program_id) REFERENCES PROGRAM(id)
);

-- Tạo indexes để tăng tốc độ query
CREATE INDEX IF NOT EXISTS idx_publication_doi ON PUBLICATION(doi);
CREATE INDEX IF NOT EXISTS idx_publication_eid ON PUBLICATION(eid);
CREATE INDEX IF NOT EXISTS idx_publication_year ON PUBLICATION(published_year);
CREATE INDEX IF NOT EXISTS idx_author_name ON AUTHOR(full_name);
CREATE INDEX IF NOT EXISTS idx_pub_auth_pub ON PUBLICATION_AUTHOR(publication_id);
CREATE INDEX IF NOT EXISTS idx_pub_auth_author ON PUBLICATION_AUTHOR(author_id);


