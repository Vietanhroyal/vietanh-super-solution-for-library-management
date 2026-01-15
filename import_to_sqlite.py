"""
Script de import du lieu da lam sach vao SQLite database.
SQLite khong can server, chi can file .db
"""

import pandas as pd
import sqlite3
import os
import sys
import io
from datetime import datetime

# Fix encoding for Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def create_database(db_file='publication_db.sqlite'):
    """Tao SQLite database va tables."""
    print(f"Dang tao database: {db_file}")
    
    # Xoa file cu neu co
    if os.path.exists(db_file):
        os.remove(db_file)
        print(f"  Da xoa file cu: {db_file}")
    
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()
    
    # Tạo bảng FACULTY
    cursor.execute('''
        CREATE TABLE FACULTY (
            id INTEGER PRIMARY KEY,
            faculty_code TEXT UNIQUE NOT NULL,
            faculty_name TEXT
        )
    ''')
    
    # Tạo bảng PROGRAM
    cursor.execute('''
        CREATE TABLE PROGRAM (
            id INTEGER PRIMARY KEY,
            program_code TEXT NOT NULL,
            program_name TEXT,
            faculty_id INTEGER,
            FOREIGN KEY (faculty_id) REFERENCES FACULTY(id)
        )
    ''')
    
    # Tạo bảng AUTHOR
    cursor.execute('''
        CREATE TABLE AUTHOR (
            id INTEGER PRIMARY KEY,
            full_name TEXT NOT NULL,
            gender TEXT,
            nationality TEXT,
            author_type TEXT
        )
    ''')
    
    # Tạo bảng PUBLICATION
    cursor.execute('''
        CREATE TABLE PUBLICATION (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            source_title TEXT,
            document_type TEXT,
            doi TEXT,
            eid TEXT,
            cited_count INTEGER,
            quality TEXT,
            top_flag INTEGER,
            indexing TEXT,
            published_date TEXT,
            published_year INTEGER,
            note TEXT,
            vnu_cooperation INTEGER,
            domestic_cooperation INTEGER,
            international_cooperation INTEGER
        )
    ''')
    
    # Tạo bảng PUBLICATION_AUTHOR
    cursor.execute('''
        CREATE TABLE PUBLICATION_AUTHOR (
            publication_id INTEGER NOT NULL,
            author_id INTEGER NOT NULL,
            author_order INTEGER,
            is_corresponding INTEGER,
            is_vju_author INTEGER NOT NULL DEFAULT 0,
            is_first_vju_author INTEGER,
            is_corresponding_vju_author INTEGER,
            faculty_id INTEGER,
            program_id INTEGER,
            PRIMARY KEY (publication_id, author_id),
            FOREIGN KEY (publication_id) REFERENCES PUBLICATION(id),
            FOREIGN KEY (author_id) REFERENCES AUTHOR(id),
            FOREIGN KEY (faculty_id) REFERENCES FACULTY(id),
            FOREIGN KEY (program_id) REFERENCES PROGRAM(id)
        )
    ''')
    
    # Tạo indexes
    cursor.execute('CREATE INDEX idx_publication_doi ON PUBLICATION(doi)')
    cursor.execute('CREATE INDEX idx_publication_eid ON PUBLICATION(eid)')
    cursor.execute('CREATE INDEX idx_publication_year ON PUBLICATION(published_year)')
    cursor.execute('CREATE INDEX idx_author_name ON AUTHOR(full_name)')
    cursor.execute('CREATE INDEX idx_pub_auth_pub ON PUBLICATION_AUTHOR(publication_id)')
    cursor.execute('CREATE INDEX idx_pub_auth_author ON PUBLICATION_AUTHOR(author_id)')
    
    conn.commit()
    print(f"  OK: Da tao database va tables")
    
    return conn

def convert_boolean(value):
    """Convert boolean values từ CSV."""
    if pd.isna(value) or value == '' or value is None:
        return None
    value_str = str(value).strip().lower()
    if value_str == 'true':
        return 1
    elif value_str == 'false':
        return 0
    return None

def import_csv_to_sqlite(conn, csv_file, table_name, order=0):
    """Import CSV file vao SQLite table."""
    try:
        print(f"\n[{order}] Dang import {csv_file} vao bang {table_name}...")
        
        # Read CSV
        df = pd.read_csv(csv_file)
        
        # Clean data
        df = df.replace('', None)
        df = df.replace('nan', None)
        
        # Convert boolean columns
        if 'publication' in table_name.lower():
            bool_cols = ['top_flag', 'vnu_cooperation', 'domestic_cooperation', 'international_cooperation']
            for col in bool_cols:
                if col in df.columns:
                    df[col] = df[col].apply(convert_boolean)
        
        if 'publication_author' in table_name.lower():
            bool_cols = ['is_corresponding', 'is_vju_author', 'is_first_vju_author', 'is_corresponding_vju_author']
            for col in bool_cols:
                if col in df.columns:
                    df[col] = df[col].apply(convert_boolean)
        
        # Import to SQLite
        df.to_sql(
            table_name,
            conn,
            if_exists='append',
            index=False,
            method='multi',
            chunksize=1000
        )
        
        print(f"  OK: Da import {len(df)} rows")
        return True
        
    except Exception as e:
        print(f"  ERROR: Loi: {e}")
        import traceback
        traceback.print_exc()
        return False

def verify_data(conn):
    """Kiem tra du lieu da import."""
    print("\n" + "="*60)
    print("KIEM TRA DU LIEU DA IMPORT")
    print("="*60)
    
    cursor = conn.cursor()
    tables = ['FACULTY', 'PROGRAM', 'AUTHOR', 'PUBLICATION', 'PUBLICATION_AUTHOR']
    
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"  {table}: {count} rows")
    
    # Test mot so queries
    print("\n" + "="*60)
    print("SAMPLE QUERIES")
    print("="*60)
    
    # Top 5 publications
    cursor.execute("""
        SELECT id, title, published_year, quality 
        FROM PUBLICATION 
        ORDER BY published_year DESC 
        LIMIT 5
    """)
    print("\nTop 5 publications moi nhat:")
    for row in cursor.fetchall():
        title = str(row[1])[:60] if row[1] else ""
        print(f"  [{row[0]}] {title}... ({row[2]}, {row[3]})")
    
    # Top 5 authors
    cursor.execute("""
        SELECT id, full_name, author_type, nationality 
        FROM AUTHOR 
        WHERE author_type IS NOT NULL
        LIMIT 5
    """)
    print("\nTop 5 authors:")
    for row in cursor.fetchall():
        print(f"  [{row[0]}] {row[1]} ({row[2]}, {row[3]})")
    
    # Statistics
    cursor.execute("""
        SELECT 
            COUNT(DISTINCT pa.publication_id) as total_pubs,
            COUNT(DISTINCT pa.author_id) as total_authors,
            COUNT(*) as total_relationships
        FROM PUBLICATION_AUTHOR pa
    """)
    stats = cursor.fetchone()
    print(f"\nThong ke:")
    print(f"  Tong so publications: {stats[0]}")
    print(f"  Tong so authors: {stats[1]}")
    print(f"  Tong so relationships: {stats[2]}")

def main():
    print("="*60)
    print("IMPORT DU LIEU VAO SQLITE DATABASE")
    print("="*60)
    
    db_file = 'publication_db.sqlite'
    
    # Tao database va tables
    conn = create_database(db_file)
    
    try:
        # Import data theo thu tu (quan trong vi co foreign keys)
        print("\n" + "="*60)
        print("BAT DAU IMPORT DU LIEU")
        print("="*60)
        
        success = True
        
        # 1. Import FACULTY truoc (khong co foreign key)
        success &= import_csv_to_sqlite(conn, 'cleaned_faculties.csv', 'FACULTY', 1)
        
        # 2. Import PROGRAM (co foreign key den FACULTY)
        success &= import_csv_to_sqlite(conn, 'cleaned_programs.csv', 'PROGRAM', 2)
        
        # 3. Import AUTHOR (khong co foreign key)
        success &= import_csv_to_sqlite(conn, 'cleaned_authors.csv', 'AUTHOR', 3)
        
        # 4. Import PUBLICATION (khong co foreign key)
        success &= import_csv_to_sqlite(conn, 'cleaned_publications.csv', 'PUBLICATION', 4)
        
        # 5. Import PUBLICATION_AUTHOR cuoi cung (co nhieu foreign keys)
        success &= import_csv_to_sqlite(conn, 'cleaned_publication_authors.csv', 'PUBLICATION_AUTHOR', 5)
        
        if success:
            conn.commit()
            print("\n" + "="*60)
            print("SUCCESS: HOAN TAT IMPORT DU LIEU!")
            print("="*60)
            print(f"\nDatabase file: {db_file}")
            print(f"File size: {os.path.getsize(db_file) / 1024:.2f} KB")
            
            # Verify data
            verify_data(conn)
            
        else:
            print("\nERROR: Co loi xay ra trong qua trinh import!")
            conn.rollback()
    
    finally:
        conn.close()
        print(f"\nOK: Da dong ket noi database")

if __name__ == '__main__':
    main()

