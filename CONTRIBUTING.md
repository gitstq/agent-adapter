# Contributing to agent-adapter

Thank you for your interest in contributing!

## Development Setup

```bash
git clone https://github.com/gitstq/agent-adapter
cd agent-adapter
pip install -e ".[all]"   # install with all dependencies
```

## Running Tests

```bash
pytest tests/ -v
pytest tests/ --cov=agent_adapter --cov-report=term-missing
```

## Adding a New Format

1. Create `agent_adapter/formats/your_format.py`
2. Inherit from `BaseAgentFormat`
3. Implement `metadata()`, `normalize()`, `from_intermediate()`
4. Register in `agent_adapter/core/converter.py` `FORMAT_REGISTRY`
5. Add tests in `tests/test_converter.py`

## Code Style

- Follow PEP 8 (enforced by ruff)
- Use type hints where possible
- Add docstrings to all public functions
- Keep lines under 120 characters

## Commit Convention

Follow [Angular Commit](https://www.conventionalcommits.org/):
- `feat:` new feature
- `fix:` bug fix
- `docs:` documentation
- `test:` test additions
- `refactor:` code refactoring
