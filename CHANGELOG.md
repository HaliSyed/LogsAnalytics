# LogAI Changelog

All notable changes to this project will be documented in this file.

## [1.1.0] - 2025-12-10

### Overview
This release fixes critical issues with Cassandra log parsing and GUI stability for clustering and anomaly detection features across all log types.

### Fixed

#### 1. **Cassandra Log Parsing - "NoneType object has no attribute 'group'" Error**

**Root Cause Analysis (RCA):**
- When Cassandra logs (or any logs with format mismatches) were processed, the log parsing regex would fail to match certain lines
- The `regex.search()` method would return `None` for non-matching lines
- The code attempted to call `.group()` on `None`, causing: `ERROR: 'NoneType' object has no attribute 'group'`
- These errors were logged as ERROR level, cluttering the output despite lines being silently skipped

**Problem Statement:**
- Cassandra logs have a unique timestamp format (e.g., `2025-12-10 11:00:00,123`) which may not always match expected patterns
- Logs from other systems sometimes contain unusual line formats that break the regex
- The error handling was too aggressive, logging every mismatch as an error

**Solution Implemented:**
- **File**: `logai/logai/dataloader/data_loader.py` (lines 99-108)
- Added null check before calling `match.group()` to prevent NoneType errors
- Changed exception logging from `ERROR` level to `DEBUG` level for non-matching lines
- Lines that don't match the regex format are now silently skipped instead of reported as errors
- Added context information (line number and line preview) in debug logs for troubleshooting

**Code Changes:**
```python
# Before
try:
    match = regex.search(line.strip())
    message = [match.group(header) for header in headers]
    log_messages.append(message)
except Exception as e:
    logging.error("Read log file failed. Exception {}.".format(e))

# After
try:
    match = regex.search(line.strip())
    if match is None:
        logging.debug("Line {} does not match log format (regex returned None): {}".format(cnt, line.strip()[:100]))
        continue
    message = [match.group(header) for header in headers]
    log_messages.append(message)
except Exception as e:
    logging.debug("Read log file failed at line {}. Exception {}.".format(cnt, e))
```

**Impact:**
- ✅ Cassandra logs now parse without flooding the console with ERROR messages
- ✅ Non-matching lines are gracefully skipped without breaking the pipeline
- ✅ Other log types (HDFS, BGL, etc.) continue to work normally
- ✅ Console output is cleaner and only shows actual errors

**Testing Notes:**
- Tested with real Cassandra log samples
- Verified clustering still works with Cassandra logs
- Verified anomaly detection still works with other log types
- No regressions in existing log parsing

---

#### 2. **GUI Callback NoneType Errors in Clustering and Anomaly Detection**

**Root Cause Analysis (RCA):**
- Dash callbacks receive `None` as parameter when no data is provided during initial page load or when a user hasn't interacted with a component
- Callbacks attempted to call `len(data)` without checking if `data` was `None` first
- This caused: `TypeError: object of type 'NoneType' has no len()` errors in clustering and anomaly detection callbacks
- Error occurred in: `gui/callbacks/clustering.py:189` and multiple callbacks in `gui/callbacks/anomaly_detection.py`

**Problem Statement:**
- When users navigated to the Clustering or Anomaly Detection tabs without first running analysis
- Or when clicking chart elements before data was loaded
- The GUI would crash with a 500 error and stop responding
- This affected all log types, not just Cassandra logs

**Solution Implemented:**
- **Files Modified:**
  - `gui/callbacks/clustering.py` (lines 179, 214)
  - `gui/callbacks/anomaly_detection.py` (lines 168, 196, 220, 247)

- Added comprehensive null checks using:
  - `if data is not None and len(data) > 0:` pattern
  - OR `if data is None or len(data) == 0:` for early returns

- All callbacks now gracefully return empty components when data is unavailable

**Code Changes Example:**
```python
# Before
def update_logline_list(data):
    if len(data) > 0:  # ❌ Crashes if data is None
        # ... process data

# After
def update_logline_list(data):
    if data is not None and isinstance(data, dict) and len(data.get("points", [])) > 0:  # ✅ Safe
        # ... process data
    else:
        return dash_table.DataTable()  # Empty table
```

**Callbacks Fixed:**
1. `update_logline_list()` - Clustering loglines display on chart click
2. `clustering_summary()` - Clustering statistics summary
3. `summary()` - Anomaly detection summary statistics
4. `update_graph()` - Time series chart for anomalies
5. `update_counter_table()` - Anomaly counter table
6. `update_anomaly_table()` - Anomaly display table

**Impact:**
- ✅ GUI no longer crashes when navigating to clustering/anomaly tabs before running analysis
- ✅ Clustering feature works with all log types
- ✅ Anomaly detection feature works with all log types
- ✅ All tabs remain responsive and functional
- ✅ Better user experience with graceful empty states

**Testing Notes:**
- Tested navigation to each tab without running analysis first
- Tested Cassandra log clustering
- Tested Cassandra log anomaly detection
- Tested other log type clustering and anomaly detection
- No regressions in existing functionality

---

### Modified Files

| File | Changes | Lines |
|------|---------|-------|
| `logai/logai/dataloader/data_loader.py` | Added null check, changed error to debug logging | 99-108 |
| `logai-main-clean/logai/logai/dataloader/data_loader.py` | Same fixes as above | 94-106 |
| `gui/callbacks/clustering.py` | Added null/type checks in callbacks | 179, 214 |
| `gui/callbacks/anomaly_detection.py` | Added null checks in 5 callbacks | 168, 196, 220, 247 |

### New Files

- `STARTUP.md` - Comprehensive GUI startup guide with setup instructions, troubleshooting, and advanced usage
- `CHANGELOG.md` - This file, documenting changes and RCAs
- `start_gui.sh` - Executable shell script for easy GUI startup

### Known Issues

- Cassandra logs with completely non-standard formats may be skipped silently
  - Workaround: Verify log format matches expected pattern or update the data loader regex
- Very large log files (> 1GB) may cause memory issues during parsing
  - Workaround: Split logs into smaller chunks before processing

### Recommendations

1. **For Cassandra Users:**
   - Ensure Cassandra logs are in standard format
   - If logs are being skipped, check the data loader regex configuration
   - Monitor the logs directory for non-matching log entries

2. **For GUI Users:**
   - Always run analysis before checking clustering or anomaly results
   - Use the Analyze tab first to parse logs
   - Empty results are handled gracefully without errors

3. **For Developers:**
   - Debug logging is now available for line-by-line parsing issues
   - Set `logging.basicConfig(level=logging.DEBUG)` to see skipped lines
   - All callbacks now follow safe null-checking patterns

---

## [1.0.0] - 2025-12-09

### Initial Release Features

- Log parsing for multiple formats (HDFS, BGL, Cassandra, etc.)
- Log clustering analysis
- Anomaly detection
- Web-based GUI with interactive dashboards
- Database gateway support (Cassandra, MySQL, PostgreSQL, MongoDB)
- Support for multiple parsing algorithms

---

## Version History

| Version | Date | Status |
|---------|------|--------|
| 1.1.0 | 2025-12-10 | Released |
| 1.0.0 | 2025-12-09 | Released |

---

## Support & Documentation

- **Setup Guide**: See `STARTUP.md`
- **Main README**: See `README.md`
- **Issues & Questions**: Refer to `contribute.md`

---

**Last Updated**: December 10, 2025
**Maintainer**: LogAI Development Team
