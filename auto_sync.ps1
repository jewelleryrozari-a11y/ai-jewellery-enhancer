param (
    [int]$IntervalSeconds = 60
)

Write-Host "===============================================" -ForegroundColor Cyan
Write-Host "  GitHub Auto-Sync Bot is Running!             " -ForegroundColor Green
Write-Host "  Checking for changes every $IntervalSeconds seconds...  " -ForegroundColor Yellow
Write-Host "  Press Ctrl+C to stop.                        " -ForegroundColor Red
Write-Host "===============================================" -ForegroundColor Cyan

while ($true) {
    # Check if a git repository exists in this folder
    if (!(Test-Path -Path ".git" -PathType Container)) {
        Write-Host "Error: Not a Git repository. Please initialize git and set up your remote branch first." -ForegroundColor Red
        Start-Sleep -Seconds 30
        continue
    }

    # Check for changes (untracked, modified, deleted)
    $status = git status --porcelain
    
    if (![string]::IsNullOrWhiteSpace($status)) {
        $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
        Write-Host "`n[$timestamp] Changes detected. Syncing to GitHub..." -ForegroundColor Yellow
        
        # Add all local changes
        git add .
        
        # Commit with the current timestamp
        git commit -m "Auto-sync update: $timestamp" | Out-Null
        
        # Push to the remote default branch (main)
        # Note: If your branch is "master", change 'main' to 'master'
        $pushOutput = git push origin main 2>&1
        
        if ($LASTEXITCODE -eq 0 -or $pushOutput -match "Everything up-to-date") {
            Write-Host "[$timestamp] Sync complete! Uploaded automatically to GitHub." -ForegroundColor Green
        } else {
            Write-Host "[$timestamp] Failed to push to remote. Please check your internet connection or git login permissions." -ForegroundColor Red
            Write-Host $pushOutput
        }
    }
    
    Start-Sleep -Seconds $IntervalSeconds
}
