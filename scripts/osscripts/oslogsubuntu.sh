#!/bin/bash

# =================================================================
# SCRIPT: security_and_audit_report.sh
# AUTHOR: Gemini (Google)
# DATE: 2025-11-14
# DESCRIPTION: Focuses on user activity, security events, and configuration
#              changes over the last 24 hours. Requires root/sudo.
# =================================================================

REPORT_FILE="security_audit_report_$(hostname)_$(date +%Y%m%d_%H%M%S).txt"
TEMP_FILE=$(mktemp)
START_TIME=$(date +"%Y-%m-%d %H:%M:%S")
SEARCH_TIME_PERIOD="24 hours ago"

# --- Utility Functions ---

# Function to safely execute a command and capture output or error
execute_audit_command() {
    local command="$1"
    local title="$2"
    echo -e "\n\n========================================================" | tee -a "$TEMP_FILE"
    echo "## $title" | tee -a "$TEMP_FILE"
    echo "========================================================" | tee -a "$TEMP_FILE"
    eval "$command" 2>&1 | tee -a "$TEMP_FILE"
    if [ "${PIPESTATUS[0]}" -ne 0 ]; then
        echo "Error running audit check: $title (Exit Code: ${PIPESTATUS[0]})" | tee -a "$TEMP_FILE"
    fi
}

# --- Report Generation ---

echo "--- SECURITY AND AUDIT REPORT START: $START_TIME ---" > "$TEMP_FILE"
echo "Report saved to: $REPORT_FILE"
echo "Hostname: $(hostname -f)" | tee -a "$TEMP_FILE"
echo "Time Period Covered: Last 24 Hours (Since $(date -d "$SEARCH_TIME_PERIOD"))" | tee -a "$TEMP_FILE"


# =================================================================
# SECTION 1: ACTIVE USER SESSIONS & REAL-TIME COMMANDS (IP Tracked)
# =================================================================

# Using 'w' to display the basic session info including the IP address (FROM column) 
# and the current command (WHAT column).
execute_audit_command "echo 'Currently logged-in users, source IP, and real-time command (w):'; w" "1. ACTIVE USER SESSIONS (IP & Current Command)"

# =================================================================
# SECTION 2: HIGH-IMPACT PROCESSES (For Contention Audit)
# =================================================================

execute_audit_command "echo 'Top 10 processes by CPU and Memory utilization (ps aux):'; ps aux --sort=-%cpu | head -n 1; ps aux --sort=-%cpu | tail -n +2 | head -n 10" "2. HIGH-IMPACT PROCESSES BY RESOURCE CONSUMPTION"


# =================================================================
# SECTION 3: USER COMMAND HISTORY (Executed Commands Audit)
# =================================================================
echo -e "\n\n========================================================" | tee -a "$TEMP_FILE"
echo "## 3. USER COMMAND HISTORY AUDIT (Past 24 Hours)" | tee -a "$TEMP_FILE"
echo "========================================================" | tee -a "$TEMP_FILE"
echo "NOTE: This section attempts to parse shell history, which is not a secure audit mechanism." | tee -a "$TEMP_FILE"
echo "      Results are limited by user's shell, history size, and configuration." | tee -a "$TEMP_FILE"

# Iterate over common user home directories to find .bash_history
# This requires root permissions to read other users' home directories.
echo -e "\n--- RECENT COMMANDS FROM HOME DIRECTORIES (Last 20 entries per user) ---" | tee -a "$TEMP_FILE"

for user_home in /home/*; do
    if [ -d "$user_home" ]; then
        user=$(basename "$user_home")
        history_file="$user_home/.bash_history"
        
        if [ -f "$history_file" ]; then
            echo -e "\nUser: $user (History File: $history_file)" | tee -a "$TEMP_FILE"
            
            # Find commands executed in the last 24 hours. Bash history usually doesn't store timestamps by default.
            # Using 'tail' as a common best effort approach.
            tail -n 20 "$history_file" 2>/dev/null | tee -a "$TEMP_FILE"
            
        elif [ -f "$user_home/.zsh_history" ]; then
             echo -e "\nUser: $user (History File: $user_home/.zsh_history)" | tee -a "$TEMP_FILE"
             # ZSH history has a different format (e.g., : 1600000000:0;command)
             grep -v '^#' "$user_home/.zsh_history" 2>/dev/null | tail -n 20 | sed -E 's/^: [0-9]+:[0-9]+;//' | tee -a "$TEMP_FILE"
        else
            echo "User: $user - History file not found or not readable." | tee -a "$TEMP_FILE"
        fi
    fi
done


# =================================================================
# SECTION 4: AUTHENTICATION AND LOGIN AUDIT (Historical)
# =================================================================

execute_audit_command "echo 'Recent successful user logins and logouts (last -a -n 15):'; last -a -n 15 | awk 'NR==1{print \$0; next} {if (\$1!=\"reboot\" && \$1!=\"wtmp\" && \$1!=\"runlevel\") print \$0}'" "4. LOGIN/LOGOUT HISTORY (Last 15 Sessions)"

execute_audit_command "echo 'Failed SSH login attempts (Unique IPs & Users):'; AUTH_LOG='/var/log/auth.log'; LAST_24_HOURS=\$(date -d \"$SEARCH_TIME_PERIOD\" +\"%b %e %H:%M:%S\"); awk -v last_24=\"\$LAST_24_HOURS\" '\$0 > last_24' \"\$AUTH_LOG\" | grep -i \"Failed password\" | sort | uniq -c | sort -nr | head -n 20; LOGIN_COUNT=\$(awk -v last_24=\"\$LAST_24_HOURS\" '\$0 > last_24' \"\$AUTH_LOG\" | grep -i \"Failed password\" | wc -l); echo \"\nTotal failed logins in the last 24 hours: \$LOGIN_COUNT\"" "5. FAILED SSH LOGIN AUDIT"


# =================================================================
# SECTION 5: PRIVILEGE AND CHANGE AUDIT (What was done?)
# =================================================================

execute_audit_command "echo 'Commands run using Sudo in the last 24 hours (journalctl):'; journalctl --since=\"$SEARCH_TIME_PERIOD\" _COMM=sudo | grep 'COMMAND=' | tail -n 20" "6. SUDO COMMAND HISTORY (Last 20 commands)"

execute_audit_command "echo 'Installed or Removed Packages in the last 24 hours:'; if [ -f /var/log/dpkg.log ]; then grep -E '(install|remove)' /var/log/dpkg.log | awk -v d=\"$(date -d "$SEARCH_TIME_PERIOD" +%Y-%m-%d)\" '\$1>=d' | tail -n 20; else echo 'Warning: dpkg.log not found.'; fi" "7. PACKAGE MANAGEMENT CHANGES"


# =================================================================
# SECTION 6: FILE MODIFICATION AUDIT (Where was it done?)
# =================================================================
echo -e "\n\n========================================================" | tee -a "$TEMP_FILE"
echo "## 8. CRITICAL CONFIGURATION & APP FILE MODIFICATIONS" | tee -a "$TEMP_FILE"
echo "========================================================" | tee -a "$TEMP_FILE"

echo -e "\n--- FILES MODIFIED IN /etc (Configuration) in last 24h (Max 15) ---" | tee -a "$TEMP_FILE"
find /etc -type f -mtime -1 -print 2>/dev/null | xargs ls -ltd --time-style=long-iso 2>/dev/null | head -n 15 | tee -a "$TEMP_FILE"
if [ "${PIPESTATUS[0]}" -ne 0 ] && [ "${PIPESTATUS[1]}" -ne 0 ]; then echo "No files modified in /etc in the last 24 hours."; fi

echo -e "\n--- FILES MODIFIED IN /var/www (Web/Node/Elixir Apps) in last 24h (Max 15) ---" | tee -a "$TEMP_FILE"
find /var/www -type f -mtime -1 -print 2>/dev/null | xargs ls -ltd --time-style=long-iso 2>/dev/null | head -n 15 | tee -a "$TEMP_FILE"
if [ "${PIPESTATUS[0]}" -ne 0 ] && [ "${PIPESTATUS[1]}" -ne 0 ]; then echo "No files modified in /var/www in the last 24 hours."; fi


echo -e "\n--- SECURITY AND AUDIT REPORT END: $(date +"%Y-%m-%d %H:%M:%S") ---" | tee -a "$TEMP_FILE"

mv "$TEMP_FILE" "$REPORT_FILE"

if [ -f "$TEMP_FILE" ]; then
    rm "$TEMP_FILE"
fi

echo ""
echo "=========================================================="
echo "Security Audit Report successfully generated in: $REPORT_FILE"
echo "=========================================================="

exit 0

