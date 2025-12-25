# GitHub Setup Script for Document Search App
# Author: Dr. Zakaria Abokabera

Write-Host "🚀 Setting up Document Search App for GitHub..." -ForegroundColor Green
Write-Host ""

# Check if git is installed
if (!(Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Git is not installed. Please install Git first." -ForegroundColor Red
    exit 1
}

Write-Host "📝 Initializing Git repository..." -ForegroundColor Cyan
git init

Write-Host "📄 Adding all files..." -ForegroundColor Cyan
git add .

Write-Host "💾 Creating initial commit..." -ForegroundColor Cyan
git commit -m "Initial commit - Document Search App by Dr. Zakaria Abokabera

Features:
- Advanced semantic search with LEANN
- Full Arabic language support
- AI-powered chat with OpenRouter
- Dark mode UI
- Export to JSON, Excel, PDF
- Analytics dashboard
- Smart caching system
- Multi-format support (PDF, DOCX, Excel, PowerPoint)

Author: Dr. Zakaria Abokabera
License: MIT"

Write-Host ""
Write-Host "✅ Local repository is ready!" -ForegroundColor Green
Write-Host ""
Write-Host "📋 Next steps:" -ForegroundColor Yellow
Write-Host "1. Create a new repository on GitHub: https://github.com/new" -ForegroundColor White
Write-Host "2. Repository name: document-search-app" -ForegroundColor White
Write-Host "3. Make it public" -ForegroundColor White
Write-Host "4. Don't initialize with README (we already have one)" -ForegroundColor White
Write-Host ""
Write-Host "5. Then run these commands:" -ForegroundColor Yellow
Write-Host "   git remote add origin https://github.com/YOUR_USERNAME/document-search-app.git" -ForegroundColor Cyan
Write-Host "   git branch -M main" -ForegroundColor Cyan
Write-Host "   git push -u origin main" -ForegroundColor Cyan
Write-Host ""
Write-Host "🎉 Your project will be live on GitHub!" -ForegroundColor Green
