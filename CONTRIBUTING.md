# Contributing to Document Search App

First off, thank you for considering contributing to Document Search App! 🎉

## Code of Conduct

By participating in this project, you are expected to uphold our Code of Conduct (see CODE_OF_CONDUCT.md).

## How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check the existing issues to avoid duplicates. When creating a bug report, include:

- **Clear title and description**
- **Steps to reproduce**
- **Expected behavior**
- **Actual behavior**
- **Screenshots** (if applicable)
- **Environment details** (OS, Python version, etc.)

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, include:

- **Clear description** of the feature
- **Use cases** and benefits
- **Possible implementation** (if you have ideas)

### Pull Requests

1. Fork the repository
2. Create a new branch (`git checkout -b feature/AmazingFeature`)
3. Make your changes
4. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
5. Push to the branch (`git push origin feature/AmazingFeature`)
6. Open a Pull Request

#### Pull Request Guidelines

- Update the README.md with details of changes if needed
- Update requirements.txt if you add dependencies
- Follow the existing code style
- Add comments for complex logic
- Test your changes thoroughly

### Development Setup

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/document-search-app.git
cd document-search-app

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file from example
cp .env.example .env
# Add your API keys to .env

# Run the application
python app.py
```

## Style Guidelines

### Python Code Style

- Follow PEP 8 guidelines
- Use meaningful variable and function names
- Add docstrings for functions and classes
- Keep functions focused and concise

### Git Commit Messages

- Use the present tense ("Add feature" not "Added feature")
- Use the imperative mood ("Move cursor to..." not "Moves cursor to...")
- Limit the first line to 72 characters
- Reference issues and pull requests after the first line

### Arabic Language Support

This project has extensive Arabic language support. When contributing:

- Ensure Arabic text is properly encoded (UTF-8)
- Test with Arabic documents
- Maintain RTL (Right-to-Left) UI support
- Keep Arabic UI strings consistent

## Questions?

Feel free to contact the project maintainer:

**Dr. Zakaria Abokabera**
- Email: [Your Email]
- GitHub: [@YourGitHubUsername]

Thank you for contributing! 🚀
