<!--
Copyright (c) 2023 Salesforce.com, inc.
All rights reserved.
SPDX-License-Identifier: BSD-3-Clause
For full license text, see the LICENSE file in the repo root or https://opensource.org/licenses/BSD-3-Clause

-->
# LogAI Developer Documentation

Welcome to the comprehensive LogAI developer reference documentation. This documentation provides complete guidance for developers working on the LogAI project.

## 📚 Documentation Index

### Getting Started
- **[Product Overview](01-PRODUCT-OVERVIEW.md)** - Learn about LogAI, its history, features, and technology stack
- **[Global Guidelines](02-GLOBAL-GUIDELINES.md)** - Essential DO's and DON'Ts for all developers

### Architecture & Design
- **[System Architecture](03-SYSTEM-ARCHITECTURE.md)** - High-level system design and component relationships
- **[Module Structure](04-MODULE-STRUCTURE.md)** - Directory layout, module organization, and responsibilities
- **[API Reference](05-API-REFERENCE.md)** - Complete reference for all classes, methods, and functions

### Implementation Details
- **[Data Flows](06-DATA-FLOWS.md)** - Data flow diagrams, sequences, and processing pipelines
- **[Microservices Architecture](07-MICROSERVICES.md)** - Current design and future microservices migration

### Configuration & Setup
- **[Configuration Guide](08-CONFIGURATION.md)** - Configuration classes, YAML setup, parameters

### Development Guides
- **[Callbacks Guide](09-CALLBACKS-GUIDE.md)** - Dash callbacks architecture and patterns
- **[Bugs & Lessons Learned](10-BUGS-AND-LESSONS.md)** - Detailed bug reports with root causes and solutions
- **[Testing Guide](11-TESTING-GUIDE.md)** - Unit tests, integration tests, manual testing
- **[Common Tasks](12-COMMON-TASKS.md)** - How-to guides for frequent development tasks
- **[Performance Optimization](13-PERFORMANCE.md)** - Caching, optimization tips, best practices
- **[Security Guidelines](14-SECURITY.md)** - Security best practices and input validation

### Support
- **[Troubleshooting](15-TROUBLESHOOTING.md)** - Common issues and solutions
- **[Changelog](CHANGELOG.md)** - Version history and feature timeline
- **[Contributing](CONTRIBUTING.md)** - Contribution guidelines

## 🚀 Quick Start for Developers

### 1. First Time Setup
```bash
cd <repo>
python -m venv .venv311
source .venv311/bin/activate
pip install -r requirements.txt
```

### 2. Understand the Structure
1. Read **[Product Overview](01-PRODUCT-OVERVIEW.md)** (5 min)
2. Read **[Global Guidelines](02-GLOBAL-GUIDELINES.md)** (10 min)
3. Read **[System Architecture](03-SYSTEM-ARCHITECTURE.md)** (10 min)

### 3. Start Development
1. Check **[Module Structure](04-MODULE-STRUCTURE.md)** to find your module
2. Review **[API Reference](05-API-REFERENCE.md)** for the classes you'll use
3. Understand **[Data Flows](06-DATA-FLOWS.md)** for your feature
4. Follow patterns in **[Common Tasks](12-COMMON-TASKS.md)**

### 4. Before Committing
1. Review **[Global Guidelines](02-GLOBAL-GUIDELINES.md)** - DO's and DON'Ts
2. Check **[Testing Guide](11-TESTING-GUIDE.md)** - Add tests
3. Run linter and type checks
4. Review **[Security Guidelines](14-SECURITY.md)**

## 📖 Documentation by Role

### New Developer
1. Product Overview (01)
2. Global Guidelines (02)
3. System Architecture (03)
4. Module Structure (04)
5. Common Tasks (12)

### Backend Developer
1. API Reference (05)
2. Data Flows (06)
3. Microservices (07)
4. Configuration (08)
5. Callbacks Guide (09)

### Frontend Developer
1. Callbacks Guide (09)
2. System Architecture (03)
3. Common Tasks (12)
4. Performance (13)

### DevOps/SRE
1. Microservices (07)
2. Configuration (08)
3. Security (14)
4. Performance (13)

### QA/Tester
1. Testing Guide (11)
2. Troubleshooting (15)
3. Bug Reports (10)

## 🐛 Recent Updates (by Haider Ali - Dec 2025)

### Features Added
- ✅ Pre-execution attribute loading in clustering tab
- ✅ Enhanced callback architecture with duplicate handling
- ✅ Improved error messages and user feedback

### Bugs Fixed
- ✅ Attributes dropdown now populates immediately after file selection
- ✅ Fixed duplicate callback outputs error
- ✅ Resolved FileManager import issues
- ✅ Fixed SettingWithCopyWarning in DataFrame operations

### Documentation Added
- ✅ Complete system architecture diagrams
- ✅ Detailed API reference
- ✅ Microservices migration guide
- ✅ Bug reports with lessons learned

See **[Bugs & Lessons Learned](10-BUGS-AND-LESSONS.md)** for detailed information.

## 📋 Project Structure

```
logai-main/
├── docs/                    # 📚 You are here
├── logai/                   # Main package
│   ├── gui/                 # Web UI (Dash)
│   ├── applications/        # Application engines
│   ├── dataloader/          # Data loading
│   ├── information_extraction/  # Processing
│   ├── preprocess/          # Preprocessing
│   ├── algorithms/          # ML algorithms
│   ├── analysis/            # Analysis
│   └── utils/               # Utilities
├── tests/                   # Test suite
└── README.md               # Project README
```

## 🔗 Important Links

- **GitHub**: [salesforce/logai](https://github.com/salesforce/logai)
- **Issues**: [GitHub Issues](https://github.com/salesforce/logai/issues)
- **Discussions**: [GitHub Discussions](https://github.com/salesforce/logai/discussions)

## 📞 Contact & Support

- **Maintainers**: Development Team
- **Documentation**: Last updated Dec 16, 2025
- **Next Review**: March 2026

## 📄 License

Copyright (c) 2023 Salesforce.com, inc.
All rights reserved.
SPDX-License-Identifier: BSD-3-Clause

---

**Happy Coding! 🎉**

For questions or issues with the documentation, please open an issue in the repository.