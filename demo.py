#!/usr/bin/env python3
"""
Demo: Artificer meta-skill in action.
"""

import sys
sys.path.insert(0, '/root/.openclaw/workspace/artificer')

from understand import SkillParser
from digest import PatternDigestor
from reverse import SkillReverser
from forge import SkillForge, SkillSpecification


def demo_understand():
    """Demo: Understand existing skills."""
    print("="*60)
    print("DEMO 1: UNDERSTAND")
    print("="*60)
    
    parser = SkillParser()
    
    # Parse a skill
    analysis = parser.parse_skill("healthcheck")
    if analysis:
        print(f"✓ Parsed: {analysis.name}")
        print(f"  Components: {len(analysis.components)}")
        print(f"  Dependencies: {analysis.dependencies}")
        print(f"  Entry points: {analysis.entry_points}")
        print(f"  Complexity: {analysis.complexity_score:.2f}")
    else:
        print("✗ Could not parse")
    
    print()


def demo_digest():
    """Demo: Digest patterns."""
    print("="*60)
    print("DEMO 2: DIGEST")
    print("="*60)
    
    digestor = PatternDigestor()
    
    # Digest specific skills
    library = digestor.digest_skills(["healthcheck", "tmux", "weather"])
    
    print(f"✓ Digested {library.total_skills} skills")
    print(f"  Common structures: {len(library.common_structures)}")
    for p in library.common_structures[:3]:
        print(f"    - {p.name}: {p.confidence:.1%}")
    
    print(f"  Dependency clusters: {len(library.dependency_clusters)}")
    
    print()


def demo_reverse():
    """Demo: Reverse engineer."""
    print("="*60)
    print("DEMO 3: REVERSE")
    print("="*60)
    
    reverser = SkillReverser()
    
    # Reverse a skill
    decon = reverser.reverse_skill("healthcheck")
    if decon:
        print(f"✓ Deconstructed: {decon.skill_name}")
        print(f"  Primitives: {len(decon.primitives)}")
        for prim in decon.primitives[:5]:
            print(f"    - {prim.name} ({prim.category})")
        print(f"  Core algorithm: {decon.core_algorithm}")
        print(f"  Edge cases: {decon.edge_cases}")
    else:
        print("✗ Could not reverse")
    
    print()


def demo_forge():
    """Demo: Forge new skill."""
    print("="*60)
    print("DEMO 4: FORGE")
    print("="*60)
    
    spec = SkillSpecification(
        name="loom-analyzer",
        description="Analyzes Looman-Geobetica system state",
        purpose="Monitor phase entropy and trigger rotation when needed",
        required_primitives=["measure", "compare", "rotate"],
        target_complexity="medium",
        category="automation"
    )
    
    forge = SkillForge()
    skill_files = forge.forge_skill(spec)
    
    print(f"✓ Generated skill: {spec.name}")
    print(f"  Files: {list(skill_files.keys())}")
    
    # Show preview
    print("\n  --- SKILL.md preview ---")
    lines = skill_files['SKILL.md'].split('\n')[:10]
    for line in lines:
        print(f"  {line}")
    print("  ...")
    
    # Write to disk
    output_path = forge.write_skill(skill_files)
    print(f"\n✓ Written to: {output_path}")
    
    print()


def main():
    """Run all demos."""
    print("\n" + "="*60)
    print("ARTIFICER META-SKILL DEMONSTRATION")
    print("="*60 + "\n")
    
    try:
        demo_understand()
        demo_digest()
        demo_reverse()
        demo_forge()
        
        print("="*60)
        print("ALL DEMOS COMPLETED")
        print("="*60)
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
