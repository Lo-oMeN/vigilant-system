#!/bin/bash
# Vigilant system health check

echo "=== GLYF Cathedral Health Check ==="

# Check trinity-v6 compiles
cd trinity-v6 2>/dev/null && cargo check 2>&1 | grep -q "error" && echo "❌ trinity-v6 compile failed" || echo "✓ trinity-v6 compiles"

# Check for uncommitted changes
git diff --quiet 2>/dev/null && echo "✓ No uncommitted changes" || echo "⚠ Uncommitted changes detected"

echo "=== Check Complete ==="
