# SQLite Database - Publication Data

## ✅ Database đã được tạo thành công!

**File:** `publication_db.sqlite` (172 KB)

## 📊 Dữ liệu trong database

- **141** Publications
- **532** Authors
- **2** Faculties (FATE, FISS)
- **12** Programs
- **817** Publication-Author relationships

## 🔍 Cách sử dụng

### 1. Query bằng Python

```python
import sqlite3

# Kết nối database
conn = sqlite3.connect('publication_db.sqlite')
cursor = conn.cursor()

# Query example
cursor.execute("SELECT * FROM PUBLICATION LIMIT 5")
for row in cursor.fetchall():
    print(row)

conn.close()
```

### 2. Query bằng SQLite Command Line

```bash
sqlite3 publication_db.sqlite

# Trong SQLite shell:
.tables
SELECT COUNT(*) FROM PUBLICATION;
SELECT * FROM PUBLICATION LIMIT 5;
.quit
```

### 3. Dùng script có sẵn

```bash
python query_db.py
```

## 📋 Các bảng trong database

1. **FACULTY** - Thông tin khoa
2. **PROGRAM** - Thông tin chương trình đào tạo
3. **AUTHOR** - Thông tin tác giả
4. **PUBLICATION** - Thông tin publication
5. **PUBLICATION_AUTHOR** - Bảng junction (quan hệ nhiều-nhiều)

## 🔧 Tools hỗ trợ

- **DB Browser for SQLite** (https://sqlitebrowser.org/) - GUI tool để xem và query database
- **SQLiteStudio** (https://sqlitestudio.pl/) - Another GUI tool
- **VS Code** với extension "SQLite Viewer"

## 📝 Ví dụ queries

### Tìm publications theo năm
```sql
SELECT * FROM PUBLICATION 
WHERE published_year = 2025 
ORDER BY published_year DESC;
```

### Tìm publications của một author
```sql
SELECT p.* 
FROM PUBLICATION p
JOIN PUBLICATION_AUTHOR pa ON p.id = pa.publication_id
JOIN AUTHOR a ON pa.author_id = a.id
WHERE a.full_name LIKE '%Nguyen Tien Dung%';
```

### Thống kê publications theo năm
```sql
SELECT published_year, COUNT(*) as count
FROM PUBLICATION
WHERE published_year IS NOT NULL
GROUP BY published_year
ORDER BY published_year DESC;
```

### Top authors (số lượng publications)
```sql
SELECT a.full_name, COUNT(pa.publication_id) as pub_count
FROM AUTHOR a
JOIN PUBLICATION_AUTHOR pa ON a.id = pa.author_id
WHERE pa.is_vju_author = 1
GROUP BY a.id, a.full_name
ORDER BY pub_count DESC
LIMIT 10;
```

## 🚀 Re-import dữ liệu

Nếu cần import lại:
```bash
python import_to_sqlite.py
```

Script sẽ tự động xóa file cũ và tạo lại database mới.

## 📦 Files liên quan

- `import_to_sqlite.py` - Script import dữ liệu vào SQLite
- `query_db.py` - Script query mẫu
- `publication_db.sqlite` - Database file

## ✅ Database đã sẵn sàng sử dụng!

Bạn có thể:
- Query trực tiếp bằng SQL
- Dùng với Python/Java/C#/etc.
- Import vào PostgreSQL/MySQL nếu cần
- Chia sẻ file .sqlite cho người khác


