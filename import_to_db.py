"""
Script để import dữ liệu đã làm sạch vào database.
Hỗ trợ PostgreSQL và MySQL.
"""

import pandas as pd
import sys

try:
    from sqlalchemy import create_engine, text
    from sqlalchemy.exc import SQLAlchemyError
except ImportError:
    print("Cần cài đặt sqlalchemy: pip install sqlalchemy")
    sys.exit(1)

def get_database_connection(db_type='postgresql', host='localhost', port=5432, 
                          database='publication_db', user='postgres', password=''):
    """
    Tạo database connection.
    
    Args:
        db_type: 'postgresql' hoặc 'mysql'
        host: database host
        port: database port
        database: database name
        user: username
        password: password
    """
    if db_type.lower() == 'postgresql':
        connection_string = f'postgresql://{user}:{password}@{host}:{port}/{database}'
    elif db_type.lower() == 'mysql':
        connection_string = f'mysql+pymysql://{user}:{password}@{host}:{port}/{database}'
    else:
        raise ValueError("db_type phải là 'postgresql' hoặc 'mysql'")
    
    try:
        engine = create_engine(connection_string)
        # Test connection
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print(f"✓ Kết nối database thành công!")
        return engine
    except Exception as e:
        print(f"✗ Lỗi kết nối database: {e}")
        sys.exit(1)

def clean_dataframe_for_db(df, table_name):
    """Clean dataframe để phù hợp với database."""
    df = df.copy()
    
    # Replace empty strings with None
    df = df.replace('', None)
    df = df.replace(r'^\s*$', None, regex=True)
    
    # Identify boolean columns based on table name and column names
    boolean_columns = []
    if 'publication' in table_name.lower():
        boolean_columns = ['top_flag', 'vnu_cooperation', 'domestic_cooperation', 'international_cooperation']
    elif 'publication_author' in table_name.lower():
        boolean_columns = ['is_corresponding', 'is_vju_author', 'is_first_vju_author', 'is_corresponding_vju_author']
    
    # Convert boolean columns
    for col in boolean_columns:
        if col in df.columns:
            df[col] = df[col].apply(lambda x: 
                True if str(x).lower() == 'true' 
                else False if str(x).lower() == 'false' 
                else None if pd.isna(x) or str(x).lower() in ['none', 'nan', '', 'null']
                else None
            )
    
    return df

def import_data(engine, csv_file, table_name, if_exists='replace'):
    """
    Import data từ CSV vào database table.
    
    Args:
        engine: SQLAlchemy engine
        csv_file: path to CSV file
        table_name: target table name
        if_exists: 'replace', 'append', or 'fail'
    """
    try:
        print(f"\nĐang import {csv_file} vào bảng {table_name}...")
        
        # Read CSV
        df = pd.read_csv(csv_file)
        
        # Clean data
        df = clean_dataframe_for_db(df, table_name)
        
        # Import to database
        df.to_sql(
            table_name.lower(),  # Convert to lowercase for table name
            engine,
            if_exists=if_exists,
            index=False,
            method='multi',
            chunksize=1000
        )
        
        print(f"✓ Đã import {len(df)} rows vào bảng {table_name}")
        return True
        
    except Exception as e:
        print(f"✗ Lỗi khi import {csv_file}: {e}")
        return False

def main():
    print("="*60)
    print("IMPORT DỮ LIỆU VÀO DATABASE")
    print("="*60)
    
    # Database configuration
    # Thay đổi các thông tin này theo database của bạn
    DB_TYPE = 'postgresql'  # hoặc 'mysql'
    DB_HOST = 'localhost'
    DB_PORT = 5432  # PostgreSQL default: 5432, MySQL default: 3306
    DB_NAME = 'publication_db'
    DB_USER = 'postgres'
    DB_PASSWORD = input("Nhập password database (hoặc Enter nếu không có): ").strip()
    
    # Create database connection
    engine = get_database_connection(
        db_type=DB_TYPE,
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )
    
    # Import data theo thứ tự (quan trọng vì có foreign keys)
    print("\n" + "="*60)
    print("BẮT ĐẦU IMPORT DỮ LIỆU")
    print("="*60)
    
    # 1. Import FACULTY trước (không có foreign key)
    import_data(engine, 'cleaned_faculties.csv', 'FACULTY', if_exists='replace')
    
    # 2. Import PROGRAM (có foreign key đến FACULTY)
    import_data(engine, 'cleaned_programs.csv', 'PROGRAM', if_exists='replace')
    
    # 3. Import AUTHOR (không có foreign key)
    import_data(engine, 'cleaned_authors.csv', 'AUTHOR', if_exists='replace')
    
    # 4. Import PUBLICATION (không có foreign key)
    import_data(engine, 'cleaned_publications.csv', 'PUBLICATION', if_exists='replace')
    
    # 5. Import PUBLICATION_AUTHOR cuối cùng (có nhiều foreign keys)
    import_data(engine, 'cleaned_publication_authors.csv', 'PUBLICATION_AUTHOR', if_exists='replace')
    
    print("\n" + "="*60)
    print("HOÀN TẤT IMPORT DỮ LIỆU!")
    print("="*60)
    
    # Verify data
    print("\nĐang kiểm tra dữ liệu đã import...")
    with engine.connect() as conn:
        tables = ['faculty', 'program', 'author', 'publication', 'publication_author']
        for table in tables:
            result = conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
            count = result.scalar()
            print(f"  {table}: {count} rows")

if __name__ == '__main__':
    main()

