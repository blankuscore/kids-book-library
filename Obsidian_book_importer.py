#!/usr/bin/env python3
"""
Obsidian Book Card Generator
Reads ReadingHistory.csv and creates individual book note cards with cover images.
Checks for existing cards to avoid duplicates.
"""

import csv
import os
import re
import time
import requests
from pathlib import Path
from typing import Dict, List, Optional
import urllib.parse


class BookCardGenerator:
    def __init__(self, csv_path: str, output_dir: str, covers_dir: str = "covers"):
        """
        Initialize the book card generator.
        
        Args:
            csv_path: Path to the ReadingHistory.csv file
            output_dir: Directory where book markdown files will be created
            covers_dir: Subdirectory within output_dir for cover images
        """
        self.csv_path = csv_path
        self.output_dir = Path(output_dir)
        self.covers_dir = self.output_dir / covers_dir
        
        # Create directories if they don't exist
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.covers_dir.mkdir(parents=True, exist_ok=True)
        
        # Track existing files
        self.existing_files = set()
        self.scan_existing_files()
    
    def scan_existing_files(self):
        """Scan the output directory for existing book cards."""
        for file in self.output_dir.glob("*.md"):
            self.existing_files.add(file.stem)
        print(f"Found {len(self.existing_files)} existing book cards")
    
    def sanitize_filename(self, title: str) -> str:
        """
        Convert a book title to a safe filename.
        
        Args:
            title: Book title
            
        Returns:
            Sanitized filename without extension
        """
        # Remove trailing slashes and extra whitespace
        title = title.strip().rstrip('/')
        
        # Replace problematic characters
        filename = re.sub(r'[<>:"/\\|?*]', '', title)
        
        # Replace multiple spaces with single space
        filename = re.sub(r'\s+', ' ', filename)
        
        # Limit length (markdown files)
        if len(filename) > 200:
            filename = filename[:200]
        
        return filename.strip()
    
    def search_open_library(self, title: str, author: str = "") -> Optional[Dict]:
        """
        Search Open Library API for book cover and details.
        
        Args:
            title: Book title
            author: Book author (optional)
            
        Returns:
            Dictionary with cover URL and other details, or None
        """
        try:
            # Clean up title and author for search
            clean_title = title.strip().rstrip('/')
            clean_author = author.strip().rstrip(',').strip()
            
            # Build search query
            if clean_author:
                query = f"{clean_title} {clean_author}"
            else:
                query = clean_title
            
            # Search Open Library
            search_url = "https://openlibrary.org/search.json"
            params = {
                'q': query,
                'limit': 1,
                'fields': 'key,title,author_name,cover_i,first_publish_year,isbn'
            }
            
            response = requests.get(search_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('docs') and len(data['docs']) > 0:
                book = data['docs'][0]
                
                # Get cover image URL if available
                cover_url = None
                if book.get('cover_i'):
                    cover_id = book['cover_i']
                    # Use medium size cover (M), alternatives: S (small), L (large)
                    cover_url = f"https://covers.openlibrary.org/b/id/{cover_id}-M.jpg"
                
                return {
                    'cover_url': cover_url,
                    'ol_key': book.get('key'),
                    'first_publish_year': book.get('first_publish_year'),
                    'isbn': book.get('isbn', [None])[0] if book.get('isbn') else None
                }
            
        except Exception as e:
            print(f"  ⚠️  Could not fetch Open Library data: {e}")
        
        return None
    
    def download_cover_image(self, cover_url: str, book_title: str) -> Optional[str]:
        """
        Download a cover image locally.
        
        Args:
            cover_url: URL to the cover image
            book_title: Book title (used for filename)
            
        Returns:
            Relative path to saved cover image, or None
        """
        try:
            response = requests.get(cover_url, timeout=10)
            response.raise_for_status()
            
            # Create safe filename for cover
            safe_title = self.sanitize_filename(book_title)
            cover_filename = f"{safe_title}.jpg"
            cover_path = self.covers_dir / cover_filename
            
            # Save the image
            with open(cover_path, 'wb') as f:
                f.write(response.content)
            
            # Return relative path for Obsidian
            return f"covers/{cover_filename}"
            
        except Exception as e:
            print(f"  ⚠️  Could not download cover: {e}")
            return None
    
    def create_book_card(self, book_data: Dict, skip_if_exists: bool = True) -> bool:
        """
        Create a markdown file for a book.
        
        Args:
            book_data: Dictionary containing book information
            skip_if_exists: If True, skip creating card if it already exists
            
        Returns:
            True if card was created, False if skipped
        """
        title = book_data.get('title', 'Unknown Title')
        author = book_data.get('author', '')
        
        # Create safe filename
        safe_title = self.sanitize_filename(title)
        
        # Check if already exists
        if skip_if_exists and safe_title in self.existing_files:
            print(f"⏭️  Skipping '{title}' (already exists)")
            return False
        
        print(f"📚 Creating card for '{title}'...")
        
        # Search for cover image
        ol_data = self.search_open_library(title, author)
        time.sleep(0.5)  # Be nice to the API
        
        cover_path = None
        if ol_data and ol_data.get('cover_url'):
            print(f"  🖼️  Found cover image")
            cover_path = self.download_cover_image(ol_data['cover_url'], title)
            if cover_path:
                print(f"  ✅ Downloaded cover to {cover_path}")
        else:
            print(f"  ℹ️  No cover image found")
        
        # Build frontmatter
        frontmatter = self._build_frontmatter(book_data, cover_path, ol_data)
        
        # Build content
        content = self._build_content(book_data, cover_path, ol_data)
        
        # Write markdown file
        file_path = self.output_dir / f"{safe_title}.md"
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(frontmatter)
            f.write("\n")
            f.write(content)
        
        print(f"  ✅ Created: {file_path.name}")
        return True
    
    def _build_frontmatter(self, book_data: Dict, cover_path: Optional[str], 
                           ol_data: Optional[Dict]) -> str:
        """Build YAML frontmatter for the book card."""
        frontmatter = "---\n"
        frontmatter += f"title: \"{book_data.get('title', '').strip().rstrip('/')}\"\n"
        
        if book_data.get('author'):
            frontmatter += f"author: \"{book_data['author'].strip()}\"\n"
        
        if book_data.get('format'):
            frontmatter += f"format: \"{book_data['format']}\"\n"
        
        if book_data.get('last_used'):
            frontmatter += f"last_used: \"{book_data['last_used']}\"\n"
        
        if cover_path:
            frontmatter += f"cover: \"[[{cover_path}]]\"\n"
        
        if ol_data:
            if ol_data.get('first_publish_year'):
                frontmatter += f"first_published: {ol_data['first_publish_year']}\n"
            if ol_data.get('ol_key'):
                frontmatter += f"openlibrary_key: \"{ol_data['ol_key']}\"\n"
            if ol_data.get('isbn'):
                frontmatter += f"isbn: \"{ol_data['isbn']}\"\n"
        
        frontmatter += "type: book\n"
        frontmatter += "---\n"
        
        return frontmatter
    
    def _build_content(self, book_data: Dict, cover_path: Optional[str], 
                       ol_data: Optional[Dict]) -> str:
        """Build markdown content for the book card."""
        content = ""
        
        # Add cover image if available
        if cover_path:
            content += f"![[{cover_path}]]\n\n"
        
        # Title
        title = book_data.get('title', 'Unknown Title').strip().rstrip('/')
        content += f"# {title}\n\n"
        
        # Book details section
        content += "## Details\n\n"
        
        if book_data.get('author'):
            author = book_data['author'].strip()
            content += f"**Author:** {author}\n\n"
        
        if book_data.get('format'):
            content += f"**Format:** {book_data['format']}\n\n"
        
        if book_data.get('last_used'):
            content += f"**Last Used:** {book_data['last_used']}\n\n"
        
        if ol_data and ol_data.get('first_publish_year'):
            content += f"**First Published:** {ol_data['first_publish_year']}\n\n"
        
        if ol_data and ol_data.get('isbn'):
            content += f"**ISBN:** {ol_data['isbn']}\n\n"
        
        # Add Open Library link if available
        if ol_data and ol_data.get('ol_key'):
            ol_url = f"https://openlibrary.org{ol_data['ol_key']}"
            content += f"**Open Library:** [{ol_url}]({ol_url})\n\n"
        
        # Add notes section
        content += "## Notes\n\n"
        content += "_Add your reading notes here..._\n\n"
        
        # Add tags section
        content += "## Tags\n\n"
        content += "#book "
        if "DVD" in book_data.get('format', ''):
            content += "#dvd "
        if "Board Book" in book_data.get('format', ''):
            content += "#boardbook "
        if "Prime Pick" in book_data.get('format', ''):
            content += "#primepick "
        
        return content
    
    def is_book_format(self, format_str: str) -> bool:
        """
        Check if the format indicates a book (not media like DVD).
        
        Args:
            format_str: Format string from CSV
            
        Returns:
            True if it's a book format, False if it's media
        """
        if not format_str:
            return True  # Assume book if no format specified
        
        format_lower = format_str.lower()
        
        # Media formats to exclude
        media_formats = ['dvd', 'blu-ray', 'bluray', 'cd', 'vhs', 'video']
        
        # Check if any media format is in the format string
        for media in media_formats:
            if media in format_lower:
                return False
        
        return True
    
    def process_csv(self) -> Dict[str, int]:
        """
        Process the CSV file and create book cards.
        
        Returns:
            Dictionary with statistics (created, skipped, errors)
        """
        stats = {
            'created': 0,
            'skipped': 0,
            'skipped_media': 0,
            'errors': 0
        }
        
        print(f"\n📖 Reading CSV file: {self.csv_path}")
        print(f"📁 Output directory: {self.output_dir}")
        print(f"🖼️  Covers directory: {self.covers_dir}\n")
        
        with open(self.csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            for row in reader:
                try:
                    book_data = {
                        'title': row.get('Title', ''),
                        'author': row.get('Author', ''),
                        'format': row.get('Format', ''),
                        'last_used': row.get('Last used', '')
                    }
                    
                    # Check if it's actually a book (not DVD/media)
                    if not self.is_book_format(book_data['format']):
                        print(f"🎬 Skipping '{book_data['title']}' (media format: {book_data['format']})")
                        stats['skipped_media'] += 1
                        continue
                    
                    if self.create_book_card(book_data):
                        stats['created'] += 1
                    else:
                        stats['skipped'] += 1
                        
                except Exception as e:
                    print(f"❌ Error processing '{row.get('Title', 'Unknown')}': {e}")
                    stats['errors'] += 1
        
        return stats
    
    def create_dashboard(self):
        """Create a dashboard file with Dataview queries to display all books."""
        dashboard_content = """---
title: "Kids' Reading Library"
---

# 📚 Kids' Reading Library

## Currently Reading
```dataview
TABLE 
  cover as "Cover",
  author as "Author",
  format as "Format"
FROM "Books"
WHERE last_used = "In Use"
SORT title ASC
```

## Recent Books
```dataview
TABLE 
  cover as "Cover",
  author as "Author",
  format as "Format",
  last_used as "Last Used"
FROM "Books"
WHERE last_used != "In Use"
SORT last_used DESC
LIMIT 20
```

## By Format

### 📖 Books Only
```dataview
TABLE 
  author as "Author",
  last_used as "Last Used"
FROM "Books"
WHERE contains(format, "Book") AND !contains(format, "DVD")
SORT title ASC
```

### 🎬 DVDs Only
```dataview
TABLE 
  format as "Format",
  last_used as "Last Used"
FROM "Books"
WHERE contains(format, "DVD")
SORT title ASC
```

### 📘 Board Books
```dataview
TABLE 
  author as "Author",
  last_used as "Last Used"
FROM "Books"
WHERE contains(format, "Board Book")
SORT title ASC
```

## Statistics

Total books: `= length(file.lists.inlinks)`

---

*Dashboard created automatically by Obsidian Book Importer*
"""
        
        dashboard_path = self.output_dir.parent / "Reading Dashboard.md"
        with open(dashboard_path, 'w', encoding='utf-8') as f:
            f.write(dashboard_content)
        
        print(f"\n📊 Created dashboard: {dashboard_path}")


def main():
    """Main execution function."""
    import sys
    
    # Configuration
    csv_file = "C:\\Users\\GregM\\Documents\\Obsidian Vault\\Personal\\Parenting\\Books\\ReadingHistory.csv"
    output_directory = "C:\\Users\\GregM\\Documents\\Obsidian Vault\\Personal\\Parenting\\Books\\"
    
    # Allow command-line override
    if len(sys.argv) > 1:
        csv_file = sys.argv[1]
    if len(sys.argv) > 2:
        output_directory = sys.argv[2]
    
    print("=" * 60)
    print("  OBSIDIAN BOOK CARD GENERATOR")
    print("=" * 60)
    
    # Create generator and process
    generator = BookCardGenerator(csv_file, output_directory)
    stats = generator.process_csv()
    
    # Create dashboard
    generator.create_dashboard()
    
    # Print summary
    print("\n" + "=" * 60)
    print("  SUMMARY")
    print("=" * 60)
    print(f"✅ Cards created: {stats['created']}")
    print(f"⏭️  Cards skipped (already exist): {stats['skipped']}")
    print(f"🎬 Media skipped (DVDs, videos): {stats['skipped_media']}")
    print(f"❌ Errors: {stats['errors']}")
    print(f"📁 Output location: {generator.output_dir}")
    print("=" * 60)
    
    print("\n📝 Next steps:")
    print("1. Copy the 'Obsidian_Books' folder to your Obsidian vault")
    print("2. Install the Dataview plugin if not already installed")
    print("3. Open 'Reading Dashboard.md' to see your book collection")
    print("4. Run this script again anytime to add new books from updated CSV\n")


if __name__ == "__main__":
    main()