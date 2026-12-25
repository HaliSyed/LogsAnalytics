#!/usr/bin/env bash
set -e

echo -n "Enter remote IP: "
read REMOTE_IP
echo -n "Enter SSH username: "
read REMOTE_USER
echo -n "Enter SSH password: "
read -s REMOTE_PASS
echo ""

if ! ping -c1 -W2 "$REMOTE_IP" >/dev/null 2>&1; then
echo "Ping to $REMOTE_IP failed. Exiting."
exit 1
fi

if ! sshpass -p "$REMOTE_PASS" ssh -o StrictHostKeyChecking=no "$REMOTE_USER@$REMOTE_IP" "echo OK" >/dev/null 2>&1; then
echo "SSH authentication failed. Exiting."
exit 1
fi

REMOTE_OS=$(sshpass -p "$REMOTE_PASS" ssh -o StrictHostKeyChecking=no "$REMOTE_USER@$REMOTE_IP" 'if [ -f /etc/os-release ]; then . /etc/os-release; echo $ID; else echo unknown; fi')
case "$REMOTE_OS" in
ubuntu|debian) OS_TYPE="ubuntu" ;;
rhel|centos|rocky|almalinux) OS_TYPE="rhel" ;;
amzn) OS_TYPE="amazon" ;;
sles|suse) OS_TYPE="suse" ;;
*) OS_TYPE="unknown" ;;
esac

REMOTE_HOSTNAME=$(sshpass -p "$REMOTE_PASS" ssh -o StrictHostKeyChecking=no "$REMOTE_USER@$REMOTE_IP" "hostname -f" 2>/dev/null || echo "$REMOTE_IP")
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
TYPE="audit"
LOG_FOLDER="./logs"
mkdir -p "$LOG_FOLDER"
LOG_FILE="$LOG_FOLDER/${REMOTE_HOSTNAME}${TIMESTAMP}${TYPE}.log"

run_cmd() {
local title="$1"
local cmd="$2"
echo "============================================================" | tee -a "$LOG_FILE"
echo "## $title" | tee -a "$LOG_FILE"
echo "============================================================" | tee -a "$LOG_FILE"
sshpass -p "$REMOTE_PASS" ssh -o StrictHostKeyChecking=no "$REMOTE_USER@$REMOTE_IP" "$cmd" 2>&1 | tee -a "$LOG_FILE"
}

if [ "$OS_TYPE" = "ubuntu" ]; then
run_cmd "Users and Sessions" "who; w; last -a -n 20"
run_cmd "High CPU/Memory Processes" "ps aux --sort=-%cpu | head -n 15; echo '---'; ps aux --sort=-%mem | head -n 15"
run_cmd "User Histories (last 20 per user)" "for h in /home//.bash_history /root/.bash_history; do [ -f $h ] && echo "--- $h" && tail -n 20 $h; done"
run_cmd "Auth Logs (last 24h)" "journalctl --since='24 hours ago' -u ssh --no-pager; echo '---'; grep -i 'Failed\|Invalid\|sudo' /var/log/auth.log 2>/dev/null | tail -n 200"
run_cmd "Privilege Checks" "getent group sudo; getent group admin; find /etc/sudoers -maxdepth 0 -type f -print -exec cat {} \;"
run_cmd "Package Changes" "grep -i 'install\|upgrade' /var/log/dpkg.log 2>/dev/null | tail -n 200"
run_cmd "File Modifications (/etc last 24h)" "find /etc -type f -mtime -1 -printf '%TY-%Tm-%Td %TH:%TM:%TS %p\n'"
elif [ "$OS_TYPE" = "rhel" ] || [ "$OS_TYPE" = "amazon" ]; then
run_cmd "Users and Sessions" "who; w; last -a -n 20"
run_cmd "High CPU/Memory Processes" "ps aux --sort=-%cpu | head -n 15; echo '---'; ps aux --sort=-%mem | head -n 15"
run_cmd "User Histories (last 20 per user)" "for h in /home//.bash_history /root/.bash_history; do [ -f $h ] && echo "--- $h" && tail -n 20 $h; done"
run_cmd "Auth Logs (last 24h)" "journalctl --since='24 hours ago' -u sshd --no-pager; echo '---'; grep -i 'Failed\|Invalid\|sudo' /var/log/secure 2>/dev/null | tail -n 200"
run_cmd "Privilege Checks" "getent group wheel; find /etc/sudoers -maxdepth 0 -type f -print -exec cat {} \;"
run_cmd "Package Changes" "yum history list | head -n 50; rpm -qa --last | head -n 50"
run_cmd "File Modifications (/etc last 24h)" "find /etc -type f -mtime -1 -printf '%TY-%Tm-%Td %TH:%TM:%TS %p\n'"
elif [ "$OS_TYPE" = "suse" ]; then
run_cmd "Users and Sessions" "who; w; last -a -n 20"
run_cmd "High CPU/Memory Processes" "ps aux --sort=-%cpu | head -n 15; echo '---'; ps aux --sort=-%mem | head -n 15"
run_cmd "User Histories (last 20 per user)" "for h in /home//.bash_history /root/.bash_history; do [ -f $h ] && echo "--- $h" && tail -n 20 $h; done"
run_cmd "Auth Logs (last 24h)" "journalctl --since='24 hours ago' --no-pager; echo '---'; grep -i 'Failed\|Invalid\|sudo' /var/log/messages 2>/dev/null | tail -n 200"
run_cmd "Privilege Checks" "getent group wheel; find /etc/sudoers -maxdepth 0 -type f -print -exec cat {} \;"
run_cmd "Package Changes" "zypper ps; tail -n 200 /var/log/zypp/history"
run_cmd "File Modifications (/etc last 24h)" "find /etc -type f -mtime -1 -printf '%TY-%Tm-%Td %TH:%TM:%TS %p\n'"
else
run_cmd "Users and Sessions" "who; w; last -a -n 20"
run_cmd "Processes" "ps aux --sort=-%cpu | head -n 15"
run_cmd "Journal (24h)" "journalctl --since='24 hours ago' --no-pager"
run_cmd "Recent /etc changes" "find /etc -mtime -1"
fi

echo "============================================================" | tee -a "$LOG_FILE"
echo "Audit completed for $REMOTE_HOSTNAME" | tee -a "$LOG_FILE"
echo "Report saved to $LOG_FILE" | tee -a "$LOG_FILE"
echo "============================================================" | tee -a "$LOG_FILE"

