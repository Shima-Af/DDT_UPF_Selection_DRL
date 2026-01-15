# Contributing to UPF Digital Twin

Thank you for your interest in contributing to the UPF Digital Twin project! This document provides guidelines and instructions for contributing. 

## Table of Contents

1. [Code of Conduct](#code-of-conduct)
2. [Getting Started](#getting-started)
3. [Development Workflow](#development-workflow)
4. [Coding Standards](#coding-standards)
5. [Testing](#testing)
6. [Documentation](#documentation)
7. [Submitting Changes](#submitting-changes)
8. [Review Process](#review-process)

## Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inclusive environment for all contributors, regardless of background or identity. 

### Expected Behavior

- Be respectful and considerate
- Welcome newcomers and help them get started
- Provide constructive feedback
- Accept constructive criticism gracefully
- Focus on what is best for the project and community

### Unacceptable Behavior

- Harassment, discrimination, or offensive comments
- Personal attacks or trolling
- Publishing others' private information
- Any conduct that would be considered inappropriate in a professional setting

## Getting Started

### Prerequisites

- Python 3.8 or higher
- Git
- Virtual environment tool (venv, conda)
- Basic understanding of reinforcement learning (helpful but not required)

### Setting Up Development Environment

1. **Fork the repository**

   Click the "Fork" button on GitHub to create your own copy. 

2. **Clone your fork**

   ```bash
   git clone https://github.com/YOUR_USERNAME/upf-digital-twin.git
   cd upf-digital-twin
   ```

3. **Add upstream remote**

   ```bash
   git remote add upstream https://github.com/ORIGINAL_OWNER/upf-digital-twin.git
   ```

4. **Create virtual environment**

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

5. **Install dependencies**

   ```bash
   # Install project dependencies
   pip install -r requirements.txt
   
   # Install development dependencies
   pip install -r requirements-dev.txt
   
   # Install in editable mode
   pip install -e .
   ```

6. **Verify installation**

   ```bash
   pytest tests/
   ```

## Development Workflow

### 1. Create a Branch

Always create a new branch for your work:

```bash
# Update your main branch
git checkout main
git pull upstream main

# Create feature branch
git checkout -b feature/your-feature-name

# Or for bug fixes
git checkout -b fix/bug-description
```

**Branch Naming Conventions:**
- `feature/` - New features
- `fix/` - Bug fixes
- `docs/` - Documentation updates
- `refactor/` - Code refactoring
- `test/` - Test additions or modifications
- `perf/` - Performance improvements

### 2. Make Changes

- Write clear, concise commit messages
- Keep commits atomic (one logical change per commit)
- Test your changes thoroughly

### 3. Commit Your Changes

```bash
git add .
git commit -m "feat: add new surrogate model architecture"
```

**Commit Message Format:**

```
<type>:  <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Example:**
```
feat: add support for custom reward functions

- Implement RewardFunction base class
- Add three pre-defined reward functions
- Update documentation with examples

Closes #123
```

### 4. Keep Your Branch Updated

```bash
git fetch upstream
git rebase upstream/main
```

### 5. Push to Your Fork

```bash
git push origin feature/your-feature-name
```

## Coding Standards

### Python Style Guide

We follow [PEP 8](https://pep8.org/) with some modifications. 

#### Key Points

- **Line Length**: Maximum 100 characters (not 79)
- **Indentation**: 4 spaces (no tabs)
- **Imports**: Group in order: standard library, third-party, local
- **Docstrings**: Use Google-style docstrings

#### Example

```python
"""Module for UPF surrogate models."""

import numpy as np
from typing import Optional, Tuple

from src.models.base import BaseModel


class PowerModel(BaseModel):
    """
    Predicts power consumption for UPF. 
    
    This model uses a polynomial regression approach to estimate
    power consumption based on traffic load.
    
    Attributes:
        coefficients: Model coefficients
        idle_power: Minimum power consumption (kW)
    
    Example:
        >>> model = PowerModel(coefficients=[1.5, 0.01, 0.0001])
        >>> power = model.predict(traffic=500. 0)
        >>> print(f"Power: {power:.2f} kW")
    """
    
    def __init__(
        self,
        coefficients:  np.ndarray,
        idle_power: float = 1.0
    ):
        """
        Initialize PowerModel.
        
        Args:
            coefficients:  Polynomial coefficients [c0, c1, c2, ...]
            idle_power: Minimum power consumption in kW
        
        Raises:
            ValueError: If coefficients array is empty
        """
        if len(coefficients) == 0:
            raise ValueError("Coefficients cannot be empty")
        
        self.coefficients = coefficients
        self.idle_power = idle_power
    
    def predict(self, traffic: float) -> float:
        """
        Predict power consumption.
        
        Args:
            traffic: Traffic load in Mbps
        
        Returns:
            Predicted power consumption in kW
        
        Raises:
            ValueError: If traffic is negative
        """
        if traffic < 0:
            raise ValueError(f"Traffic must be non-negative, got {traffic}")
        
        # Calculate power using polynomial
        power = sum(
            coef * (traffic ** i)
            for i, coef in enumerate(self.coefficients)
        )
        
        # Ensure minimum power
        return max(power, self.idle_power)
```

### Code Formatting

We use automated tools for formatting:

```bash
# Format code with black
black src/ tests/

# Sort imports with isort
isort src/ tests/

# Check with flake8
flake8 src/ tests/

# Type checking with mypy
mypy src/
```

### Type Hints

Always use type hints for function signatures: 

```python
from typing import List, Dict, Optional, Tuple, Union

def process_data(
    data:  np.ndarray,
    window_size: int = 5,
    normalize: bool = True
) -> Tuple[np.ndarray, Dict[str, float]]:
    """Process data and return results."""
    # Implementation
    pass
```

## Testing

### Writing Tests

- Place tests in `tests/` directory
- Mirror the source structure
- Use descriptive test names
- Test edge cases and error conditions

#### Example Test

```python
"""Tests for PowerModel."""

import pytest
import numpy as np

from src.models import PowerModel


class TestPowerModel:
    """Test suite for PowerModel."""
    
    @pytest.fixture
    def model(self):
        """Create a PowerModel instance for testing."""
        return PowerModel(
            coefficients=np.array([1.5, 0.01, 0.0001]),
            idle_power=1.0
        )
    
    def test_predict_normal_traffic(self, model):
        """Test prediction with normal traffic."""
        power = model.predict(traffic=500.0)
        assert power > model.idle_power
        assert isinstance(power, float)
    
    def test_predict_zero_traffic(self, model):
        """Test prediction with zero traffic."""
        power = model.predict(traffic=0.0)
        assert power == model.idle_power
    
    def test_predict_negative_traffic_raises(self, model):
        """Test that negative traffic raises ValueError."""
        with pytest.raises(ValueError, match="non-negative"):
            model.predict(traffic=-100.0)
    
    def test_predict_batch(self, model):
        """Test batch prediction."""
        traffic = np.array([100, 200, 300, 400, 500])
        powers = model.predict_batch(traffic)
        
        assert len(powers) == len(traffic)
        assert all(p > model.idle_power for p in powers)
        assert powers[0] < powers[-1]  # Power increases with traffic
```

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_models.py

# Run with coverage
pytest --cov=src tests/

# Generate HTML coverage report
pytest --cov=src --cov-report=html tests/
```

### Test Coverage

- Aim for >80% code coverage
- Focus on critical paths and edge cases
- Don't sacrifice test quality for coverage numbers

## Documentation

### Code Documentation

- All public classes and functions must have docstrings
- Use Google-style docstrings
- Include examples for complex functionality

### README Updates

If your changes affect usage, update the README:

- Installation instructions
- Usage examples
- Configuration options

### API Documentation

Update `docs/API.md` for: 

- New classes or functions
- Changed method signatures
- New parameters or return values

### Creating Notebooks

For tutorials or examples:

1. Place in `notebooks/`
2. Clear all outputs before committing
3. Include markdown cells explaining concepts
4. Test that notebook runs from top to bottom

## Submitting Changes

### 1. Create Pull Request

Go to GitHub and create a pull request from your branch to `main`.

### 2. PR Title and Description

**Title Format:**
```
<type>: Brief description
```

**Description Template:**
```markdown
## Description
Brief description of changes

## Motivation
Why is this change needed?

## Changes Made
- Change 1
- Change 2
- Change 3

## Testing
How was this tested? 

## Checklist
- [ ] Code follows style guidelines
- [ ] Tests added/updated
- [ ] Documentation updated
- [ ] All tests pass
- [ ] No decrease in code coverage

## Related Issues
Closes #123
Related to #456
```

### 3. Link Issues

- Use "Closes #123" to auto-close issues
- Use "Related to #456" for related issues

### 4. Request Reviewers

Tag relevant maintainers or team members. 

## Review Process

### For Contributors

1. **Be patient**:  Reviews may take a few days
2. **Be responsive**: Address feedback promptly
3. **Be open**: Accept suggestions constructively
4. **Ask questions**: If feedback is unclear, ask for clarification

### Review Criteria

Reviewers will check: 

- **Functionality**: Does it work as intended?
- **Tests**: Are there adequate tests?
- **Code Quality**: Is it readable and maintainable?
- **Documentation**: Is it properly documented?
- **Style**: Does it follow coding standards? 
- **Performance**: Are there performance concerns?

### After Approval

Once approved: 

1. Maintainer will merge your PR
2. Your branch will be deleted
3. You can delete your local branch: 
   ```bash
   git branch -d feature/your-feature-name
   ```

## Areas for Contribution

### Good First Issues

Look for issues labeled `good first issue`:

- Documentation improvements
- Adding examples
- Simple bug fixes
- Test coverage improvements

### High Priority Areas

- **New Surrogate Models**: Different architectures or algorithms
- **RL Algorithms**: Additional algorithms (A3C, TD3, etc.)
- **Visualization**: New dashboard components
- **Traffic Patterns**: More realistic traffic models
- **Optimization**: Performance improvements

### Feature Requests

To propose a new feature:

1. Open an issue with label `enhancement`
2. Describe the feature and its benefits
3. Discuss implementation approach
4. Wait for maintainer feedback before implementing

## Communication

### Channels

- **GitHub Issues**: Bug reports, feature requests
- **GitHub Discussions**: General questions, ideas
- **Pull Requests**: Code review and discussion

### Getting Help

If you need help: 

1. Check existing documentation
2. Search closed issues
3. Open a new issue with label `question`
4. Be specific about your problem

## Recognition

Contributors will be: 

- Listed in AUTHORS.md
- Mentioned in release notes
- Credited in documentation

## License

By contributing, you agree that your contributions will be licensed under the same license as the project (MIT License).

---

Thank you for contributing to UPF Digital Twin! 🎉

**Questions?** Open an issue with label `question` or reach out to maintainers.

**Last Updated**: January 2026