# CLAUDE.md — AI Assistant Guide for fusion-demo-apps

## Repository Overview

**fusion-demo-apps** is a collection of demo applications. This repository is in its early stages of development.

## Repository Status

This repository was freshly initialized. As content is added, this document should be updated to reflect the current project structure, tooling, and conventions.

## Project Structure

```
fusion-demo-apps/
├── CLAUDE.md          # AI assistant guidance (this file)
└── (additional files and directories to be added)
```

## Development Workflow

### Getting Started

1. Clone the repository
2. Install dependencies (tooling TBD — update this section when a package manager and framework are chosen)
3. Follow the conventions below when contributing

### Branch Strategy

- Feature branches should follow the pattern: `claude/<description>-<session-id>` for AI-assisted work
- Keep commits focused and descriptive

## Conventions

### Code Style

- Follow the linting and formatting rules configured in the project (to be established)
- Prefer clear, readable code over clever one-liners
- Keep functions small and focused on a single responsibility

### Commit Messages

- Use clear, descriptive commit messages
- Start with a verb in imperative mood (e.g., "Add", "Fix", "Update", "Remove")
- Keep the subject line under 72 characters

### Testing

- Testing framework and strategy TBD
- All new features should include tests once a testing framework is adopted

## Updating This File

This CLAUDE.md should be kept up to date as the project evolves. When adding:

- **New frameworks or libraries**: Document them here with setup instructions
- **Build tools**: Add build/run commands to the Development Workflow section
- **Project structure changes**: Update the Project Structure diagram
- **Coding conventions**: Add to the Conventions section
- **Environment variables or secrets**: Document required env vars (never commit actual values)
- **CI/CD pipelines**: Document the pipeline stages and how to run checks locally
