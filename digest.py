#!/usr/bin/env python3
"""
artificer-digest: Analyze patterns across multiple skills.
Extracts reusable patterns, common structures, best practices.
"""

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Set, Tuple
from dataclasses import dataclass, asdict

from understand import SkillParser, SkillAnalysis


@dataclass
class Pattern:
    name: str
    type: str  # 'structure', 'naming', 'flow', 'error_handling'
    frequency: int
    examples: List[str]
    confidence: float  # 0-1


@dataclass
class PatternLibrary:
    total_skills: int
    common_structures: List[Pattern]
    naming_conventions: List[Pattern]
    tool_patterns: List[Pattern]
    error_patterns: List[Pattern]
    dependency_clusters: Dict[str, List[str]]


class PatternDigestor:
    """Digest multiple skills to extract reusable patterns."""
    
    def __init__(self):
        self.parser = SkillParser()
        
    def digest_skills(self, skill_names: List[str] = None) -> PatternLibrary:
        """Analyze skills and extract common patterns."""
        
        if skill_names:
            skills = {name: self.parser.parse_skill(name) 
                     for name in skill_names}
            skills = {k: v for k, v in skills.items() if v}
        else:
            skills = self.parser.parse_all_skills()
        
        return PatternLibrary(
            total_skills=len(skills),
            common_structures=self._extract_structures(skills),
            naming_conventions=self._extract_naming(skills),
            tool_patterns=self._extract_tool_patterns(skills),
            error_patterns=self._extract_error_patterns(skills),
            dependency_clusters=self._cluster_dependencies(skills)
        )
    
    def _extract_structures(self, skills: Dict[str, SkillAnalysis]) -> List[Pattern]:
        """Find common documentation/code structures."""
        structures = []
        
        # Common section headers
        section_counts = Counter()
        for skill in skills.values():
            # Assume description contains section hints
            headers = ['Purpose', 'Usage', 'Examples', 'API', 'Configuration']
            for header in headers:
                if header.lower() in skill.description.lower():
                    section_counts[header] += 1
        
        for section, count in section_counts.most_common(5):
            confidence = count / len(skills)
            if confidence > 0.3:  # At least 30% of skills
                structures.append(Pattern(
                    name=f"{section} Section",
                    type='structure',
                    frequency=count,
                    examples=list(skills.keys())[:3],
                    confidence=confidence
                ))
        
        return structures
    
    def _extract_naming(self, skills: Dict[str, SkillAnalysis]) -> List[Pattern]:
        """Find naming conventions."""
        naming = []
        
        # Analyze component names
        name_patterns = Counter()
        for skill in skills.values():
            for comp in skill.components:
                # Categorize naming style
                if '_' in comp.name:
                    name_patterns['snake_case'] += 1
                elif '-' in comp.name:
                    name_patterns['kebab-case'] += 1
                elif any(c.isupper() for c in comp.name[1:]):
                    name_patterns['camelCase'] += 1
                else:
                    name_patterns['flat'] += 1
        
        for style, count in name_patterns.most_common(3):
            confidence = count / sum(name_patterns.values())
            naming.append(Pattern(
                name=f"{style} naming",
                type='naming',
                frequency=count,
                examples=[],
                confidence=confidence
            ))
        
        return naming
    
    def _extract_tool_patterns(self, skills: Dict[str, SkillAnalysis]) -> List[Pattern]:
        """Find common tool implementation patterns."""
        patterns = []
        
        # Count component types
        type_counts = Counter()
        for skill in skills.values():
            for comp in skill.components:
                type_counts[comp.type] += 1
        
        for comp_type, count in type_counts.most_common(5):
            confidence = count / sum(type_counts.values())
            patterns.append(Pattern(
                name=f"{comp_type} component",
                type='flow',
                frequency=count,
                examples=[],
                confidence=confidence
            ))
        
        return patterns
    
    def _extract_error_patterns(self, skills: Dict[str, SkillAnalysis]) -> List[Pattern]:
        """Find error handling patterns."""
        # Simplified - would analyze actual code
        return [Pattern(
            name="Try-catch wrapper",
            type='error_handling',
            frequency=5,
            examples=[],
            confidence=0.5
        )]
    
    def _cluster_dependencies(self, skills: Dict[str, SkillAnalysis]) -> Dict[str, List[str]]:
        """Group skills by shared dependencies."""
        clusters = defaultdict(list)
        
        for name, skill in skills.items():
            for dep in skill.dependencies:
                clusters[dep].append(name)
        
        # Only return clusters with 2+ skills
        return {k: v for k, v in clusters.items() if len(v) >= 2}
    
    def generate_skill_template(self, library: PatternLibrary, 
                                skill_type: str = "general") -> Dict:
        """Generate a SKILL.md template based on learned patterns."""
        
        # Use most common structure
        top_structure = library.common_structures[0] if library.common_structures else None
        
        template = {
            "name": "NEW_SKILL",
            "description": "Skill description here",
            "structure": {
                "sections": [p.name for p in library.common_structures[:4]],
                "naming_style": library.naming_conventions[0].name if library.naming_conventions else "snake_case"
            },
            "components": [
                {"type": p.name, "frequency": p.frequency}
                for p in library.tool_patterns[:3]
            ],
            "template": self._render_template(library, skill_type)
        }
        
        return template
    
    def _render_template(self, library: PatternLibrary, skill_type: str) -> str:
        """Render actual SKILL.md template text."""
        sections = [p.name.replace(" Section", "") for p in library.common_structures[:4]]
        
        if not sections:
            sections = ["Purpose", "Usage", "Examples", "API"]
        
        template = f"""# {{SKILL_NAME}}

## {sections[0] if len(sections) > 0 else 'Purpose'}

{{Description of what this skill does}}

## {sections[1] if len(sections) > 1 else 'Usage'}

```bash
# Example usage
openclaw run {{skill_name}} --input "..."
```

## {sections[2] if len(sections) > 2 else 'Examples'}

### Example 1: Basic usage

```python
# Code example
result = skill_action(input_data)
```

## {sections[3] if len(sections) > 3 else 'API'}

### Actions

- `{{action_name}}`: Description

### Parameters

- `param1`: Description (type)

## Dependencies

{{List dependencies}}

## Version

- 1.0.0
"""
        return template


def main():
    """CLI for pattern digestion."""
    import sys
    
    digestor = PatternDigestor()
    
    if len(sys.argv) > 1:
        # Digest specific skills
        skill_names = sys.argv[1:]
        library = digestor.digest_skills(skill_names)
    else:
        # Digest all skills
        library = digestor.digest_skills()
    
    print(f"Digested {library.total_skills} skills\n")
    
    print("Common structures:")
    for pattern in library.common_structures:
        print(f"  - {pattern.name}: {pattern.frequency} skills ({pattern.confidence:.1%})")
    
    print("\nNaming conventions:")
    for pattern in library.naming_conventions:
        print(f"  - {pattern.name}: {pattern.frequency} occurrences")
    
    print("\nDependency clusters:")
    for dep, skills in list(library.dependency_clusters.items())[:5]:
        print(f"  - {dep}: {len(skills)} skills")
    
    # Generate template
    print("\n" + "="*50)
    print("GENERATED TEMPLATE:")
    print("="*50)
    template = digestor.generate_skill_template(library)
    print(template['template'])


if __name__ == "__main__":
    main()
