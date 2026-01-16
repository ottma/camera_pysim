# MCP Server Setup Guide

## Recommended MCP Servers for Camera PySim Development

Based on your project architecture (Python/FastAPI, YAML configs, JSON persistence, Docker deployment), here are the most useful MCP servers:

### 1. **Filesystem MCP Server** ⭐ **Highly Recommended**
- **Use Case**: Reading/writing YAML configs (`cameras.yaml`, `targets.yaml`), JSON run history files
- **Repository**: `modelcontextprotocol/servers` - filesystem server
- **Why**: Essential for managing config files and run history data

### 2. **Git MCP Server** ⭐ **Highly Recommended**
- **Use Case**: Version control operations, commit tracking, branch management
- **Repository**: `modelcontextprotocol/servers` - git server
- **Why**: Helps with tracking changes to config files and codebase

### 3. **Brave Search MCP Server** (Optional)
- **Use Case**: Research and documentation lookup
- **Repository**: Available via npx
- **Why**: Helpful for looking up FastAPI/Python best practices, Plotly.js docs

### 4. **PostgreSQL MCP Server** (Future - if you move from JSON to DB)
- **Use Case**: Database operations if you migrate from JSON files to a database
- **Repository**: `modelcontextprotocol/servers` - postgres server
- **Why**: Not needed now, but useful if you scale beyond JSON file storage

---

## Installation Instructions

### Option 1: Using NPM/NPX (Recommended for easy updates)

MCP servers can be installed and run via `npx` without local installation:

1. **Filesystem Server**:
   ```bash
   npx -y @modelcontextprotocol/server-filesystem <allowed-directories>
   ```

2. **Git Server**:
   ```bash
   npx -y @modelcontextprotocol/server-git <repo-directories>
   ```

3. **Brave Search** (optional):
   ```bash
   npx -y @modelcontextprotocol/server-brave-search
   ```

### Option 2: Cloning Repositories (For local development)

1. **Clone the MCP servers repository**:
   ```bash
   git clone https://github.com/modelcontextprotocol/servers.git
   cd servers
   ```

2. **Install dependencies for specific servers**:
   ```bash
   # Filesystem server
   cd src/filesystem
   npm install
   
   # Git server
   cd ../git
   npm install
   ```

---

## Cursor Configuration

To configure MCP servers in Cursor, you need to edit your Cursor settings. The configuration file is typically located at:

**macOS**: `~/Library/Application Support/Cursor/User/globalStorage/rooveterinaryinc.roo-cline/settings/cline_mcp_settings.json`

Or via Cursor Settings UI:
1. Open Cursor Settings (Cmd + ,)
2. Search for "MCP" or "Model Context Protocol"
3. Add server configurations

### Example Configuration JSON:

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "/Users/ottmannik/datarec/camera_pysim"
      ]
    },
    "git": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-git",
        "/Users/ottmannik/datarec/camera_pysim"
      ]
    },
    "brave-search": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-brave-search"
      ],
      "env": {
        "BRAVE_API_KEY": "your-api-key-here"
      }
    }
  }
}
```

---

## Installing MCP Servers Now

### Prerequisites: Install Node.js

MCP servers require Node.js v18 or higher. Install it first:

**Option 1: Using Homebrew (Recommended for macOS)**
```bash
# Install Homebrew if not already installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Node.js
brew install node

# Verify installation
node --version  # Should be v18 or higher
npm --version
```

**Option 2: Using nvm (Node Version Manager)**
```bash
# Install nvm
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash

# Restart terminal or run:
source ~/.zshrc

# Install latest LTS Node.js
nvm install --lts
nvm use --lts

# Verify installation
node --version
npm --version
```

**Option 3: Download from nodejs.org**
- Visit https://nodejs.org/
- Download the LTS version for macOS
- Run the installer

### Installing MCP Servers

Once Node.js is installed, test the MCP servers:

```bash
# Test filesystem server (runs on-demand via npx, no installation needed)
npx -y @modelcontextprotocol/server-filesystem /Users/ottmannik/datarec/camera_pysim --help

# Test git server
npx -y @modelcontextprotocol/server-git /Users/ottmannik/datarec/camera_pysim --help
```

**Note**: The `-y` flag automatically accepts the package installation when using `npx`. No local installation is required - servers run on-demand.

---

## Most Useful for Your Project

Based on your ARCHITECTURE.md:

1. **Filesystem MCP** - **Critical**: 
   - Reading/writing `config/cameras.yaml`
   - Reading/writing `config/targets.yaml`
   - Managing `data/runs/*.json` files
   - File operations during refactoring

2. **Git MCP** - **Highly Useful**:
   - Tracking changes during Phase 1-6 implementation
   - Managing version control for config files
   - Commit messages and branch management

3. **Brave Search** - **Optional**:
   - Looking up FastAPI documentation
   - Plotly.js API reference
   - Python dataclasses/YAML best practices

---

## Next Steps

1. ✅ Review this guide
2. ⬜ Configure MCP servers in Cursor settings
3. ⬜ Test filesystem operations (read/write YAML files)
4. ⬜ Test git operations (status, commit, etc.)
5. ⬜ Begin Phase 1 implementation with MCP-assisted file operations

---

## References

- [Model Context Protocol Servers](https://github.com/modelcontextprotocol/servers)
- [MCP Documentation](https://modelcontextprotocol.io/)
- [Cursor MCP Setup Guide](https://docs.cursor.com/)

