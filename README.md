# Kids' Reading Library - Obsidian Setup

## 📚 What You've Got

This package contains:

1. **Obsidian_Books/** - A complete Obsidian vault with 108 book cards from your ReadingHistory.csv
2. **obsidian_book_importer.py** - Python script to add more books in the future
3. **Reading Dashboard.md** - Main dashboard with Dataview queries
    # Configuration

    csv_file = "C:\\Users\\GregM\\Documents\\Obsidian Vault\\Personal\\Parenting\\Books\\ReadingHistory.csv"

    output_directory = "C:\\Users\\GregM\\Documents\\Obsidian Vault\\Personal\\Parenting\\Books\\"
## 🚀 Quick Start

### Step 1: Install Obsidian (if needed)

Download from: https://obsidian.md

### Step 2: Copy to Your Vault

Copy the entire `Obsidian_Books` folder to your Obsidian vaults location:

- **Windows:** `Documents/`
- **Mac:** `Documents/` or `~/Documents/`
- **Linux:** `~/Documents/`

### Step 3: Open in Obsidian

1. Launch Obsidian
2. Click "Open folder as vault"
3. Select the `Obsidian_Books` folder
4. Click "Trust author and enable plugins" if prompted

### Step 4: Install Dataview Plugin

**IMPORTANT:** The dashboard requires the Dataview plugin!

1. In Obsidian, go to: Settings → Community plugins
2. Turn off "Restricted mode" (if enabled)
3. Click "Browse"
4. Search for "Dataview"
5. Install and Enable it

### Step 5: View Your Library

1. Open `Reading Dashboard.md`
2. You'll see interactive tables of all books organized by:
    - Currently Reading (In Use)
    - Recent Books
    - Books Only
    - DVDs Only
    - Board Books

## 📖 How It Works

### Book Cards

Each book has its own markdown file with:

- **YAML Frontmatter:** Structured metadata (title, author, format, last_used)
- **Details Section:** Book information
- **Notes Section:** Space for reading notes
- **Tags:** Automatic tagging (#book, #dvd, #boardbook, etc.)

### Cover Images (Not Downloaded Yet)

The script is designed to fetch cover images from Open Library API, but they weren't downloaded in this run due to network restrictions. When you run the script with internet access, it will:

- Search Open Library for each book
- Download cover images to `Books/covers/`
- Link them in the book cards
- Display thumbnails in Dataview tables

## 🔄 Adding New Books

### Option 1: Manual

1. Update your `ReadingHistory.csv` with new books
2. Run the script again - it **only creates NEW cards**:
    
    ```bash
    python obsidian_book_importer.py path/to/ReadingHistory.csv path/to/Obsidian_Books/Books
    ```
    

### Option 2: Within Obsidian

Just create a new `.md` file in the `Books/` folder with this structure:

```markdown
---
title: "Book Title"
author: "Author Name"
format: "Book"
last_used: "In Use"
type: book
---

# Book Title

## Details

**Author:** Author Name

**Format:** Book

**Last Used:** In Use

## Notes

_Add your reading notes here..._

## Tags

#book
```

## 🎨 Customizing the Dashboard

The dashboard uses Dataview queries. You can modify them in `Reading Dashboard.md`:

### Example: Add a "Favorites" Section

```dataview
TABLE 
  author as "Author",
  format as "Format"
FROM "Books"
WHERE contains(file.tags, "#favorite")
SORT title ASC
```

Then tag your favorite books with `#favorite` in their cards!

### Example: Filter by Date Range

```dataview
TABLE 
  author as "Author",
  format as "Format"
FROM "Books"
WHERE last_used = "Jan 2026"
SORT title ASC
```

## 🔧 Script Features

### Duplicate Prevention ✅

The script scans for existing book cards and **skips** them automatically. You can safely re-run it on the same CSV without creating duplicates!

### Safe Filename Generation

Handles special characters, removes problematic symbols, and creates clean filenames.

### Cover Image Support

When run with internet access, automatically:

- Searches Open Library
- Downloads cover images
- Embeds them in cards
- Shows thumbnails in tables

### Statistics Tracking

Provides summary of:

- Cards created
- Cards skipped
- Errors encountered

## 📝 Tips & Tricks

### Linking Between Notes

You can link books to each other:

```markdown
This is similar to [[Hotel Bruce]]
```

### Creating Collections

Make reading lists by creating a note with links:

```markdown
# Summer 2026 Reading List
- [[Watercress]]
- [[Little tigers]]
- [[Butterfly park]]
```

### Track Reading Progress

Add custom fields to the YAML frontmatter:

```yaml
---
title: "Watercress"
author: "Wang, Andrea"
reading_status: "finished"
date_started: 2026-02-01
date_finished: 2026-02-15
rating: 5
---
```

Then query them in Dataview:

```dataview
TABLE 
  rating,
  date_finished
FROM "Books"
WHERE rating >= 4
SORT rating DESC
```

### Multiple Kids

Add a "reader" field to track which child read what:

```yaml
reader: "Child1"
```

Query by reader:

```dataview
TABLE author, last_used
FROM "Books"
WHERE reader = "Child1"
```

## 🐛 Troubleshooting

**Dashboard shows code blocks instead of tables?**

- Make sure Dataview plugin is installed and enabled

**Book cards not showing up?**

- Confirm they're in the `Books/` folder
- Check the YAML frontmatter is properly formatted

**Want to re-fetch cover images?**

- Delete the `covers/` folder
- Run the script again with internet access

**Script fails on CSV import?**

- Check CSV encoding (should be UTF-8)
- Ensure CSV has headers: Title, Author, Format, Last used

## 📊 What's Next?

Ideas for expanding your library:

1. **Reading Goals Dashboard**
    
    - Track books read per month
    - Set reading targets
    - Visualize progress
2. **Author Pages**
    
    - Create author notes linking all their books
    - Track favorite authors
3. **Genre Tags**
    
    - Add genre tags to books
    - Create genre-based reading lists
4. **Review System**
    
    - Add star ratings
    - Write detailed reviews
    - Compare ratings over time
5. **Series Tracking**
    
    - Group books by series
    - Track reading order

Enjoy your new reading library! 📚✨