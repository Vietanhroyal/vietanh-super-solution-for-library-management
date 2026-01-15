"""
Script để làm sạch và chuyển đổi dữ liệu publication từ CSV sang format phù hợp với database schema.
"""

import pandas as pd
import numpy as np
from datetime import datetime
import re
from typing import Dict, List, Tuple, Optional
import json

def normalize_author_name(name: str) -> str:
    """
    Normalize author name to a standard format.
    Handles variations like "Dang, Hieu M." -> "Dang Minh Hieu"
    """
    if not name or pd.isna(name):
        return ''
    
    name = str(name).strip()
    
    # If name contains comma, it's in "Last, First Middle" format
    if ',' in name:
        parts = [p.strip() for p in name.split(',')]
        if len(parts) >= 2:
            last_name = parts[0]
            first_parts = parts[1].split()
            # Reconstruct as "First Middle Last"
            normalized = ' '.join(first_parts + [last_name])
            return normalized
    
    return name

def parse_authors(authors_str: str) -> List[Dict]:
    """
    Parse chuỗi authors thành list các author dictionaries.
    Format: "Name (ID); Name2 (ID2); ..."
    """
    if pd.isna(authors_str) or authors_str == '':
        return []
    
    authors = []
    # Split by semicolon
    author_parts = authors_str.split(';')
    
    for part in author_parts:
        part = part.strip()
        if not part:
            continue
        
        # Extract name and ID using regex
        # Pattern: Name (ID) or just Name
        match = re.match(r'^(.+?)\s*\((\d+)\)\s*$', part)
        if match:
            name = match.group(1).strip()
            author_id = match.group(2).strip()
        else:
            name = part.strip()
            author_id = None
        
        # Normalize name
        normalized_name = normalize_author_name(name)
        
        authors.append({
            'full_name': normalized_name,
            'original_name': name,
            'scopus_id': author_id
        })
    
    return authors

def parse_date(date_str: str) -> Optional[str]:
    """
    Parse date string (e.g., "Oct-25", "Jan-24") thành format YYYY-MM-DD.
    Nếu chỉ có tháng-năm, set ngày = 01.
    """
    if pd.isna(date_str) or date_str == '':
        return None
    
    try:
        # Format: "Oct-25", "Jan-24", etc.
        date_str = str(date_str).strip()
        if '-' in date_str:
            month_str, year_str = date_str.split('-')
            # Convert month abbreviation to number
            month_map = {
                'Jan': '01', 'Feb': '02', 'Mar': '03', 'Apr': '04',
                'May': '05', 'Jun': '06', 'Jul': '07', 'Aug': '08',
                'Sep': '09', 'Oct': '10', 'Nov': '11', 'Dec': '12'
            }
            month = month_map.get(month_str, '01')
            # Handle 2-digit year
            if len(year_str) == 2:
                year = '20' + year_str if int(year_str) < 50 else '19' + year_str
            else:
                year = year_str
            return f"{year}-{month}-01"
    except:
        pass
    
    return None

def convert_yes_no(value: str) -> Optional[bool]:
    """Convert YES/NO/empty to boolean."""
    if pd.isna(value) or value == '':
        return None
    value_str = str(value).strip().upper()
    if value_str == 'YES':
        return True
    elif value_str == 'NO':
        return False
    return None

def clean_text(value: str) -> Optional[str]:
    """Clean text values."""
    if pd.isna(value) or value == '':
        return None
    return str(value).strip()

def get_faculty_code(faculty_name: str) -> Optional[str]:
    """Map faculty name to faculty code."""
    if pd.isna(faculty_name) or faculty_name == '':
        return None
    
    faculty_map = {
        'FATE': 'FATE',
        'FISS': 'FISS',
        # Add more mappings if needed
    }
    
    return faculty_map.get(str(faculty_name).strip().upper(), str(faculty_name).strip().upper())

def main():
    # Đọc CSV file
    print("Reading CSV file...")
    df = pd.read_csv('Research Publication Dashboard (3) - Data.csv')
    
    print(f"Total rows: {len(df)}")
    print(f"Columns: {df.columns.tolist()}")
    
    # Initialize data structures
    publications = {}  # key: (title, doi, eid) -> publication data
    authors = {}  # key: full_name -> author data
    faculties = {}  # key: faculty_code -> faculty data
    programs = {}  # key: (faculty_id, program_code) -> program data
    publication_authors = []  # list of publication-author relationships
    
    # Track IDs
    publication_id = 1
    author_id = 1
    faculty_id = 1
    program_id = 1
    
    # Process each row
    for idx, row in df.iterrows():
        # Get publication key (use DOI, EID, or Title as unique identifier)
        doi = clean_text(row.get('DOI', ''))
        eid = clean_text(row.get('EID', ''))
        title = clean_text(row.get('Title', ''))
        
        # Create publication key
        pub_key = None
        if doi:
            pub_key = f"DOI:{doi}"
        elif eid:
            pub_key = f"EID:{eid}"
        elif title:
            pub_key = f"TITLE:{title}"
        else:
            pub_key = f"ROW:{idx}"
        
        # Create or get publication
        if pub_key not in publications:
            # Parse published date
            published_date = parse_date(row.get('Published time', ''))
            published_year = None
            if published_date:
                try:
                    published_year = int(published_date.split('-')[0])
                except:
                    pass
            elif not pd.isna(row.get('Published year', '')):
                try:
                    published_year = int(row.get('Published year', ''))
                except:
                    pass
            
            # Get cited count
            cited_count = None
            if not pd.isna(row.get('Cited', '')):
                try:
                    cited_count = int(row.get('Cited', ''))
                except:
                    pass
            
            publications[pub_key] = {
                'id': publication_id,
                'title': title,
                'source_title': clean_text(row.get('Source Title', '')),
                'document_type': clean_text(row.get('Document Type', '')),
                'doi': doi,
                'eid': eid,
                'cited_count': cited_count,
                'quality': clean_text(row.get('Quality', '')),
                'top_flag': convert_yes_no(row.get('Top', '')),
                'indexing': clean_text(row.get('Scopus/WoS', '')),
                'published_date': published_date,
                'published_year': published_year,
                'note': clean_text(row.get('Note', '')),
                'vnu_cooperation': convert_yes_no(row.get('VNU cooperation', '')),
                'domestic_cooperation': convert_yes_no(row.get('Domestic cooperation', '')),
                'international_cooperation': convert_yes_no(row.get('International cooperation', ''))
            }
            publication_id += 1
        
        pub = publications[pub_key]
        
        # Process faculty
        faculty_code = get_faculty_code(row.get('Faculty', ''))
        faculty_obj = None
        if faculty_code:
            if faculty_code not in faculties:
                faculties[faculty_code] = {
                    'id': faculty_id,
                    'faculty_code': faculty_code,
                    'faculty_name': clean_text(row.get('Faculty', '')) or faculty_code
                }
                faculty_id += 1
            faculty_obj = faculties[faculty_code]
        
        # Process program
        program_code = clean_text(row.get('Program', ''))
        program_obj = None
        if program_code and faculty_obj:
            program_key = (faculty_obj['id'], program_code)
            if program_key not in programs:
                programs[program_key] = {
                    'id': program_id,
                    'program_code': program_code,
                    'program_name': program_code,  # Use code as name if not available
                    'faculty_id': faculty_obj['id']
                }
                program_id += 1
            program_obj = programs[program_key]
        
        # Parse all authors from Authors column first to get author order
        authors_str = row.get('Authors', '')
        parsed_authors = []
        if authors_str:
            parsed_authors = parse_authors(authors_str)
        
        # Process VJU author (the author in this row)
        vju_author_name = clean_text(row.get('VJU Author name', ''))
        vju_author_normalized = normalize_author_name(vju_author_name) if vju_author_name else None
        
        # Find VJU author in parsed authors list
        vju_author_order = None
        vju_author_in_list = False
        
        if vju_author_name and vju_author_name.upper() != 'VJU-STUDENT' and parsed_authors:
            # Try to match VJU author in the parsed authors list
            for order, author_info in enumerate(parsed_authors, start=1):
                parsed_name = author_info['full_name']
                original_name = author_info.get('original_name', '')
                
                # Match by normalized name or original name
                if (parsed_name == vju_author_normalized or 
                    original_name == vju_author_name or
                    vju_author_name in parsed_name or
                    parsed_name in vju_author_name):
                    vju_author_order = order
                    vju_author_in_list = True
                    # Use the parsed name for consistency
                    vju_author_normalized = parsed_name
                    break
        
        # Create or get VJU author
        if vju_author_name and vju_author_name.upper() != 'VJU-STUDENT':
            # Use normalized name if found in list, otherwise use original
            author_key = vju_author_normalized if vju_author_normalized else vju_author_name
            
            if author_key not in authors:
                authors[author_key] = {
                    'id': author_id,
                    'full_name': author_key,
                    'gender': clean_text(row.get('Author gender', '')),
                    'nationality': clean_text(row.get('Nationality', '')),
                    'author_type': clean_text(row.get('Type', ''))
                }
                author_id += 1
            author_obj = authors[author_key]
            
            # Create publication-author relationship
            pub_author = {
                'publication_id': pub['id'],
                'author_id': author_obj['id'],
                'author_order': vju_author_order,
                'is_corresponding': None,  # Not in source data
                'is_vju_author': True,
                'is_first_vju_author': convert_yes_no(row.get('1st Author in VJU', '')),
                'is_corresponding_vju_author': convert_yes_no(row.get('VJU Author corresponding', '')),
                'faculty_id': faculty_obj['id'] if faculty_obj else None,
                'program_id': program_obj['id'] if program_obj else None
            }
            publication_authors.append(pub_author)
        
        # Process all authors from Authors column
        if parsed_authors:
            for order, author_info in enumerate(parsed_authors, start=1):
                author_name = author_info['full_name']
                
                # Skip if this is the VJU author (already added)
                if (vju_author_normalized and 
                    (author_name == vju_author_normalized or 
                     author_name == vju_author_name)):
                    continue
                
                # Create author if not exists
                if author_name not in authors:
                    authors[author_name] = {
                        'id': author_id,
                        'full_name': author_name,
                        'gender': None,
                        'nationality': None,
                        'author_type': None
                    }
                    author_id += 1
                
                # Add non-VJU author relationship
                pub_author = {
                    'publication_id': pub['id'],
                    'author_id': authors[author_name]['id'],
                    'author_order': order,
                    'is_corresponding': None,
                    'is_vju_author': False,
                    'is_first_vju_author': False,
                    'is_corresponding_vju_author': False,
                    'faculty_id': None,
                    'program_id': None
                }
                publication_authors.append(pub_author)
    
    # Convert to DataFrames
    print("\nCreating DataFrames...")
    
    # PUBLICATION
    publications_df = pd.DataFrame(list(publications.values()))
    publications_df = publications_df[[
        'id', 'title', 'source_title', 'document_type', 'doi', 'eid',
        'cited_count', 'quality', 'top_flag', 'indexing', 'published_date',
        'published_year', 'note', 'vnu_cooperation', 'domestic_cooperation',
        'international_cooperation'
    ]]
    # Convert data types
    publications_df['cited_count'] = pd.to_numeric(publications_df['cited_count'], errors='coerce').astype('Int64')
    publications_df['published_year'] = pd.to_numeric(publications_df['published_year'], errors='coerce').astype('Int64')
    
    # AUTHOR
    authors_df = pd.DataFrame(list(authors.values()))
    authors_df = authors_df[['id', 'full_name', 'gender', 'nationality', 'author_type']]
    # Sort by id
    authors_df = authors_df.sort_values('id').reset_index(drop=True)
    
    # FACULTY
    faculties_df = pd.DataFrame(list(faculties.values()))
    faculties_df = faculties_df[['id', 'faculty_code', 'faculty_name']]
    faculties_df = faculties_df.sort_values('id').reset_index(drop=True)
    
    # PROGRAM
    programs_df = pd.DataFrame(list(programs.values()))
    programs_df = programs_df[['id', 'program_code', 'program_name', 'faculty_id']]
    programs_df['faculty_id'] = pd.to_numeric(programs_df['faculty_id'], errors='coerce').astype('Int64')
    programs_df = programs_df.sort_values('id').reset_index(drop=True)
    
    # PUBLICATION_AUTHOR
    pub_auth_df = pd.DataFrame(publication_authors)
    pub_auth_df = pub_auth_df[[
        'publication_id', 'author_id', 'author_order', 'is_corresponding',
        'is_vju_author', 'is_first_vju_author', 'is_corresponding_vju_author',
        'faculty_id', 'program_id'
    ]]
    # Convert data types
    pub_auth_df['author_order'] = pd.to_numeric(pub_auth_df['author_order'], errors='coerce').astype('Int64')
    pub_auth_df['faculty_id'] = pd.to_numeric(pub_auth_df['faculty_id'], errors='coerce').astype('Int64')
    pub_auth_df['program_id'] = pd.to_numeric(pub_auth_df['program_id'], errors='coerce').astype('Int64')
    # Remove duplicates (same publication-author combination)
    pub_auth_df = pub_auth_df.drop_duplicates(subset=['publication_id', 'author_id'], keep='first')
    
    # Save to CSV files
    print("\nSaving cleaned data to CSV files...")
    publications_df.to_csv('cleaned_publications.csv', index=False)
    authors_df.to_csv('cleaned_authors.csv', index=False)
    faculties_df.to_csv('cleaned_faculties.csv', index=False)
    programs_df.to_csv('cleaned_programs.csv', index=False)
    pub_auth_df.to_csv('cleaned_publication_authors.csv', index=False)
    
    # Print summary
    print("\n" + "="*50)
    print("DATA CLEANING SUMMARY")
    print("="*50)
    print(f"Publications: {len(publications_df)}")
    print(f"Authors: {len(authors_df)}")
    print(f"Faculties: {len(faculties_df)}")
    print(f"Programs: {len(programs_df)}")
    print(f"Publication-Author relationships: {len(pub_auth_df)}")
    print("\nFiles created:")
    print("  - cleaned_publications.csv")
    print("  - cleaned_authors.csv")
    print("  - cleaned_faculties.csv")
    print("  - cleaned_programs.csv")
    print("  - cleaned_publication_authors.csv")
    print("="*50)
    
    # Show sample data
    print("\nSample Publications:")
    print(publications_df.head())
    print("\nSample Authors:")
    print(authors_df.head())
    print("\nSample Publication-Authors:")
    print(pub_auth_df.head())

if __name__ == '__main__':
    main()

