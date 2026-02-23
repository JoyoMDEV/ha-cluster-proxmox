#!/bin/bash
# build.sh - Build Nuxt webapp locally for deployment

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WEBAPP_DIR="${SCRIPT_DIR}/../webapp"

echo "📦 Building webapp..."

cd "$WEBAPP_DIR"

echo "→ Installing dependencies..."
pnpm install

echo "→ Building Nuxt application..."
pnpm build

echo "✅ Build complete! Output in ${WEBAPP_DIR}/.output"