# PDF Dictionary Parser

This project parses `afdod.pdf` to extract Dutch-English dictionary entries and saves them into an SQLite database (`dictionary.db`).

## Setup

1. **Install Dependencies**:
   ```sh
   python3 -m pip install -r requirements.txt
   ```

2. **Run the Parser**:
   ```sh
   python3 parser.py
   ```
   This will read `afdod.pdf` and generate `dictionary.db` populated with the entries.

## Database Structure

The `dictionary.db` contains a single table `entries` with the following columns:

| Column | Description | User Mapping |
|--------|-------------|--------------|
| `id` | Primary Key | - |
| `dutch_word` | The Dutch headword | `dutch_word` |
| `word_type` | Part of speech (e.g., art, verb) | `type` |
| `english_word` | English translation | `english_word` |
| `sentence` | Example sentence(s) | `sentance` |
| `rank` | Frequency rank in the source | - |
| `frequency` | Frequency score | - |

## Viewing the Data

### Option 1: Command Line (sqlite3)
You can explore the database directly from the terminal.

1. **Open the database**:
   ```sh
   sqlite3 dictionary.db
   ```
2. **Run queries**:
   ```sql
   .headers on
   .mode column
   SELECT * FROM entries LIMIT 10;
   ```
3. **Exit**:
   Type `.quit` or press `Ctrl+D`.

### Option 2: GUI Tools
You can use a visual tool like [DB Browser for SQLite](https://sqlitebrowser.org/) or [DBeaver](https://dbeaver.io/). simply open the `dictionary.db` file in these applications.

## Example Query

To verify the first few entries:
```sql
sqlite3 dictionary.db "SELECT * FROM entries LIMIT 5;"
```
