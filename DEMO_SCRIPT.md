# DeepSeek Code Demo Recording Script

## Quick Start (30-Second GIF)

Perfect for README, Twitter, and HN post.

### Setup
```bash
# Create a clean demo directory
mkdir ~/deepseek-demo && cd ~/deepseek-demo

# Create a sample buggy file
cat > calculator.py << 'EOF'
def calculate(a, b, operation):
    if operation == "add":
        return a + b
    if operation == "subtract":
        return a - b
    if operation == "multiply":
        return a * b
    if operation == "divide":
        return a / b  # Bug: no zero division check

# Test
print(calculate(10, 0, "divide"))  # Will crash
EOF

# Clear terminal history for clean recording
clear
```

### Recording Script (30 seconds)

```bash
# 1. Show the bug (5s)
cat calculator.py
# Highlight the division by zero issue

# 2. Launch deepseek-code (3s)
deepseek-code
# Show the splash screen

# 3. Ask AI to fix it (8s)
> Fix the division by zero bug in calculator.py
# AI reads file
# AI suggests fix
# Type "y" to approve

# 4. Show the fix (5s)
> quit
cat calculator.py
# Highlight the new try/except block

# 5. Test it (4s)
python calculator.py
# Show it now handles zero gracefully

# 6. Success message (5s)
echo "✅ Bug fixed with AI for $0.001"
```

---

## Extended Demo (2-Minute Video)

### Scene 1: Introduction (15s)
```bash
# Show terminal with clear branding
clear
echo "DeepSeek Code Demo"
echo "AI coding assistant at 1/100th the cost"
echo ""
echo "Let's build a todo API with AI..."
```

### Scene 2: Project Setup (20s)
```bash
mkdir todo-api && cd todo-api
python -m venv venv
source venv/bin/activate

# Show empty directory
ls -la
```

### Scene 3: Launch & First Task (30s)
```bash
deepseek-code

> Create a FastAPI todo API with CRUD operations

# AI creates:
# - main.py with FastAPI app
# - models.py with Todo model
# - routes with GET, POST, PUT, DELETE
# Each file creation shows permission prompt, type "y"
```

### Scene 4: Add Database (25s)
```bash
> Add SQLite database support using SQLAlchemy

# AI:
# - Creates database.py
# - Updates models.py
# - Updates routes to use DB
# - Creates requirements.txt
```

### Scene 5: Add Tests (25s)
```bash
> Create pytest tests for all endpoints

# AI creates test file
# Show the test code
```

### Scene 6: Run & Verify (20s)
```bash
> quit

pip install -r requirements.txt
pytest
# Show tests passing

python -c "import main; print('✅ API ready')"
```

### Scene 7: Cost Reveal (15s)
```bash
echo "Total API cost: ~$0.02"
echo "With Claude Code: ~$2-3"
echo "Savings: 99%"
echo ""
echo "github.com/yksanjo/deepseek-code"
```

---

## Feature Showcase (GIF Collection)

### 1. Interactive REPL
```bash
deepseek-code

> What files are in this project?
> Read the main.py file
> What does this function do?
> quit
```

### 2. YOLO Mode
```bash
echo "def hello(): pass" > test.py

deepseek-code run --yolo "Add docstring and type hints to test.py"

# Shows: ⚠️  YOLO MODE ENABLED
# Auto-approves and completes instantly
cat test.py
# Shows the improved version
```

### 3. File Editing
```bash
echo "def add(x, y): return x + y" > math.py

deepseek-code

> Add error handling to math.py

# Shows:
# 🔍 Reading math.py...
# ✏️  edit_file: math.py
#    old: "def add(x, y): return x + y"
#    new: "def add(x, y):\n    try:\n        return x + y\n    except TypeError:\n        raise ValueError('Both arguments must be numbers')"
```

### 4. Code Search
```bash
# In a project with multiple files
deepseek-code

> Find all files that use the requests library
> Search for "TODO" comments in the codebase
> Find where the database connection is configured
```

### 5. Project Context (DEEPSEEK.md)
```bash
cat > DEEPSEEK.md << 'EOF'
# Project: Todo API

## Architecture
- FastAPI backend
- SQLite database
- JWT authentication

## Conventions
- Use async/await for DB operations
- Pydantic models for validation
EOF

deepseek-code

> Create authentication middleware
# AI reads DEEPSEEK.md and uses JWT convention
```

---

## Recording Tools

### macOS
```bash
# Option 1: Built-in screen recording
# Cmd+Shift+5 → Select area → Record

# Option 2: ffmpeg (command line)
ffmpeg -f avfoundation -i "1:none" -r 30 demo.mp4

# Option 3: GIF (after video)
ffmpeg -i demo.mp4 -vf "fps=30,scale=800:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer" demo.gif
```

### Linux
```bash
# ffmpeg
ffmpeg -f x11grab -i :0.0 -r 30 demo.mp4

# or peek (GUI tool)
sudo apt install peek
```

### Recommended Settings
- **Resolution:** 1280x720 or 1920x1080
- **FPS:** 30
- **Terminal:** Use a clean, readable font (Fira Code, JetBrains Mono)
- **Theme:** Dark theme (better for GIF compression)
- **Cursor:** Visible, highlight clicks if possible

---

## Terminal Aesthetics

### Recommended Setup
```bash
# Install a nice terminal theme
# iTerm2 + Dracula theme (macOS)
# Alacritty + Dracula (Linux)

# Use a nice prompt (starship)
eval "$(starship init zsh)"

# Clear before recording
clear && sleep 0.5

# Type slowly for clarity (use script or type manually)
```

### Clean Environment
```bash
# Hide sensitive info in prompt
export PS1="$ "

# Clear shell history shown in terminal
# Use a fresh terminal session

# Make sure no notifications pop up
# Enable Do Not Disturb
```

---

## Post-Processing

### Convert to Optimized GIF
```bash
# Using gifsicle (best compression)
gifsicle --optimize=3 --colors 128 -o demo-optimized.gif demo.gif

# Or ffmpeg one-liner
ffmpeg -i demo.mp4 -vf "fps=15,scale=800:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=64[p];[s1][p]paletteuse=dither=bayer" -loop 0 demo.gif

# Target: < 5MB for README, < 2MB for Twitter
```

### Add Captions/Text Overlays
```bash
# Using ffmpeg drawtext
ffmpeg -i demo.mp4 -vf "drawtext=text='DeepSeek Code':fontsize=48:fontcolor=white:x=(w-text_w)/2:y=50" demo-titled.mp4
```

---

## Demo Checklist

Before recording:
- [ ] Test all commands work
- [ ] Have API key ready (with credits)
- [ ] Clear terminal history
- [ ] Close irrelevant apps/notifications
- [ ] Set up clean directory structure
- [ ] Practice the flow once
- [ ] Prepare post-recording commands

During recording:
- [ ] Speak clearly (if narrating)
- [ ] Type deliberately
- [ ] Pause briefly between steps
- [ ] Show the cost at the end

After recording:
- [ ] Trim dead time at start/end
- [ ] Add captions if needed
- [ ] Compress GIF appropriately
- [ ] Test in README preview
- [ ] Upload to GitHub/imgur for hosting
