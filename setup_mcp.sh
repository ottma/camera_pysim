#!/bin/bash
# Setup script for MCP servers for Camera PySim project

set -e

PROJECT_DIR="/Users/ottmannik/datarec/camera_pysim"

echo "🔧 Camera PySim MCP Server Setup"
echo "================================="
echo ""

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed!"
    echo ""
    echo "Please install Node.js first:"
    echo "  Option 1 (Homebrew): brew install node"
    echo "  Option 2 (nvm):      nvm install --lts"
    echo "  Option 3:            Download from https://nodejs.org/"
    echo ""
    exit 1
fi

# Check Node.js version
NODE_VERSION=$(node --version | sed 's/v//' | cut -d. -f1)
if [ "$NODE_VERSION" -lt 18 ]; then
    echo "⚠️  Warning: Node.js version is below v18. MCP servers require v18 or higher."
    echo "   Current version: $(node --version)"
    echo "   Please upgrade Node.js:"
    echo "     - Homebrew: brew upgrade node"
    echo "     - nvm:      nvm install --lts && nvm use --lts"
    echo ""
fi

echo "✅ Node.js found: $(node --version)"
echo "✅ npm found: $(npm --version)"
echo ""

# Test MCP servers
echo "📦 Testing MCP servers..."
echo ""

echo "1. Testing Filesystem MCP Server..."
if npx -y @modelcontextprotocol/server-filesystem "$PROJECT_DIR" --help > /dev/null 2>&1; then
    echo "   ✅ Filesystem server is available"
else
    echo "   ⚠️  Filesystem server test failed (may still work)"
fi

echo ""
echo "2. Testing Git MCP Server..."
if npx -y @modelcontextprotocol/server-git "$PROJECT_DIR" --help > /dev/null 2>&1; then
    echo "   ✅ Git server is available"
else
    echo "   ⚠️  Git server test failed (may still work)"
fi

echo ""
echo "📝 Configuration Instructions:"
echo "=============================="
echo ""
echo "To configure these MCP servers in Cursor:"
echo ""
echo "1. Open Cursor Settings (Cmd + ,)"
echo "2. Search for 'MCP' or 'Model Context Protocol'"
echo "3. Add the following configuration:"
echo ""
cat << 'EOF'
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
    }
  }
}
EOF

echo ""
echo "✨ Setup complete! See MCP_SETUP.md for more details."
echo ""

