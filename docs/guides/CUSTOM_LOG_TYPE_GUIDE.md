# Custom Log Type Support in Analyze Page

## Overview

The **"Custom"** log type in the Analyze > Summarization tab (at `http://127.0.0.1:8050/logai/analyze`) allows you to upload and parse logs that do not fit the predefined datasets (HDFS, BGL, HealthApp). This guide explains how to use it.

**Updated December 11, 2025:** Fixed NoneType error, added SQL database export support, improved delimiter detection, and enhanced error handling. See [CHANGE_TRACKER.md](CHANGE_TRACKER.md) for technical details.

## What is the Custom Log Type?

When you select **"Custom"** in the **"Log Type"** dropdown on the Analyze page:

1. **File Upload**: You can upload any log file (`.txt`, `.csv`, `.log`, `.sql`, etc.) from `gui/uploaded_files/` directory.
2. **Format Configuration**: You provide metadata to describe how to parse and split the file:
   - **`log_type`**: The file format (`csv`, `tsv`, `sql`, `json`, or `text`).
   - **`reader_args`**: Pandas reader parameters (e.g., delimiter, column names, encoding).
   - **`sql_config`** (new!): For database exports, specify separator, header, column mapping.
   - **`log_format`** (optional, for plain text): A regex-like template to parse unstructured log lines.

3. **Delimiter Auto-Detection**: If you don't provide explicit configuration, the system attempts to auto-detect:
   - **CSV** (`,` separator)
   - **TSV** (`\t` separator)
   - **Colon-separated** (`:`)
   - **Semicolon-separated** (`;`)
   - **Pipe-separated** (`|`)
   - Falls back to plain text if no delimiter found

## How to Use Custom Log Type

### Step 1: Upload Your Log File

1. Go to `http://127.0.0.1:8050/logai/analyze`
2. Scroll down to **"File Settings"**
3. Select **"Custom"** from the **"Log Type"** dropdown
4. A text area titled **"custom file loader config"** will appear
5. (Optionally) Provide a JSON or YAML configuration (see examples below)

### Step 2: Provide Configuration (Optional)

If you have a special delimiter or want to configure how the log file is read, enter a JSON or YAML config in the textarea. The system accepts two formats:

#### Example 1: CSV with Comma Separator (Auto-Detected)

If your file looks like:
```
timestamp,level,message
2023-01-01T10:00:00,ERROR,Connection failed
2023-01-01T10:01:00,WARN,Retry attempt 1
```

You can either:
- **Leave the textarea empty** → System auto-detects the comma delimiter
- **Or provide explicit config**:
  ```json
  {
    "log_type": "csv",
    "reader_args": {
      "sep": ",",
      "header": 0
    }
  }
  ```

#### Example 2: Tab-Separated Values (TSV)

If your file is tab-delimited:
```
timestamp	level	message
2023-01-01T10:00:00	ERROR	Connection failed
```

Explicit config:
```json
{
  "log_type": "tsv",
  "reader_args": {
    "sep": "\t",
    "header": 0
  }
}
```

#### Example 3: Colon-Separated

If your logs look like:
```
timestamp:level:message
2023-01-01T10:00:00:ERROR:Connection failed
2023-01-01T10:01:00:WARN:Retry attempt
```

Config:
```json
{
  "log_type": "csv",
  "reader_args": {
    "sep": ":",
    "header": 0,
    "names": ["timestamp", "level", "message"]
  }
}
```

#### Example 4: JSON-per-line Format

If each line is a JSON object:
```json
{"timestamp":"2023-01-01T10:00:00","level":"ERROR","message":"Connection failed"}
{"timestamp":"2023-01-01T10:01:00","level":"WARN","message":"Retry attempt"}
```

Config:
```json
{
  "log_type": "json"
}
```

#### Example 5: Unstructured Plain Text Logs

If your logs are free-form text and you want to extract structured fields, use the `log_format` parameter. This uses a regex-based template:

File content:
```
2023-01-01 10:00:00 ERROR Connection failed
2023-01-01 10:01:00 WARN Retry attempt
```

Config:
```json
{
  "log_type": "text",
  "reader_args": {
    "log_format": "<timestamp> <level> <message>"
  }
}
```

The `<name>` tokens in `log_format` are converted to regex groups and become column names.

### Step 3: Configure Attributes (Optional)

For **Custom** logs, the **"Attributes"** dropdown will be empty. If you want to filter by specific columns later, ensure your config includes proper column names via:
- `names` parameter in `reader_args` (for CSV/TSV)
- The auto-detected structure

### Step 4: Select Parsing Algorithm

Choose one of the built-in parsing algorithms (DRAIN, IPLoM, AEL) to:
- Tokenize your log lines
- Identify dynamic (variable) parts vs. static templates
- Group similar log patterns together

### Step 5: Run Analysis

Click **"Run"**. The system will:
1. Read your custom log file using the specified `log_type` and `reader_args`
2. Extract the `body` (log message) column
3. Apply the selected parsing algorithm (DRAIN, IPLoM, AEL)
4. Display results: patterns, dynamic values, time-series trends, etc.

## Configuration Format Reference

### Supported `log_type` Values

| Value | Description | Example |
|-------|-------------|---------|
| `csv` | Comma/delimiter-separated values (most common) | `log_type: "csv"` with `sep: ","` |
| `tsv` | Tab-separated values | `log_type: "tsv"` |
| `sql` | Database exports (PostgreSQL, MySQL, etc.) **NEW!** | `log_type: "sql"` with sql_config |
| `json` | JSON objects (one per line or array) | `log_type: "json"` |
| `text` | Free-form text with regex-based parsing | `log_type: "text"` + `log_format` |

### Common `reader_args` Parameters

```json
{
  "sep": ",",              // Delimiter (csv/tsv mode)
  "header": 0,             // Row index for column names (0 = first row)
  "names": ["col1", "col2"], // Explicit column names if header doesn't exist
  "encoding": "utf-8",     // File encoding
  "skip_rows": 1,          // Skip N rows at the start
  "on_bad_lines": "skip",  // How to handle malformed lines
  "log_format": "<ts> <level> <msg>"  // Regex template (text mode only)
}
```

### New: SQL Database Export Support

**For SQL exports from PostgreSQL, MySQL, SQLite, etc., use `log_type: "sql"` with `sql_config`:**

```json
{
  "log_type": "sql",
  "sql_config": {
    "separator": ",",              // CSV field separator
    "has_header": true,            // First row contains column names
    "column_names": ["timestamp", "level", "message"],  // Optional: override header
    "skip_rows": 0,                // Skip N rows before data
    "encoding": "utf-8"            // File encoding
  }
}
```

**Example: PostgreSQL Export**
```json
{
  "log_type": "sql",
  "sql_config": {
    "separator": ",",
    "has_header": true
  }
}
```

**How to export from your database:**

PostgreSQL:
```bash
psql -h localhost -U postgres -d mydatabase \
  -c "COPY (SELECT timestamp, level, message FROM logs) TO STDOUT WITH (FORMAT csv, HEADER true)" \
  > logs_export.csv
```

MySQL:
```bash
mysql -h localhost -u root -p mydatabase \
  -e "SELECT * FROM logs" \
  --default-character-set=utf8 > logs_export.csv
```

Then upload the CSV file with the `sql` log type config.

## Auto-Detection Behavior

If you leave the **"custom file loader config"** textarea **empty**:

1. The system reads the first 8 KB of your file
2. It attempts to detect the delimiter using Python's `csv.Sniffer` class
3. It checks for: `,` (CSV), `\t` (TSV), `:`, `;`, `|`
4. If detected, it uses `log_type="csv"` or `log_type="tsv"` with the auto-detected separator
5. If no delimiter is found, it falls back to `log_type="text"` (plain text logs)

## Example End-to-End Workflow

### Scenario: Analyzing Custom Application Logs

**Your log file** (`myapp.log`):
```
[2023-01-15 14:30:45] INFO Starting application
[2023-01-15 14:30:46] DEBUG Initializing database connection
[2023-01-15 14:30:47] ERROR Failed to connect to database: timeout
[2023-01-15 14:30:48] WARN Retrying connection attempt 1
[2023-01-15 14:30:49] INFO Connection established
```

**Steps**:
1. Upload `myapp.log` to the Analyze page
2. Select **"Custom"** log type
3. In the config textarea, enter:
   ```json
   {
     "log_type": "text",
     "reader_args": {
       "log_format": "[<timestamp>] <level> <message>"
     }
   }
   ```
4. Leave **"Attributes"** empty (or set default)
5. Select **"DRAIN"** parsing algorithm
6. Click **"Run"**
7. View results: The system will group similar log lines (e.g., "connection failed" + "Retrying connection" patterns)

## Troubleshooting

### Issue: "Error: log_format is needed to read free-form-text logs"

**Cause**: You selected `log_type: "text"` but didn't provide a `log_format` in `reader_args`.

**Solution**: Add `"log_format"` with a regex template, e.g., `"[<timestamp>] <level> <message>"`.

### Issue: "Cannot retrieve parsing result" or parsing fails silently

**Cause**: The configuration may be invalid or the file encoding may be incorrect.

**Solution**:
- Verify your JSON/YAML is valid (no trailing commas, proper quotes)
- Check file encoding (try `"encoding": "utf-8"` or `"iso-8859-1"`)
- Ensure the `log_format` regex matches your actual log lines

### Issue: Column names are missing or incorrect

**Cause**: `reader_args` didn't specify column names via `names` parameter, and the file doesn't have a header row.

**Solution**: Add `"names": ["col1", "col2", ...]` to `reader_args` to explicitly define columns.

## Best Practices

1. **Start Simple**: Use auto-detection for CSV/TSV; only provide explicit config for edge cases
2. **Test Locally**: Validate your `log_format` regex on a small sample of logs first
3. **Use Proper Column Names**: Ensure the `body` or primary message column is identified correctly
4. **Check File Encoding**: Ensure your file matches the encoding specified (usually UTF-8)
5. **Format Configuration as JSON**: It's more portable and easier to validate than YAML

---

**For more details on log parsing algorithms (DRAIN, IPLoM, AEL), see [Parsing Algorithm Documentation](./PARSING_ALGORITHMS.md) (if available).**
