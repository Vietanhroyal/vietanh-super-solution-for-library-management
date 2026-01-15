"""
Script de query SQLite database.
Vi du cach su dung database.
"""

import sqlite3
import sys
import io

# Fix encoding for Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def connect_db(db_file='publication_db.sqlite'):
    """Ket noi den database."""
    try:
        conn = sqlite3.connect(db_file)
        conn.row_factory = sqlite3.Row  # De co the truy cap bang ten column
        return conn
    except Exception as e:
        print(f"Loi ket noi database: {e}")
        return None

def query_publications_by_year(conn, year=None):
    """Tim publications theo nam."""
    cursor = conn.cursor()
    if year:
        cursor.execute("""
            SELECT id, title, quality, published_year
            FROM PUBLICATION
            WHERE published_year = ?
            ORDER BY published_year DESC
        """, (year,))
    else:
        cursor.execute("""
            SELECT id, title, quality, published_year
            FROM PUBLICATION
            ORDER BY published_year DESC
            LIMIT 10
        """)
    
    print("\nPublications:")
    for row in cursor.fetchall():
        title = row['title'][:70] + "..." if len(row['title']) > 70 else row['title']
        print(f"  [{row['id']}] {title}")
        print(f"      Year: {row['published_year']}, Quality: {row['quality']}")

def query_author_publications(conn, author_name):
    """Tim publications cua mot author."""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.id, p.title, p.published_year, pa.is_first_vju_author, pa.is_corresponding_vju_author
        FROM PUBLICATION p
        JOIN PUBLICATION_AUTHOR pa ON p.id = pa.publication_id
        JOIN AUTHOR a ON pa.author_id = a.id
        WHERE a.full_name LIKE ?
        ORDER BY p.published_year DESC
    """, (f'%{author_name}%',))
    
    results = cursor.fetchall()
    if results:
        print(f"\nPublications cua author '{author_name}':")
        for row in results:
            title = row['title'][:70] + "..." if len(row['title']) > 70 else row['title']
            first = " (First VJU)" if row['is_first_vju_author'] else ""
            corr = " (Corresponding VJU)" if row['is_corresponding_vju_author'] else ""
            print(f"  [{row['id']}] {title}{first}{corr}")
            print(f"      Year: {row['published_year']}")
    else:
        print(f"Khong tim thay publications cua author '{author_name}'")

def query_statistics(conn):
    """Thong ke tong quan."""
    cursor = conn.cursor()
    
    # Total counts
    cursor.execute("SELECT COUNT(*) FROM PUBLICATION")
    total_pubs = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM AUTHOR")
    total_authors = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM PUBLICATION_AUTHOR WHERE is_vju_author = 1")
    vju_relationships = cursor.fetchone()[0]
    
    # Publications by year
    cursor.execute("""
        SELECT published_year, COUNT(*) as count
        FROM PUBLICATION
        WHERE published_year IS NOT NULL
        GROUP BY published_year
        ORDER BY published_year DESC
    """)
    pubs_by_year = cursor.fetchall()
    
    # Top authors
    cursor.execute("""
        SELECT a.full_name, COUNT(pa.publication_id) as pub_count
        FROM AUTHOR a
        JOIN PUBLICATION_AUTHOR pa ON a.id = pa.author_id
        WHERE pa.is_vju_author = 1
        GROUP BY a.id, a.full_name
        ORDER BY pub_count DESC
        LIMIT 10
    """)
    top_authors = cursor.fetchall()
    
    print("\n" + "="*60)
    print("THONG KE TONG QUAN")
    print("="*60)
    print(f"\nTong so publications: {total_pubs}")
    print(f"Tong so authors: {total_authors}")
    print(f"VJU author relationships: {vju_relationships}")
    
    print("\nPublications theo nam:")
    for row in pubs_by_year:
        print(f"  {row['published_year']}: {row['count']} publications")
    
    print("\nTop 10 VJU authors (so luong publications):")
    for i, row in enumerate(top_authors, 1):
        print(f"  {i}. {row['full_name']}: {row['pub_count']} publications")

def main():
    db_file = 'publication_db.sqlite'
    
    print("="*60)
    print("QUERY SQLITE DATABASE")
    print("="*60)
    
    conn = connect_db(db_file)
    if not conn:
        return
    
    try:
        # Thong ke
        query_statistics(conn)
        
        # Query examples
        print("\n" + "="*60)
        print("VI DU QUERIES")
        print("="*60)
        
        # Publications 2025
        print("\n--- Publications nam 2025 ---")
        query_publications_by_year(conn, 2025)
        
        # Author publications
        print("\n--- Publications cua 'Nguyen Tien Dung' ---")
        query_author_publications(conn, "Nguyen Tien Dung")
        
    finally:
        conn.close()
        print("\n" + "="*60)
        print("Da dong ket noi database")
        print("="*60)

if __name__ == '__main__':
    main()


