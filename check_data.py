"""
Script de kiem tra du lieu truoc khi import vao database.
"""

import pandas as pd
import sys
import io

# Fix encoding for Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def check_data():
    """Kiem tra tinh hop le cua du lieu."""
    print("="*60)
    print("KIEM TRA DU LIEU TRUOC KHI IMPORT")
    print("="*60)
    
    files = {
        'FACULTY': 'cleaned_faculties.csv',
        'PROGRAM': 'cleaned_programs.csv',
        'AUTHOR': 'cleaned_authors.csv',
        'PUBLICATION': 'cleaned_publications.csv',
        'PUBLICATION_AUTHOR': 'cleaned_publication_authors.csv'
    }
    
    all_ok = True
    
    for table_name, file_path in files.items():
        print(f"\n📋 Kiểm tra {table_name} ({file_path})...")
        try:
            df = pd.read_csv(file_path)
            print(f"  OK: Doc file thanh cong: {len(df)} rows")
            
            # Check for required columns
            if table_name == 'FACULTY':
                required = ['id', 'faculty_code']
            elif table_name == 'PROGRAM':
                required = ['id', 'program_code', 'faculty_id']
            elif table_name == 'AUTHOR':
                required = ['id', 'full_name']
            elif table_name == 'PUBLICATION':
                required = ['id', 'title']
            elif table_name == 'PUBLICATION_AUTHOR':
                required = ['publication_id', 'author_id']
            
            missing = [col for col in required if col not in df.columns]
            if missing:
                print(f"  ERROR: Thieu columns: {missing}")
                all_ok = False
            else:
                print(f"  OK: Co du required columns")
            
            # Check for duplicates
            if 'id' in df.columns:
                duplicates = df[df['id'].duplicated()]
                if len(duplicates) > 0:
                    print(f"  ERROR: Co {len(duplicates)} duplicate IDs")
                    all_ok = False
                else:
                    print(f"  OK: Khong co duplicate IDs")
            
            # Check for nulls in required fields
            for col in required:
                null_count = df[col].isna().sum()
                if null_count > 0:
                    print(f"  WARNING: Co {null_count} NULL values trong {col}")
            
            # Check foreign keys
            if table_name == 'PROGRAM':
                # Check if faculty_id exists in FACULTY
                faculty_df = pd.read_csv('cleaned_faculties.csv')
                invalid_faculty = df[~df['faculty_id'].isin(faculty_df['id'])]
                if len(invalid_faculty) > 0:
                    print(f"  ERROR: Co {len(invalid_faculty)} rows voi faculty_id khong hop le")
                    all_ok = False
                else:
                    print(f"  OK: Tat ca faculty_id deu hop le")
            
            if table_name == 'PUBLICATION_AUTHOR':
                # Check publication_id
                pub_df = pd.read_csv('cleaned_publications.csv')
                invalid_pub = df[~df['publication_id'].isin(pub_df['id'])]
                if len(invalid_pub) > 0:
                    print(f"  ERROR: Co {len(invalid_pub)} rows voi publication_id khong hop le")
                    all_ok = False
                
                # Check author_id
                author_df = pd.read_csv('cleaned_authors.csv')
                invalid_author = df[~df['author_id'].isin(author_df['id'])]
                if len(invalid_author) > 0:
                    print(f"  ERROR: Co {len(invalid_author)} rows voi author_id khong hop le")
                    all_ok = False
                
                if len(invalid_pub) == 0 and len(invalid_author) == 0:
                    print(f"  OK: Tat ca foreign keys deu hop le")
            
        except Exception as e:
            print(f"  ✗ Lỗi: {e}")
            all_ok = False
    
    print("\n" + "="*60)
    if all_ok:
        print("SUCCESS: TAT CA DU LIEU DEU HOP LE - SAN SANG IMPORT!")
    else:
        print("WARNING: CO MOT SO VAN DE - VUI LONG KIEM TRA LAI!")
    print("="*60)
    
    return all_ok

if __name__ == '__main__':
    check_data()

