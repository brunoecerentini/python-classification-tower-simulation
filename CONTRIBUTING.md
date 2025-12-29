# Contributing to Seed Classification Tower Simulator

First off, thank you for considering contributing to this project! 🎉

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup](#development-setup)
- [Pull Request Process](#pull-request-process)
- [Coding Standards](#coding-standards)
- [Commit Message Guidelines](#commit-message-guidelines)

## 📜 Code of Conduct

This project adheres to a code of conduct that we expect all contributors to follow. Please be respectful and constructive in your interactions.

## 🤝 How Can I Contribute?

### Reporting Bugs

Before creating a bug report, please check existing issues to avoid duplicates.

**When filing a bug report, include:**
- Python version and operating system
- Steps to reproduce the issue
- Expected vs. actual behavior
- Error messages or logs
- Configuration settings (sanitized)

**Template:**
```markdown
**Environment:**
- Python version: 3.10.5
- OS: Windows 11
- Installation method: pip

**Steps to Reproduce:**
1. Run simulation with config X
2. Observe behavior Y
3. Error occurs at time Z

**Expected Behavior:**
[Description]

**Actual Behavior:**
[Description]

**Error Messages:**
```
[Paste error here]
```
```

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. 

**When suggesting an enhancement:**
- Use a clear, descriptive title
- Explain the current behavior and what you'd like to see
- Explain why this enhancement would be useful
- Include code examples if applicable

### Code Contributions

#### Good First Issues

Look for issues labeled `good first issue` or `help wanted` if you're new to the project.

**Areas where contributions are especially welcome:**
- 📊 **Visualization**: Add plotting/graphing capabilities
- 🧪 **Testing**: Expand test coverage
- 📝 **Documentation**: Improve explanations and examples
- ⚡ **Performance**: Optimize simulation speed
- 🌐 **Internationalization**: Add support for other languages
- 🔌 **Integration**: Add connectors for other industrial protocols

## 🛠️ Development Setup

### 1. Fork and Clone

```bash
# Fork the repo on GitHub, then:
git clone https://github.com/YOUR_USERNAME/seed-classification-simulator.git
cd seed-classification-simulator
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Create a Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

### 5. Make Your Changes

- Write clean, documented code
- Follow the coding standards below
- Test your changes thoroughly

### 6. Run Tests

```bash
# Run the simulation to ensure it completes
python src/main.py

# Check for basic functionality
python src/simulation_initializer.py
```

## 🔄 Pull Request Process

1. **Update Documentation**: Ensure README.md and docstrings are updated
2. **Test Thoroughly**: Verify your changes work in different scenarios
3. **Follow Code Style**: Use PEP 8 conventions
4. **Write Clear Commits**: Use meaningful commit messages (see below)
5. **Describe Your PR**: Explain what, why, and how

**PR Template:**
```markdown
## Description
[Brief description of changes]

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Enhancement
- [ ] Documentation update
- [ ] Performance improvement

## Testing
- [ ] Simulation runs to completion
- [ ] No new errors in logs
- [ ] Output data is valid
- [ ] Tested on [OS/Python version]

## Related Issues
Closes #[issue number]
```

## 💻 Coding Standards

### Python Style

- Follow **PEP 8** conventions
- Use **type hints** where appropriate
- Write **docstrings** for all public functions/classes
- Keep functions focused and under 50 lines when possible
- Use descriptive variable names

**Example:**

```python
def calculate_priority_score(sam: SiloAntesMesa, 
                             distribution_pct: float) -> float:
    """
    Calculate allocation priority score for a SAM.
    
    Combines occupancy level and distribution percentage to
    determine which SAM should receive table allocation priority.
    
    Args:
        sam: SAM silo object
        distribution_pct: Expected distribution percentage (0.0-1.0)
        
    Returns:
        Priority score (higher = more urgent)
        
    Example:
        >>> score = calculate_priority_score(sam_r1, 0.0625)
        >>> print(score)
        12.5
    """
    return distribution_pct * 100 + sam.percentual_ocupacao * 100
```

### Documentation

- **Module-level**: Describe purpose and key classes
- **Class-level**: Explain role and responsibilities
- **Function-level**: Document args, returns, and side effects
- **Complex logic**: Add inline comments explaining "why", not "what"

### Configuration

- Never hardcode values that might change
- Use `config/settings.py` for all parameters
- Add comments explaining the meaning and units
- Provide sensible defaults

## 📝 Commit Message Guidelines

Use conventional commit format:

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `perf`: Performance improvements
- `test`: Test additions or fixes
- `chore`: Maintenance tasks

**Examples:**

```
feat(allocation): add occupancy-weighted algorithm

Implements alternative allocation strategy that prioritizes
SAMs based on 90% occupancy + 10% distribution.

Closes #42
```

```
fix(mesa): prevent negative capacity calculation

Fixed edge case where table capacity could become negative
when multiple SAMs send simultaneously.
```

```
docs(readme): add algorithm flowcharts

Added visual diagrams explaining the SAM-to-table and
table-to-SSP allocation algorithms.
```

## 🧪 Testing Guidelines

### Before Submitting PR

- [ ] Run full simulation without errors
- [ ] Check output CSV files are generated
- [ ] Verify no degradation in performance
- [ ] Test edge cases (empty silos, full SSPs, etc.)
- [ ] Run with different configuration values

### Test Cases to Consider

1. **Normal Operation**: Standard flow with multiple hybrids
2. **Hybrid Changes**: Verify cleaning cycles trigger correctly
3. **SAM Overflow**: Test critical reallocation logic
4. **SSP Fullness**: Ensure tables can switch SSPs
5. **Empty Silos**: Handle gracefully when material runs out

## 🎯 Code Review Criteria

Pull requests will be reviewed for:

- **Correctness**: Does it work as intended?
- **Performance**: Does it maintain simulation speed?
- **Maintainability**: Is the code clear and well-documented?
- **Compatibility**: Does it break existing functionality?
- **Style**: Does it follow project conventions?

## ❓ Questions?

If you have questions about contributing:

1. Check existing issues and documentation
2. Open a GitHub Discussion
3. Tag your issue with `question`

---

## 🙏 Thank You!

Your contributions make this project better for everyone. We appreciate your time and effort!

**Happy coding!** 🚀
