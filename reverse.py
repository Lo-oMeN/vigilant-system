#!/usr/bin/env python3
"""
artificer-reverse: Deconstruct working skills into primitives.
Extracts the essence - what makes a skill work, not just its code.
"""

import ast
import re
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
from dataclasses import dataclass


@dataclass
class Primitive:
    name: str
    category: str  # 'io', 'compute', 'transform', 'validate', 'orchestrate'
    inputs: List[str]
    outputs: List[str]
    complexity: int  # lines of code


@dataclass
class Deconstruction:
    skill_name: str
    primitives: List[Primitive]
    data_flow: List[Tuple[str, str]]  # (from, to)
    core_algorithm: str
    edge_cases: List[str]
    reusable_blocks: List[str]


class SkillReverser:
    """Reverse engineer skills to extract primitives."""
    
    def __init__(self):
        self.skills_dir = Path("/usr/lib/node_modules/openclaw/skills")
    
    def reverse_skill(self, skill_name: str) -> Optional[Deconstruction]:
        """Deconstruct a skill into its primitives."""
        skill_path = self.skills_dir / skill_name
        
        if not skill_path.exists():
            return None
        
        # Find implementation files
        impl_files = list(skill_path.rglob("*.py")) + \
                    list(skill_path.rglob("*.js")) + \
                    list(skill_path.rglob("*.ts"))
        
        if not impl_files:
            return None
        
        # Analyze first implementation file
        main_file = impl_files[0]
        
        if main_file.suffix == '.py':
            return self._reverse_python(skill_name, main_file)
        else:
            return self._reverse_javascript(skill_name, main_file)
    
    def _reverse_python(self, skill_name: str, file_path: Path) -> Deconstruction:
        """Reverse engineer Python implementation."""
        code = file_path.read_text()
        
        # Parse AST
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return self._fallback_reverse(skill_name, code)
        
        primitives = []
        data_flow = []
        edge_cases = []
        
        # Extract function definitions as primitives
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                prim = self._analyze_function(node)
                if prim:
                    primitives.append(prim)
            
            elif isinstance(node, ast.Try):
                edge_cases.extend(self._extract_error_handling(node))
        
        # Infer data flow from call graph
        data_flow = self._infer_data_flow(tree)
        
        # Extract core algorithm (longest/most complex function)
        core = max(primitives, key=lambda p: p.complexity) if primitives else None
        
        return Deconstruction(
            skill_name=skill_name,
            primitives=primitives,
            data_flow=data_flow,
            core_algorithm=core.name if core else "unknown",
            edge_cases=edge_cases,
            reusable_blocks=self._extract_reusable_blocks(code)
        )
    
    def _analyze_function(self, node: ast.FunctionDef) -> Optional[Primitive]:
        """Analyze a function to extract its primitive essence."""
        name = node.name
        
        # Categorize by name patterns
        category = self._categorize_function(name)
        
        # Count complexity (rough: number of AST nodes)
        complexity = len(list(ast.walk(node)))
        
        # Extract inputs
        inputs = [arg.arg for arg in node.args.args]
        
        # Extract outputs (from return statements)
        outputs = []
        for child in ast.walk(node):
            if isinstance(child, ast.Return):
                outputs.append("return_value")
        if not outputs:
            outputs = ["side_effect"]
        
        return Primitive(
            name=name,
            category=category,
            inputs=inputs,
            outputs=outputs,
            complexity=complexity
        )
    
    def _categorize_function(self, name: str) -> str:
        """Categorize function by naming patterns."""
        name_lower = name.lower()
        
        if any(word in name_lower for word in ['get', 'read', 'fetch', 'load', 'input']):
            return 'io'
        elif any(word in name_lower for word in ['calc', 'compute', 'process', 'transform']):
            return 'compute'
        elif any(word in name_lower for word in ['validate', 'check', 'verify', 'is_']):
            return 'validate'
        elif any(word in name_lower for word in ['run', 'execute', 'main', 'start']):
            return 'orchestrate'
        else:
            return 'transform'
    
    def _extract_error_handling(self, node: ast.Try) -> List[str]:
        """Extract edge cases from try-except blocks."""
        errors = []
        for handler in node.handlers:
            if isinstance(handler.type, ast.Name):
                errors.append(f"handles_{handler.type.id}")
        return errors
    
    def _infer_data_flow(self, tree: ast.AST) -> List[Tuple[str, str]]:
        """Infer data flow between functions."""
        flows = []
        
        # Find function calls within functions
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                for child in ast.walk(node):
                    if isinstance(child, ast.Call):
                        if isinstance(child.func, ast.Name):
                            flows.append((node.name, child.func.id))
        
        return flows
    
    def _extract_reusable_blocks(self, code: str) -> List[str]:
        """Extract reusable code blocks."""
        blocks = []
        
        # Find patterns that look reusable
        # 1. Configuration patterns
        config_match = re.search(r'config\s*=\s*\{[^}]+\}', code, re.DOTALL)
        if config_match:
            blocks.append("config_dict")
        
        # 2. API call patterns
        api_match = re.search(r'(requests\.|fetch\.|axios\.)[^)]+\)', code)
        if api_match:
            blocks.append("api_call_pattern")
        
        # 3. Validation patterns
        validate_match = re.search(r'if\s+not\s+[^:]+:', code)
        if validate_match:
            blocks.append("validation_check")
        
        return blocks
    
    def _reverse_javascript(self, skill_name: str, file_path: Path) -> Deconstruction:
        """Reverse engineer JavaScript/TypeScript."""
        code = file_path.read_text()
        
        # Simple pattern-based analysis for JS
        primitives = []
        
        # Find function definitions
        func_pattern = r'(?:function|const|let|var)\s+(\w+)\s*[=:]\s*(?:function|\([^)]*\)\s*=>)'
        for match in re.finditer(func_pattern, code):
            name = match.group(1)
            primitives.append(Primitive(
                name=name,
                category=self._categorize_function(name),
                inputs=["args"],
                outputs=["return"],
                complexity=1
            ))
        
        return Deconstruction(
            skill_name=skill_name,
            primitives=primitives,
            data_flow=[],
            core_algorithm=primitives[0].name if primitives else "unknown",
            edge_cases=[],
            reusable_blocks=self._extract_reusable_blocks(code)
        )
    
    def _fallback_reverse(self, skill_name: str, code: str) -> Deconstruction:
        """Fallback when AST parsing fails."""
        return Deconstruction(
            skill_name=skill_name,
            primitives=[],
            data_flow=[],
            core_algorithm="unknown",
            edge_cases=[],
            reusable_blocks=[]
        )
    
    def generate_primitive_library(self, skill_names: List[str]) -> Dict[str, List[Primitive]]:
        """Generate library of primitives from multiple skills."""
        library = {}
        
        for name in skill_names:
            decon = self.reverse_skill(name)
            if decon:
                for prim in decon.primitives:
                    if prim.category not in library:
                        library[prim.category] = []
                    library[prim.category].append(prim)
        
        return library


def main():
    """CLI for reverse engineering."""
    import sys
    
    reverser = SkillReverser()
    
    if len(sys.argv) > 1:
        skill_name = sys.argv[1]
        decon = reverser.reverse_skill(skill_name)
        
        if decon:
            print(f"Deconstructed: {decon.skill_name}\n")
            print(f"Primitives ({len(decon.primitives)}):")
            for prim in decon.primitives:
                print(f"  - {prim.name} ({prim.category}): {prim.complexity} complexity")
            
            print(f"\nCore algorithm: {decon.core_algorithm}")
            print(f"Edge cases: {decon.edge_cases}")
            print(f"Reusable blocks: {decon.reusable_blocks}")
        else:
            print(f"Could not reverse {skill_name}")
    else:
        print("Usage: reverse.py <skill_name>")


if __name__ == "__main__":
    main()
