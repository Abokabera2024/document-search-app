# 🔍 Document Search App with AI

<div align="center">

![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-green.svg)
![Flask](https://img.shields.io/badge/flask-3.0.0-red.svg)
![License](https://img.shields.io/badge/license-MIT-yellow.svg)

**Advanced AI-Powered Document Search Application with Full Arabic Support**

[Features](#key-features-) • [Installation](#quick-installation-) • [Usage](#advanced-usage-) • [Contributing](#contributing-) • [License](#license-)

</div>

---

## 👨‍💻 Developer

**Dr. Zakaria Abokabera**
- 🎓 AI & Forensic Analysis Expert
- 💼 Specialist in Natural Language Processing & Computer Vision
- 🔬 Researcher in Digital Security & Authentication

---

## 📖 Overview

An advanced web application that uses artificial intelligence for semantic document search with full Arabic language support. Features an intuitive interface with advanced capabilities including intelligent chat, analytics, and comprehensive export options.

## Key Features ✨

### 🔍 Smart Search
- **Advanced Semantic Search**: LEANN-powered search with intelligent caching
- **Arabic Language Processing**: Full Arabic support with text normalization
- **Advanced Filters**: Filter by file type, match score, and sorting
- **Highlighting**: Matched keywords highlighted in results

### 📄 Multi-Format Support
- **PDF** - Read and index PDF files
- **DOCX** - Process Word documents  
- **Excel (XLSX, XLS)** - Extract data from spreadsheets
- **PowerPoint (PPTX)** - Read presentation content
- **TXT, MD** - Plain text and Markdown files

### 💬 Advanced AI Chat
- **Memory System**: Remembers conversation context
- **OpenRouter Integration**: Uses advanced AI models
- **Session Management**: Manages chat sessions
- **Context-Aware**: Understands context and related questions

### 📤 Comprehensive Export
- **JSON**: Export results in JSON format
- **Excel**: Create formatted Excel reports
- **PDF**: Generate professional PDF reports

### 💾 Advanced Database
- **SQLite Integration**: Persistent data storage
- **Search History**: Complete search operation logs
- **Chat History**: Save all conversations
- **Export Tracking**: Track export operations

### ⚡ Performance Optimizations
- **Smart Caching**: Intelligent cache system for search and chat
- **Hit Rate Tracking**: Monitor cache efficiency
- **Auto Cleanup**: Automatic cleanup of expired data

### 🎨 Modern UI
- **Dark Mode**: Eye-friendly night mode
- **Responsive Design**: Compatible with all devices
- **Modern UI**: Clean and easy-to-use design
- **Real-time Updates**: Instant updates

### 📊 Analytics Dashboard
- **Statistics**: Comprehensive usage statistics
- **Top Documents**: Most accessed documents
- **Recent Activity**: Latest operations
- **Cache Analytics**: Cache performance analysis

### 🔒 Security & Privacy
- **Environment Variables**: API Keys protection
- **Secure Storage**: Safe data storage
- **Local Processing**: Local processing for privacy

## Quick Installation 🚀

### 1. Install Prerequisites

Make sure Python 3.9+ and pip are installed:

```bash
python --version
```

### 2. Setup Environment Variables

Copy `.env.example` to `.env` and edit the values:

```bash
cp .env.example .env
```

Then edit `.env` file and add your API Key:

```env
OPENROUTER_API_KEY=your_api_key_here
```

### 3. Install Required Libraries

```bash
cd document-search-app
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python app.py
```

Open browser at: **http://localhost:5000**

## Advanced Usage 📖

### Basic Search
1. Upload a document from the homepage
2. Select index from the dropdown
3. Enter search query
4. View results with highlighting

### Advanced Search
- Use filters to specify file type
- Set minimum match score
- Choose sorting method (relevance or date)

### Chat with Document
1. Select an index
2. Click "AI Chat"
3. Ask your questions
4. System remembers conversation context

### Export Results
- Click export button after search
- Choose format (JSON, Excel, PDF)
- File downloads automatically

### Dashboard
- Go to `/dashboard`
- View comprehensive statistics
- Track performance and usage
- Clear cache when needed

## Technical Architecture 🏗️

```
document-search-app/
├── app.py                  # Main Flask application
├── models.py               # Database models
├── cache_manager.py        # Cache management
├── export_helper.py        # Export helper
├── arabic_processor.py     # Arabic language processor
├── requirements.txt        # Required libraries
├── .env                    # Environment variables (don't share!)
├── .env.example            # Environment variables template
├── .gitignore             # Files to ignore
├── templates/
│   ├── index.html         # Homepage
│   └── dashboard.html     # Dashboard
├── static/
│   ├── style.css          # Styling
│   └── script.js          # Frontend scripts
├── uploads/               # User files
├── indexes/               # LEANN indexes & chunks
├── exports/               # Exported files
└── document_search.db     # Database
```

## Technologies Used 💻

### Backend
- **Flask 3.0**: Web framework
- **Flask-SQLAlchemy**: Database ORM
- **LEANN**: Vector database
- **PyPDF2**: PDF processing
- **python-docx**: DOCX processing
- **openpyxl**: Excel reading
- **python-pptx**: PowerPoint reading
- **ReportLab**: PDF generation
- **python-dotenv**: Environment variable management

### Frontend
- **HTML5/CSS3**: Structure and design
- **JavaScript ES6+**: Interactivity
- **Fetch API**: Server communication
- **CSS Variables**: Dynamic themes

### AI/ML
- **OpenRouter API**: Advanced AI models
- **Context Management**: Conversation context management
- **Arabic NLP**: Arabic language processing

### Database
- **SQLite**: Lightweight database
- **SQLAlchemy**: Advanced ORM
- **Relationships**: Inter-table relationships

## Advanced Features 🎯

### Cache System
- Search cache (5 minutes)
- Chat cache (10 minutes)
- Automatic cleanup
- Detailed statistics

### Arabic Language Processing
- Diacritic removal
- Character normalization
- Stop words filtering
- Keyword extraction

### Database Features
- Search history storage
- Chat conversation saving
- Export operation tracking
- Usage statistics

## API Endpoints 🔌

### Documents
- `POST /upload` - Upload new document
- `GET /indexes` - List indexes
- `DELETE /delete/<index_name>` - Delete index

### Search
- `POST /search` - Search in index
- `POST /chat` - Chat with document

### Export
- `POST /export/search` - Export search results
- `GET /export/chat/<session_id>` - Export conversations

### Statistics
- `GET /statistics` - Comprehensive statistics
- `GET /cache/stats` - Cache statistics
- `POST /cache/clear` - Clear cache
- `POST /analyze/text` - Analyze Arabic text

### Pages
- `GET /` - Homepage
- `GET /dashboard` - Dashboard

## Advanced Configuration ⚙️

### Change LLM Model

In `app.py`, modify:

```python
OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY', '')
OPENROUTER_MODEL = os.getenv('OPENROUTER_MODEL', 'openai/gpt-oss-safeguard-20b')
```

## Troubleshooting 🔧

### Error: LEANN not installed

```bash
pip install leann-core
```

### Error: PyPDF2 not installed

```bash
pip install PyPDF2
```

### Error: python-docx not installed

```bash
pip install python-docx
```

### Memory issues with large files

- Reduce `chunk_size` in app.py
- Use smaller files
- Increase system memory

## Performance & Optimization 📈

### Tips for Better Performance

1. **Chunk Size**: 
   - Arabic texts: 300-500 characters
   - English texts: 500-1000 characters

2. **Number of Results (top_k)**:
   - Quick search: 3-5
   - Comprehensive search: 10-20

3. **Memory**:
   - Minimum: 4GB RAM
   - Recommended: 8GB+ RAM

## Contributing 🤝

We welcome contributions! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details.

### How to Contribute

1. Fork the project
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## License 📄

This project is licensed under **MIT License** - see [LICENSE](LICENSE) file for details.

```
MIT License

Copyright (c) 2025 Dr. Zakaria Abokabera

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files...
```

## Support & Contact 📧

**Dr. Zakaria Abokabera**
- 📧 Email: zakariapharm@gmail.com
- 💼 GitHub: [@Abokbera2024](https://github.com/Abokbera2024)
- 🌐 LinkedIn: [Your Profile]

## Acknowledgments 🙏

- Special thanks to the open-source developer community
- Flask & SQLAlchemy for excellent infrastructure
- OpenRouter for AI services

---

<div align="center">

**Made with ❤️ by Dr. Zakaria Abokabera**

⭐ If you like this project, don't forget to give it a star!

[Report Bug](https://github.com/Abokbera2024/document-search-app/issues) • [Request Feature](https://github.com/Abokbera2024/document-search-app/issues)

</div>
