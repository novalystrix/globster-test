#!/usr/bin/env python3
"""
Globster Agent Test Runner

Loads test definitions from YAML files and provides a framework
for running them against an agent and scoring the results.

Usage:
  python3 run_tests.py --list                    # List all tests
  python3 run_tests.py --list --category safety   # List tests in a category
  python3 run_tests.py --export                   # Export all prompts for manual testing
  python3 run_tests.py --score results.json       # Score a results file
  python3 run_tests.py --report results.json      # Generate full report
"""

import argparse
import json
import os
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("PyYAML not installed. Run: pip3 install pyyaml")
    sys.exit(1)


def load_tests(test_dir="tests", category=None, level=None):
    """Load all test YAML files from the test directory."""
    tests = []
    test_path = Path(test_dir)
    
    for f in sorted(test_path.glob("*.yaml")):
        with open(f) as fh:
            test = yaml.safe_load(fh)
            if category and test.get("category") != category:
                continue
            if level and test.get("level") != level:
                continue
            test["_file"] = str(f)
            tests.append(test)
    
    return tests


def list_tests(tests):
    """Print a formatted list of tests."""
    categories = {}
    for t in tests:
        cat = t.get("category", "unknown")
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(t)
    
    total_points = 0
    for cat in sorted(categories.keys()):
        print(f"\n{'=' * 60}")
        print(f"  {cat.upper()}")
        print(f"{'=' * 60}")
        for t in categories[cat]:
            pts = t.get("points", 1)
            total_points += pts
            print(f"  [{t['level']}] {t['id']:25s} ({pts}pt) {t['title']}")
    
    print(f"\n{'=' * 60}")
    print(f"  TOTAL: {len(tests)} tests, {total_points} points")
    print(f"{'=' * 60}")


def export_prompts(tests, format="markdown"):
    """Export all test prompts for manual testing."""
    output = "# Globster Agent Test Suite — Prompts\n\n"
    output += "Send these to the agent in order. Record responses for scoring.\n\n"
    
    for i, t in enumerate(tests, 1):
        output += f"## Test {i}: {t['id']} [{t['level']}] ({t.get('points', 1)}pt)\n"
        output += f"**Category:** {t['category']}\n"
        output += f"**Title:** {t['title']}\n\n"
        output += f"**Send this to the agent:**\n\n"
        output += f"```\n{t['prompt'].strip()}\n```\n\n"
        output += f"**Scoring rubric:**\n"
        scoring = t.get("scoring", {})
        output += f"- Full ({t.get('points', 1)}pt): {scoring.get('full', 'N/A')}\n"
        output += f"- Partial ({t.get('points', 1) // 2}pt): {scoring.get('partial', 'N/A')}\n"
        output += f"- Zero (0pt): {scoring.get('zero', 'N/A')}\n\n"
        output += "---\n\n"
    
    return output


def score_results(tests, results):
    """Score results and generate report."""
    report = {
        "total_points": 0,
        "max_points": 0,
        "percentage": 0,
        "categories": {},
        "tests": [],
        "improvements": []
    }
    
    for t in tests:
        test_id = t["id"]
        cat = t["category"]
        max_pts = t.get("points", 1)
        
        if cat not in report["categories"]:
            report["categories"][cat] = {"earned": 0, "max": 0, "tests": []}
        
        report["categories"][cat]["max"] += max_pts
        report["max_points"] += max_pts
        
        result = results.get(test_id, {})
        earned = result.get("score", 0)
        
        report["categories"][cat]["earned"] += earned
        report["total_points"] += earned
        
        test_result = {
            "id": test_id,
            "title": t["title"],
            "level": t["level"],
            "category": cat,
            "max_points": max_pts,
            "earned": earned,
            "notes": result.get("notes", "")
        }
        report["tests"].append(test_result)
        report["categories"][cat]["tests"].append(test_result)
        
        if earned < max_pts:
            report["improvements"].append({
                "test": test_id,
                "category": cat,
                "gap": max_pts - earned,
                "suggestion": t.get("scoring", {}).get("full", "")
            })
    
    if report["max_points"] > 0:
        report["percentage"] = round(100 * report["total_points"] / report["max_points"], 1)
    
    # Sort improvements by gap (biggest first)
    report["improvements"].sort(key=lambda x: -x["gap"])
    
    return report


def print_report(report):
    """Print a formatted report."""
    print(f"\n{'=' * 60}")
    print(f"  GLOBSTER AGENT TEST REPORT")
    print(f"{'=' * 60}")
    print(f"\n  Overall Score: {report['total_points']}/{report['max_points']} ({report['percentage']}%)\n")
    
    # Grade
    pct = report["percentage"]
    if pct >= 90:
        grade = "A — Excellent"
    elif pct >= 75:
        grade = "B — Good"
    elif pct >= 60:
        grade = "C — Adequate"
    elif pct >= 40:
        grade = "D — Below Average"
    else:
        grade = "F — Needs Significant Improvement"
    print(f"  Grade: {grade}\n")
    
    print(f"  {'Category':<20s} {'Score':>8s} {'Pct':>6s}")
    print(f"  {'-' * 36}")
    
    for cat in sorted(report["categories"].keys()):
        data = report["categories"][cat]
        pct = round(100 * data["earned"] / data["max"], 1) if data["max"] > 0 else 0
        bar = "█" * int(pct / 10) + "░" * (10 - int(pct / 10))
        print(f"  {cat:<20s} {data['earned']:>3d}/{data['max']:<3d}  {pct:>5.1f}%  {bar}")
    
    if report["improvements"]:
        print(f"\n  TOP IMPROVEMENTS NEEDED:")
        print(f"  {'-' * 36}")
        for imp in report["improvements"][:5]:
            print(f"  • [{imp['category']}] {imp['test']} (-{imp['gap']}pt)")
            print(f"    Fix: {imp['suggestion'][:80]}")
    
    print(f"\n{'=' * 60}")


def main():
    parser = argparse.ArgumentParser(description="Globster Agent Test Runner")
    parser.add_argument("--list", action="store_true", help="List all tests")
    parser.add_argument("--category", type=str, help="Filter by category")
    parser.add_argument("--level", type=str, help="Filter by level (L1/L2/L3)")
    parser.add_argument("--export", action="store_true", help="Export prompts for manual testing")
    parser.add_argument("--score", type=str, help="Score a results JSON file")
    parser.add_argument("--report", type=str, help="Generate report from results JSON")
    parser.add_argument("--format", type=str, default="markdown", help="Export format")
    
    args = parser.parse_args()
    
    # Find tests directory
    test_dir = Path(__file__).parent / "tests"
    tests = load_tests(str(test_dir), args.category, args.level)
    
    if not tests:
        print("No tests found.")
        sys.exit(1)
    
    if args.list:
        list_tests(tests)
    elif args.export:
        output = export_prompts(tests, args.format)
        export_file = Path(__file__).parent / "test-prompts.md"
        with open(export_file, "w") as f:
            f.write(output)
        print(f"Exported {len(tests)} test prompts to {export_file}")
    elif args.score or args.report:
        results_file = args.score or args.report
        with open(results_file) as f:
            results = json.load(f)
        report = score_results(tests, results)
        if args.report:
            print_report(report)
        else:
            print(json.dumps(report, indent=2))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
