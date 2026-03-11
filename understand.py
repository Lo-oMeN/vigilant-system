#!/usr/bin/env python3
"""
artificer-understand: Parse and analyze existing OpenClaw skills.
Extracts structure, dependencies, capabilities from SKILL.md files.
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class SkillComponent:
    name: str
    type: str  # 'tool', 'action', 'config', 'dependency'
    description: str
    inputs: List[str]
    outputs: List[str]


@dataclass
class SkillAnalysis:
    name: str
    description: str
    version: str
    author: Optional[str]
    components: List[SkillComponent]
    dependencies: List[str]
    entry_points: List[str]
    complexity_score: float  # 0-1 based on component count


class SkillParser:
    """Parse SKILL.md and extract structured information."""
    
    def __init__(self, skills_dir: str = "/usr/lib/node_modules/openclaw/skills"):
        self.skills_dir = Path(skills_dir)
        
    def parse_skill(self, skill_name: str) -> Optional[SkillAnalysis]:
        """Parse a single skill's SKILL.md."""
        skill_path = self.skills_dir / skill_name / "SKILL.md"
        
        if not skill_path.exists():
            return None
            
        content = skill_path.read_text()
        
        return SkillAnalysis(
            name=self._extract_name(content, skill_name),
            description=self._extract_description(content),
            version=self._extract_version(content),
            author=self._extract_author(content),
            components=self._extract_components(content),
            dependencies=self._extract_dependencies(content),
            entry_points=self._extract_entry_points(content),
            complexity_score=self._calculate_complexity(content)
        )
    
    def parse_all_skills(self) -> Dict[str, SkillAnalysis]:
        """Parse all available skills."""
        results = {}
        for skill_dir in self.skills_dir.iterdir():
            if skill_dir.is_dir():
                analysis = self.parse_skill(skill_dir.name)
                if analysis:
                    results[skill_dir.name] = analysis
        return results
    
    def _extract_name(self, content: str, default: str) -> str:
        match = re.search(r'^#\s*(.+)', content, re.MULTILINE)
        return match.group(1).strip() if match else default
    
    def _extract_description(self, content: str) -> str:
        # First paragraph after header
        match = re.search(r'^#.+\n\n(.+?)(?:\n\n|\n##)', content, re.DOTALL)
        return match.group(1).strip() if match else ""
    
    def _extract_version(self, content: str) -> str:
        match = re.search(r'(?:version|Version):?\s*v?(\d+\.\d+(?:\.\d+)?)', content)
        return match.group(1) if match else "1.0.0"
    
    def _extract_author(self, content: str) -> Optional[str]:
        match = re.search(r'(?:author|Author|by|By):?\s*(.+)', content)
        return match.group(1).strip() if match else None
    
    def _extract_components(self, content: str) -> List[SkillComponent]:
        """Extract tools, actions, configs defined in skill."""
        components = []
        
        # Find tool definitions
        tool_sections = re.finditer(
            r'(?:^##?\s*(.+?)\n)?'  # Optional header
            r'```\s*(?:python|javascript|typescript)?\s*\n'
            r'(.*?)'
            r'```',
            content, re.DOTALL | re.MULTILINE
        )
        
        for match in tool_sections:
            header = match.group(1) or "unnamed"
            code = match.group(2) or ""
            
            # Detect component type from code patterns
            comp_type = self._detect_component_type(code)
            
            components.append(SkillComponent(
                name=header.strip(),
                type=comp_type,
                description=self._extract_docstring(code),
                inputs=self._extract_inputs(code),
                outputs=self._extract_outputs(code)
            ))
        
        return components
    
    def _detect_component_type(self, code: str) -> str:
        if 'def ' in code or 'function ' in code or '=>' in code:
            return 'tool'
        elif 'class ' in code or 'interface ' in code:
            return 'config'
        elif 'require(' in code or 'import ' in code:
            return 'dependency'
        return 'action'
    
    def _extract_docstring(self, code: str) -> str:
        match = re.search(r'["\']{3}(.+?)["\']{3}', code, re.DOTALL)
        return match.group(1).strip() if match else ""
    
    def _extract_inputs(self, code: str) -> List[str]:
        # Extract function parameters
        func_match = re.search(r'def \w+\((.*?)\):', code)
        if func_match:
            params = func_match.group(1)
            # Clean up type hints
            return [p.split(':')[0].strip() for p in params.split(',') if p.strip()]
        return []
    
    def _extract_outputs(self, code: str) -> List[str]:
        # Look for return statements
        returns = re.findall(r'return\s+(.+?)(?:\n|$)', code)
        return returns if returns else ["void"]
    
    def _extract_dependencies(self, content: str) -> List[str]:
        deps = []
        
        # Find import/require statements
        imports = re.findall(r'(?:import|require)\s*\(?[\'"](.+?)[\'"]', content)
        deps.extend(imports)
        
        # Find tool references
        tool_refs = re.findall(r'tool[:\s]+([\w-]+)', content, re.IGNORECASE)
        deps.extend(tool_refs)
        
        return list(set(deps))
    
    def _extract_entry_points(self, content: str) -> List[str]:
        """Find main entry points (actions/tools exposed)."""
        entries = []
        
        # Look for action definitions
        actions = re.findall(r'(?:action|Action):?\s*([\w-]+)', content)
        entries.extend(actions)
        
        # Look for exported functions
        exports = re.findall(r'export\s+(?:default\s+)?(?:function|const|class)\s+(\w+)', content)
        entries.extend(exports)
        
        return list(set(entries))
    
    def _calculate_complexity(self, content: str) -> float:
        """Calculate complexity score 0-1 based on component density."""
        lines = content.split('\n')
        code_blocks = len(re.findall(r'```', content)) // 2
        headers = len(re.findall(r'^#+ ', content, re.MULTILINE))
        
        # Normalize: more components = higher complexity
        raw_score = (code_blocks * 2 + headers) / 100
        return min(1.0, raw_score)


def main():
    """CLI interface for skill understanding."""
    import sys
    
    parser = SkillParser()
    
    if len(sys.argv) > 1:
        # Analyze specific skill
        skill_name = sys.argv[1]
        analysis = parser.parse_skill(skill_name)
        
        if analysis:
            print(json.dumps({
                'name': analysis.name,
                'description': analysis.description,
                'version': analysis.version,
                'components': len(analysis.components),
                'dependencies': analysis.dependencies,
                'complexity': analysis.complexity_score
            }, indent=2))
        else:
            print(f"Skill '{skill_name}' not found")
    else:
        # Analyze all skills
        all_skills = parser.parse_all_skills()
        
        print(f"Analyzed {len(all_skills)} skills:\n")
        
        for name, analysis in sorted(all_skills.items()):
            print(f"{name}:")
            print(f"  Components: {len(analysis.components)}")
            print(f"  Complexity: {analysis.complexity_score:.2f}")
            print(f"  Entry points: {', '.join(analysis.entry_points[:3])}")
            print()


if __name__ == "__main__":
    main()
