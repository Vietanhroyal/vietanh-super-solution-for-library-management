# Hướng Dẫn Import Dữ Liệu Vào Database

## ✅ Trạng Thái: Dữ Liệu Đã Sẵn Sàng!

Dữ liệu đã được kiểm tra và **hoàn toàn hợp lệ** để import vào database:
- ✓ 141 Publications
- ✓ 532 Authors  
- ✓ 2 Faculties
- ✓ 12 Programs
- ✓ 817 Publication-Author relationships

## 📋 Các Bước Import

### Bước 1: Cài Đặt Dependencies

```bash
pip install -r requirements.txt
```

Hoặc cài thủ công:
```bash
# Cho PostgreSQL
pip install sqlalchemy psycopg2-binary pandas

# Cho MySQL
pip install sqlalchemy pymysql pandas
```

### Bước 2: Tạo Database

**PostgreSQL:**
```sql
CREATE DATABASE publication_db;
```

**MySQL:**
```sql
CREATE DATABASE publication_db;
```

### Bước 3: Tạo Tables

Chạy file SQL để tạo các bảng:
```bash
# PostgreSQL
psql -U postgres -d publication_db -f create_tables.sql

# MySQL
mysql -u root -p publication_db < create_tables.sql
```

Hoặc mở file `create_tables.sql` và chạy trong SQL client (pgAdmin, phpMyAdmin, etc.)

### Bước 4: Import Dữ Liệu

**Cách 1: Dùng Python Script (Khuyến nghị)**

1. Mở file `import_to_db.py` và chỉnh sửa thông tin database:
```python
DB_TYPE = 'postgresql'  # hoặc 'mysql'
DB_HOST = 'localhost'
DB_PORT = 5432  # PostgreSQL: 5432, MySQL: 3306
DB_NAME = 'publication_db'
DB_USER = 'postgres'  # hoặc 'root' cho MySQL
```

2. Chạy script:
```bash
python import_to_db.py
```

3. Nhập password khi được yêu cầu

**Cách 2: Import Trực Tiếp (PostgreSQL)**

```sql
\copy FACULTY FROM 'cleaned_faculties.csv' WITH CSV HEADER;
\copy PROGRAM FROM 'cleaned_programs.csv' WITH CSV HEADER;
\copy AUTHOR FROM 'cleaned_authors.csv' WITH CSV HEADER;
\copy PUBLICATION FROM 'cleaned_publications.csv' WITH CSV HEADER;
\copy PUBLICATION_AUTHOR FROM 'cleaned_publication_authors.csv' WITH CSV HEADER;
```

**Cách 3: Dùng GUI (pgAdmin/phpMyAdmin)**

1. Mở pgAdmin (PostgreSQL) hoặc phpMyAdmin (MySQL)
2. Chọn database `publication_db`
3. Right-click vào từng table → Import
4. Import theo thứ tự:
   - FACULTY
   - PROGRAM
   - AUTHOR
   - PUBLICATION
   - PUBLICATION_AUTHOR

### Bước 5: Kiểm Tra

Chạy query để kiểm tra:
```sql
SELECT 'FACULTY' as table_name, COUNT(*) as count FROM FACULTY
UNION ALL
SELECT 'PROGRAM', COUNT(*) FROM PROGRAM
UNION ALL
SELECT 'AUTHOR', COUNT(*) FROM AUTHOR
UNION ALL
SELECT 'PUBLICATION', COUNT(*) FROM PUBLICATION
UNION ALL
SELECT 'PUBLICATION_AUTHOR', COUNT(*) FROM PUBLICATION_AUTHOR;
```

## ⚠️ Lưu Ý Quan Trọng

1. **Thứ tự import**: Phải import theo thứ tự vì có foreign key constraints
2. **Boolean values**: Script sẽ tự động convert "True"/"False" thành boolean
3. **NULL values**: Các giá trị empty sẽ được convert thành NULL

## 🔧 Troubleshooting

**Lỗi: "relation does not exist"**
- Đảm bảo đã chạy `create_tables.sql` trước

**Lỗi: "foreign key constraint fails"**
- Kiểm tra thứ tự import
- Đảm bảo FACULTY và PROGRAM đã được import trước

**Lỗi: "duplicate key value"**
- Script dùng `if_exists='replace'` để xóa dữ liệu cũ trước

## 📁 Files Đã Tạo

- `create_tables.sql` - SQL script để tạo tables
- `import_to_db.py` - Python script để import
- `check_data.py` - Script kiểm tra dữ liệu
- `IMPORT_GUIDE.md` - Hướng dẫn chi tiết (tiếng Anh)

## 🚀 Quick Start

```bash
# 1. Kiểm tra dữ liệu
python check_data.py

# 2. Tạo database và tables (dùng SQL client)
# 3. Import dữ liệu
python import_to_db.py
```

Done! 🎉

