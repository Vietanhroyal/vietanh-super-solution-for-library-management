# Hướng Dẫn Import Dữ Liệu Vào Database

## Bước 1: Chuẩn bị Database

### Option A: PostgreSQL

1. Cài đặt PostgreSQL (nếu chưa có)
2. Tạo database:
```sql
CREATE DATABASE publication_db;
```

3. Cài đặt Python packages:
```bash
pip install sqlalchemy psycopg2-binary pandas
```

### Option B: MySQL

1. Cài đặt MySQL (nếu chưa có)
2. Tạo database:
```sql
CREATE DATABASE publication_db;
```

3. Cài đặt Python packages:
```bash
pip install sqlalchemy pymysql pandas
```

## Bước 2: Tạo Tables

### Cách 1: Dùng SQL Script (Khuyến nghị)

1. Mở PostgreSQL/MySQL client hoặc pgAdmin/phpMyAdmin
2. Chạy file `create_tables.sql`:
   - PostgreSQL: `psql -U postgres -d publication_db -f create_tables.sql`
   - MySQL: `mysql -u root -p publication_db < create_tables.sql`
   - Hoặc copy/paste nội dung vào SQL client

### Cách 2: Dùng Python Script

Script sẽ tự động tạo tables nếu chưa tồn tại (sử dụng `IF NOT EXISTS`).

## Bước 3: Import Dữ Liệu

### Cách 1: Dùng Python Script (Khuyến nghị)

1. Chỉnh sửa thông tin database trong `import_to_db.py`:
```python
DB_TYPE = 'postgresql'  # hoặc 'mysql'
DB_HOST = 'localhost'
DB_PORT = 5432  # PostgreSQL: 5432, MySQL: 3306
DB_NAME = 'publication_db'
DB_USER = 'postgres'
```

2. Chạy script:
```bash
python import_to_db.py
```

3. Nhập password khi được yêu cầu

### Cách 2: Import trực tiếp bằng SQL (PostgreSQL)

```sql
-- Import FACULTY
\copy FACULTY FROM 'cleaned_faculties.csv' WITH CSV HEADER;

-- Import PROGRAM
\copy PROGRAM FROM 'cleaned_programs.csv' WITH CSV HEADER;

-- Import AUTHOR
\copy AUTHOR FROM 'cleaned_authors.csv' WITH CSV HEADER;

-- Import PUBLICATION
\copy PUBLICATION FROM 'cleaned_publications.csv' WITH CSV HEADER;

-- Import PUBLICATION_AUTHOR
\copy PUBLICATION_AUTHOR FROM 'cleaned_publication_authors.csv' WITH CSV HEADER;
```

### Cách 3: Dùng pgAdmin/phpMyAdmin

1. Mở pgAdmin (PostgreSQL) hoặc phpMyAdmin (MySQL)
2. Chọn database `publication_db`
3. Right-click vào table → Import
4. Chọn file CSV tương ứng
5. Import theo thứ tự: FACULTY → PROGRAM → AUTHOR → PUBLICATION → PUBLICATION_AUTHOR

## Bước 4: Kiểm tra Dữ Liệu

Chạy các query sau để kiểm tra:

```sql
-- Đếm số records trong mỗi bảng
SELECT 'FACULTY' as table_name, COUNT(*) as count FROM FACULTY
UNION ALL
SELECT 'PROGRAM', COUNT(*) FROM PROGRAM
UNION ALL
SELECT 'AUTHOR', COUNT(*) FROM AUTHOR
UNION ALL
SELECT 'PUBLICATION', COUNT(*) FROM PUBLICATION
UNION ALL
SELECT 'PUBLICATION_AUTHOR', COUNT(*) FROM PUBLICATION_AUTHOR;

-- Xem sample data
SELECT * FROM PUBLICATION LIMIT 5;
SELECT * FROM AUTHOR LIMIT 5;
SELECT * FROM PUBLICATION_AUTHOR LIMIT 5;
```

## Lưu Ý Quan Trọng

1. **Thứ tự import**: Phải import theo thứ tự vì có foreign key constraints:
   - FACULTY (trước)
   - PROGRAM (sau FACULTY)
   - AUTHOR (độc lập)
   - PUBLICATION (độc lập)
   - PUBLICATION_AUTHOR (cuối cùng, có nhiều foreign keys)

2. **Boolean values**: CSV có thể có "True"/"False" hoặc empty. Script Python sẽ tự động convert.

3. **NULL values**: Các giá trị empty trong CSV sẽ được convert thành NULL trong database.

4. **Case sensitivity**: 
   - PostgreSQL: table names là case-sensitive, script sẽ convert thành lowercase
   - MySQL: table names không case-sensitive

## Troubleshooting

### Lỗi: "relation does not exist"
- Đảm bảo đã chạy `create_tables.sql` trước
- Kiểm tra tên database và connection

### Lỗi: "foreign key constraint fails"
- Kiểm tra thứ tự import
- Đảm bảo FACULTY và PROGRAM đã được import trước PUBLICATION_AUTHOR

### Lỗi: "duplicate key value"
- Dùng `if_exists='replace'` để xóa dữ liệu cũ trước khi import mới
- Hoặc dùng `if_exists='append'` nếu muốn thêm vào dữ liệu hiện có

## Quick Start (PostgreSQL)

```bash
# 1. Tạo database
createdb publication_db

# 2. Tạo tables
psql -U postgres -d publication_db -f create_tables.sql

# 3. Import data
python import_to_db.py
```

## Quick Start (MySQL)

```bash
# 1. Tạo database
mysql -u root -p -e "CREATE DATABASE publication_db;"

# 2. Tạo tables
mysql -u root -p publication_db < create_tables.sql

# 3. Import data
python import_to_db.py
```


