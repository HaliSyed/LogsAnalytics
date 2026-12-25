# Custom CSV File Configuration Guide

This guide explains how to parse custom CSV log files using LogAI's Custom file type.

## Quick Start

1. **Start the GUI:**
   ```bash
   python3 start_gui.py
   ```

2. **Navigate to Analyze → Custom**

3. **Upload your CSV file** and click the "Run" button

The system will **automatically detect**:
- Column delimiter (comma, semicolon, tab, etc.)
- Column names
- Log timestamp columns (if present)
- Message/body columns

## How It Works

LogAI uses **dimension configurations** to understand your log structure. Each log type (CSV, TSV, SQL, Cassandra, etc.) has a configuration that maps:

- **timestamp**: Which columns contain time information
- **body**: Which columns contain the main log message
- **attributes**: Which columns are extra/metadata information
- **span_id**: Which columns trace request IDs (optional)

### Pre-configured CSV Types

| Format | File Extension | Config | Delimiter |
|--------|---|---|---|
| **Comma-Separated Values** | `.csv` | `csv.json` | `,` (auto-detected) |
| **Tab-Separated Values** | `.tsv`, `.txt` | `tsv.json` | `\t` (auto-detected) |
| **SQL Export** | `.csv` | `sql.json` | `,` (auto-detected) |

## Column Auto-Detection

When you upload a CSV file, LogAI:

1. **Reads the first 5 rows** to sample the data
2. **Detects column names** from the header row
3. **Detects the delimiter** using Python's `csv.Sniffer`
4. **Shows detected columns** in the "Detected Columns Preview" box
5. **Suggests body columns** based on common names (message, content, log, text, query, statement, etc.)

### Example: Standard Application Logs

If your CSV has columns: `timestamp,level,component,message,request_id`

- **timestamp** → auto-detected as timestamp field
- **message** → auto-detected as body field
- **level, component, request_id** → treated as attributes

### Example: SQL Audit Logs

If your CSV has columns: `user,action,table_name,query,executed_at`

- **executed_at** → auto-detected as timestamp field
- **query** → auto-detected as body field (matches "query" pattern)
- **user, action, table_name** → treated as attributes

## Using the Detected Columns Preview

1. After uploading a file, check the **"Detected Columns Preview"** box
2. Column names appear as detected options
3. Click **"Use detected columns"** to populate the attribute field
4. Click **"Run"** to analyze

## Customizing Column Mapping (Advanced)

If the auto-detection doesn't work for your CSV format, you can create a **custom JSON config file**:

### Where to Put It

Place your custom config in:
```
logai/logai/dataloader/openset_configs/my_custom_format.json
```

### Example Config Structure

```json
{
  "name": "My Custom Log Format",
  "description": "Logs from my application",
  "timestamp_format": "%Y-%m-%d %H:%M:%S",
  "header": 0,
  "sep": ",",
  "dimensions": {
    "timestamp": ["date", "time", "created_at"],
    "body": ["message", "text", "content", "log_message"],
    "attributes": ["level", "component", "user_id", "request_id"],
    "span_id": ["trace_id", "request_id"]
  }
}
```

### Configuration Fields

| Field | Purpose | Example |
|-------|---------|---------|
| `name` | Display name for your format | `"Apache Access Logs"` |
| `description` | Brief description | `"Standard Apache access log format"` |
| `timestamp_format` | Python strptime format | `"%Y-%m-%d %H:%M:%S"` |
| `header` | Row number with column names | `0` (first row) |
| `sep` | Column delimiter | `","` or `"\t"` or `";"` |
| `dimensions.timestamp` | List of possible timestamp column names | `["date", "time", "timestamp"]` |
| `dimensions.body` | List of possible message column names | `["message", "log", "text"]` |
| `dimensions.attributes` | List of metadata column names | `["level", "user"]` |
| `dimensions.span_id` | List of trace ID column names | `["trace_id", "request_id"]` |

### Why the Lists?

The parser will:
1. Look for columns matching ANY of the names in each list
2. Use the first match it finds
3. If multiple columns match body, it concatenates them into one message

## Troubleshooting

### "NoneType' object is not subscriptable" Error

This error occurs when column detection fails. Solutions:

1. **Check your CSV header**: Ensure the first row contains column names
2. **Use the Detected Columns Preview**: Verify LogAI sees your columns correctly
3. **Create a custom config**: If auto-detection fails for your format
4. **Check delimiter**: Manually verify your delimiter (comma, tab, semicolon, etc.)

### Columns Not Detected

If columns don't appear in the preview:

1. Ensure the file is a valid CSV/TSV
2. The header row must be the first row (or adjust `header` in config)
3. Column names should not contain special characters or be empty
4. Try uploading a smaller sample of your file first

### Wrong Columns Classified as Body

If the wrong columns become the "message" field:

1. Use a custom config file
2. In `dimensions.body`, list ONLY the columns you want as the message
3. Remove common words like "text" or "log" if they appear in unrelated columns

## Example: Custom Web Server Logs

Your CSV file looks like:
```
ip,timestamp,method,path,status,response_time_ms,user_agent,request_id
192.168.1.1,2025-01-15 10:23:45,GET,/api/users,200,45,Mozilla/5.0,req-12345
192.168.1.2,2025-01-15 10:23:46,POST,/api/login,401,120,Chrome/120,req-12346
```

**Create** `logai/logai/dataloader/openset_configs/webserver.json`:

```json
{
  "name": "Web Server Access Logs",
  "description": "Custom web server request logs",
  "timestamp_format": "%Y-%m-%d %H:%M:%S",
  "header": 0,
  "sep": ",",
  "dimensions": {
    "timestamp": ["timestamp"],
    "body": ["method", "path", "status"],
    "attributes": ["ip", "response_time_ms", "user_agent"],
    "span_id": ["request_id"]
  }
}
```

Then select "Web Server Access Logs" as the log type in the analyze page.

## Available Built-in Configs

LogAI comes with pre-configured parsers for:

- **cassandra.json** - Cassandra database logs
- **csv.json** - Generic CSV files
- **tsv.json** - Tab-separated values
- **sql.json** - SQL database exports
- And many more...

Inspect these files to understand the config format:
```bash
ls -la logai/logai/dataloader/openset_configs/
```

## Next Steps

- ✅ Try uploading your CSV with auto-detection
- ✅ Check the Detected Columns Preview
- ✅ If needed, create a custom config file
- ✅ Run analysis and adjust based on results

For more help, see the **DB Connections** page in the GUI for database-specific guidance.
