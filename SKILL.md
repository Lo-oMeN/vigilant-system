# Artificer

Meta-skill for autonomous skill development. Understands, digests, reverse-engineers, and forges new OpenClaw skills.

## Purpose

The Artificer enables self-extending capability by:
1. **Understanding** existing skills (parsing structure)
2. **Digesting** patterns across skills (extracting commonalities)
3. **Reverse-engineering** working skills (deconstructing to primitives)
4. **Forging** new skills (assembling from learned patterns)

## Usage

### Understand a skill

```bash
python artificer/understand.py github
```

Output: JSON analysis of skill structure, components, dependencies

### Digest patterns

```bash
python artificer/digest.py github notion summarize
# or all skills
python artificer/digest.py
```

Output: Pattern library with common structures, naming conventions, templates

### Reverse engineer

```bash
python artificer/reverse.py github
```

Output: Deconstruction into primitives, data flow, core algorithm

### Forge new skill

```bash
python artificer/forge.py my-skill "Does something useful" automation
```

Output: Complete skill package (SKILL.md, implementation.py, tests.py)

## Sub-skills

### understand

Parses SKILL.md files to extract:
- Component definitions
- Dependencies
- Entry points
- Complexity metrics

### digest

Analyzes multiple skills to find:
- Common documentation structures
- Naming conventions
- Tool patterns
- Dependency clusters

### reverse

Deconstructs implementations to extract:
- Primitives (io, compute, transform, validate, orchestrate)
- Data flow between components
- Edge cases and error handling
- Reusable code blocks

### forge

Generates new skills:
- SKILL.md from templates
- Implementation from primitives
- Test scaffolding
- Metadata

## API

### Python Interface

```python
from artificer import SkillForge, SkillSpecification

spec = SkillSpecification(
    name="my-skill",
    description="Does something useful",
    purpose="Automate X task",
    required_primitives=["fetch", "parse", "transform"],
    target_complexity="medium",
    category="automation"
)

forge = SkillForge()
skill_files = forge.forge_skill(spec)
forge.write_skill(skill_files)
```

## Architecture

```
artificer/
├── understand.py    # SkillParser - parse existing skills
├── digest.py        # PatternDigestor - extract patterns
├── reverse.py       # SkillReverser - deconstruct to primitives
├── forge.py         # SkillForge - generate new skills
└── SKILL.md         # This file
```

Data flow:
```
Existing Skills → understand → SkillAnalysis
                       ↓
              digest → PatternLibrary
                       ↓
              reverse → Deconstruction
                       ↓
              forge → New Skill
```

## Dependencies

- Python 3.8+
- Standard library only (ast, re, json, pathlib)
- No external dependencies

## Security

- Writes only to `~/.openclaw/skills/custom/`
- Never modifies system skills
- Human review required before installation
- All generation logged

## Examples

### Example 1: Clone a skill pattern

```python
from artificer import SkillParser, SkillForge

# Understand existing skill
parser = SkillParser()
analysis = parser.parse_skill("summarize")

# Use pattern to create variation
spec = SkillSpecification(
    name="video-summarize",
    description="Summarize video content",
    purpose="Extract key points from videos",
    required_primitives=["fetch", "transcribe", "summarize"],
    target_complexity="high",
    category="research"
)

forge = SkillForge()
skill = forge.forge_skill(spec)
forge.write_skill(skill)
```

### Example 2: Analyze skill ecosystem

```python
from artificer import PatternDigestor

digestor = PatternDigestor()
library = digestor.digest_skills()

# Find most common patterns
for pattern in library.common_structures:
    print(f"{pattern.name}: {pattern.confidence:.1%} of skills")
```

## Version

- 1.0.0 - Initial Artificer release

## Author

Generated for Looman-Geobetica project
