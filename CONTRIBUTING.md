# Contributing Guidelines

Thank you for your interest in contributing to this project!

## Getting Started

### 1. Clone and Setup

```bash
git clone <repository-url>
cd authWithurl
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

### 2. Create a Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

### 3. Make Changes

- Follow the existing code style
- Keep functions small and focused
- Add comments for complex logic
- Test your changes locally

### 4. Commit Changes

```bash
git add .
git commit -m "Clear, descriptive commit message"
```

### 5. Push and Create Pull Request

```bash
git push origin feature/your-feature-name
```

Then create a Pull Request on GitHub/GitLab.

## Code Style

- Use 4-space indentation
- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/)
- Use type hints where possible
- Keep lines under 100 characters

### Format Code

```bash
black app/
isort app/
```

### Check Types

```bash
mypy app/
```

## Testing

Before submitting:

```bash
pytest
```

## Areas for Contribution

- 🐛 Bug fixes
- ✨ New features (discuss in issues first)
- 📚 Documentation improvements
- 🧪 Test coverage
- 🎨 UI/UX enhancements
- ⚡ Performance improvements

## Common Improvements Needed

1. **Token Refresh**: Implement refresh token logic
2. **Database**: Replace in-memory sessions with persistent storage
3. **Rate Limiting**: Add rate limiting to API endpoints
4. **Error Handling**: Improve error messages and logging
5. **Tests**: Add comprehensive test coverage
6. **Documentation**: Add docstrings to all functions

## Questions?

- Open an issue to discuss
- Check existing documentation
- Look at similar implementations

## License

By contributing, you agree your code will be licensed under the MIT License.

---

Happy coding! 🚀
