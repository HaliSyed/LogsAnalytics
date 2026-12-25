<#
.SYNOPSIS
    Collect Windows event logs as JSON Lines for LogsAnalytics (OS Logs tab or
    python -m logai.parsers.windows_parser).

.DESCRIPTION
    Reads the chosen event logs for the last N hours with Get-WinEvent and
    writes one JSON object per event, including the named EventData fields
    that the security detections use (TargetUserName, IpAddress, LogonType,
    ServiceName, ScriptBlockText, ...). Read-only: it changes nothing on the
    machine.

    The Security log needs an elevated (Run as administrator) prompt. Logs
    that do not exist or cannot be read are skipped with a warning.

    The output holds user names, IP addresses and host names. Treat it as
    confidential and do not commit it to a repository.

.EXAMPLE
    .\collect_windows_events.ps1 -Hours 24
.EXAMPLE
    .\collect_windows_events.ps1 -Hours 6 -Logs Security,System -OutDir C:\Temp -NoMessage
.EXAMPLE
    # Remote machine, over WinRM (needs rights on the target)
    Invoke-Command -ComputerName SRV01 -FilePath .\collect_windows_events.ps1 -ArgumentList 24
#>
[CmdletBinding()]
param(
    [int]$Hours = 24,
    [string[]]$Logs = @(
        'Security',
        'System',
        'Application',
        'Microsoft-Windows-PowerShell/Operational',
        'Microsoft-Windows-Sysmon/Operational',
        'Microsoft-Windows-Windows Defender/Operational'
    ),
    [string]$OutDir = '.',
    [int]$MaxEventsPerLog = 50000,
    # Skip the rendered message text: much faster, and the parser builds a
    # short description from the event fields instead.
    [switch]$NoMessage
)

$ErrorActionPreference = 'Stop'
# "-Logs System,Security" arrives as one string when run with powershell -File.
$Logs = @($Logs | ForEach-Object { $_ -split ',' } | ForEach-Object { $_.Trim() } | Where-Object { $_ })
$start = (Get-Date).AddHours(-$Hours)
$stamp = Get-Date -Format 'yyyyMMdd_HHmmss'
$outFile = Join-Path $OutDir ("{0}_{1}_windows_events.jsonl" -f $env:COMPUTERNAME, $stamp)
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole(
    [Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin -and $Logs -contains 'Security') {
    Write-Warning 'Not elevated: the Security log will be skipped. Run as administrator to include it.'
}

$writer = [System.IO.StreamWriter]::new($outFile, $false, [System.Text.UTF8Encoding]::new($false))
$total = 0
try {
    foreach ($log in $Logs) {
        try {
            $events = Get-WinEvent -FilterHashtable @{ LogName = $log; StartTime = $start } `
                -MaxEvents $MaxEventsPerLog -ErrorAction Stop
        } catch {
            Write-Warning ("Skipping '{0}': {1}" -f $log, $_.Exception.Message)
            continue
        }
        $n = 0
        foreach ($e in $events) {
            $data = [ordered]@{}
            try {
                $xml = [xml]$e.ToXml()
                $i = 0
                foreach ($d in @($xml.Event.EventData.Data)) {
                    if ($null -eq $d) { continue }
                    $name = if ($d.Name) { $d.Name } else { "param$i" }
                    $value = if ($d -is [string]) { $d } else { $d.'#text' }
                    if ($value) { $data[$name] = $value }
                    $i++
                }
            } catch { }
            $obj = [ordered]@{
                TimeCreated          = $e.TimeCreated.ToUniversalTime().ToString('o')
                Id                   = $e.Id
                ProviderName         = $e.ProviderName
                LogName              = $e.LogName
                Level                = $e.Level
                LevelDisplayName     = $e.LevelDisplayName
                KeywordsDisplayNames = @($e.KeywordsDisplayNames)
                MachineName          = $e.MachineName
                RecordId             = $e.RecordId
                ProcessId            = $e.ProcessId
                UserId               = if ($e.UserId) { $e.UserId.Value } else { $null }
                EventData            = $data
            }
            if (-not $NoMessage) {
                try { $obj.Message = $e.Message } catch { $obj.Message = $null }
            }
            $writer.WriteLine(($obj | ConvertTo-Json -Compress -Depth 4))
            $n++
        }
        Write-Host ("{0,-50} {1,7} events" -f $log, $n)
        $total += $n
    }
} finally {
    $writer.Dispose()
}
Write-Host ("Wrote {0} events to {1}" -f $total, (Resolve-Path $outFile))
