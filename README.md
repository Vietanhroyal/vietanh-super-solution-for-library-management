# Data Cleaning Script for Research Publication Database

Script Python để làm sạch và chuyển đổi dữ liệu publication từ CSV sang format phù hợp với database schema.

## Database Schema

Script này tạo ra 5 bảng normalized:

1. **PUBLICATION**: Thông tin về các publication
2. **AUTHOR**: Thông tin về các tác giả
3. **FACULTY**: Thông tin về các khoa
4. **PROGRAM**: Thông tin về các chương trình đào tạo
5. **PUBLICATION_AUTHOR**: Bảng junction giữa publication và author

## Cài đặt

```bash
pip install pandas numpy
```

## Sử dụng

1. Đặt file CSV input vào cùng thư mục với script: `Research Publication Dashboard (3) - Data.csv`

2. Chạy script:
```bash
python clean_data.py
```

3. Script sẽ tạo ra 5 file CSV đã được làm sạch:
   - `cleaned_publications.csv`
   - `cleaned_authors.csv`
   - `cleaned_faculties.csv`
   - `cleaned_programs.csv`
   - `cleaned_publication_authors.csv`

## Các tính năng

- **Parse authors**: Tự động parse danh sách tác giả từ format "Name (ID); Name2 (ID2); ..."
- **Normalize author names**: Chuẩn hóa tên tác giả từ format "Last, First" sang "First Last"
- **Date parsing**: Parse và chuyển đổi ngày tháng từ format "Oct-25" sang "YYYY-MM-DD"
- **Boolean conversion**: Chuyển đổi YES/NO thành boolean values
- **Data type handling**: Đảm bảo các kiểu dữ liệu đúng (int, date, boolean)
- **Missing value handling**: Xử lý các giá trị null/empty
- **Deduplication**: Loại bỏ các bản ghi trùng lặp

## Lưu ý

- Tên tác giả có thể vẫn còn một số duplicate do cách viết khác nhau (ví dụ: "Dang Minh Hieu" vs "Hieu M. Dang"). Có thể cần review thủ công hoặc sử dụng fuzzy matching để merge.
- Một số trường có thể null nếu không có trong dữ liệu nguồn.
- Author order được lấy từ thứ tự trong cột "Authors" của CSV.

## Output Schema

### PUBLICATION
- id, title, source_title, document_type, doi, eid, cited_count, quality, top_flag, indexing, published_date, published_year, note, vnu_cooperation, domestic_cooperation, international_cooperation

### AUTHOR
- id, full_name, gender, nationality, author_type

### FACULTY
- id, faculty_code, faculty_name

### PROGRAM
- id, program_code, program_name, faculty_id

### PUBLICATION_AUTHOR
- publication_id, author_id, author_order, is_corresponding, is_vju_author, is_first_vju_author, is_corresponding_vju_author, faculty_id, program_id

