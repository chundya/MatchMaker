# Environment setup for this machine's Claude Code (omniroute proxy).
# Copy-paste or: source ~/pattern-math/env.sh
#
# NOTE: contains your auth token — do not commit or share this file.

export ANTHROPIC_BASE_URL=http://localhost:20128
export ANTHROPIC_AUTH_TOKEN=sk-afcbb0c5e310d53c-0e2653-85cbbdae
export ANTHROPIC_MODEL=MyCombo
export CLAUDE_CONFIG_DIR=/Users/akshay/.claude-omniroute
export ANTHROPIC_API_KEY=
export CLAUDE_EFFORT=high

# project convenience
alias patternmath="cd ~/pattern-math && .venv/bin/python run.py"
alias patternmath-serve="cd ~/pattern-math && .venv/bin/python dashboard.py --serve"
