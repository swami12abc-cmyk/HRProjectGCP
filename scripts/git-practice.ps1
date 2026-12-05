# Run from the repository root in PowerShell. This script is intentionally
# a guided reference; execute commands individually to learn them.
Write-Host "Git practice commands (run one at a time):" -ForegroundColor Cyan
@'
git status
git branch
git switch -c feature/add-case-priority
git status
git add .
git commit -m "feat: add case priority"
git log --oneline --decorate -5
git switch develop
git merge feature/add-case-priority
git branch -d feature/add-case-priority
git remote -v
git fetch origin
git push -u origin develop
'@ | Write-Host
