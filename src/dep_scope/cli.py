"""
CLI interface for dep-scope.
"""

import argparse
import os
import sys
from pathlib import Path

from . import __version__
from .engine import AnalysisEngine
from .tree import format_tree_ascii, export_dot
from .exporter import export_json_report
from .sarif import write_sarif
from .models import Severity, HealthGrade


# ANSI color codes (fallback when rich is not available)
class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"
    BG_MAGENTA = "\033[45m"


GRADE_COLORS = {
    HealthGrade.EXCELLENT: Colors.GREEN,
    HealthGrade.GOOD: Colors.CYAN,
    HealthGrade.FAIR: Colors.YELLOW,
    HealthGrade.POOR: Colors.MAGENTA,
    HealthGrade.CRITICAL: Colors.RED,
}

SEVERITY_ICONS = {
    Severity.CRITICAL: "🔴",
    Severity.HIGH: "🟠",
    Severity.MEDIUM: "🟡",
    Severity.LOW: "🔵",
    Severity.INFO: "⚪",
}

SEVERITY_COLORS = {
    Severity.CRITICAL: Colors.RED,
    Severity.HIGH: Colors.YELLOW,
    Severity.MEDIUM: Colors.MAGENTA,
    Severity.LOW: Colors.CYAN,
    Severity.INFO: Colors.DIM,
}


class _NoColors:
    """Fallback when colors are not supported."""
    def __getattr__(self, name):
        return ""


def _supports_color() -> bool:
    """Check if terminal supports color."""
    if os.environ.get("NO_COLOR"):
        return False
    if not hasattr(sys.stdout, "isatty"):
        return False
    if os.environ.get("TERM") == "dumb":
        return False
    return sys.stdout.isatty()


def _c():
    """Get color class based on terminal support."""
    return Colors if _supports_color() else _NoColors()


def _print_banner():
    """Print the dep-scope banner."""
    c = _c()
    print(f"""
{c.CYAN}{c.BOLD}🔍 dep-scope{c.RESET} {c.DIM}v{__version__}{c.RESET}
{c.DIM}Lightweight Python Dependency Health Diagnosis Engine{c.RESET}
{c.DIM}轻量级Python依赖健康度诊断引擎{c.RESET}
""")


def _print_summary(report):
    """Print project summary."""
    c = _c()

    # Overall health
    avg = report.average_health_score
    grade = HealthGrade.EXCELLENT
    if avg >= 90:
        grade = HealthGrade.EXCELLENT
    elif avg >= 75:
        grade = HealthGrade.GOOD
    elif avg >= 60:
        grade = HealthGrade.FAIR
    elif avg >= 40:
        grade = HealthGrade.POOR
    else:
        grade = HealthGrade.CRITICAL

    grade_color = GRADE_COLORS.get(grade, c.WHITE)

    print(f"{c.BOLD}📊 Project Health Summary{c.RESET}")
    print(f"  📁 Directory:        {report.directory}")
    print(f"  📦 Total Deps:       {report.total_dependencies} ({report.direct_dependencies} direct)")
    print(f"  🏥 Avg Health Score: {c.BOLD}{grade_color}{avg:.1f}/100{c.RESET} ({grade_color}{grade.value}{c.RESET})")

    # Issue counts
    issue_parts = []
    if report.critical_issues > 0:
        issue_parts.append(f"{c.RED}{c.BOLD}{report.critical_issues} critical{c.RESET}")
    if report.high_issues > 0:
        issue_parts.append(f"{c.YELLOW}{report.high_issues} high{c.RESET}")
    if report.total_issues > 0:
        issue_parts.append(f"{report.total_issues} total")

    if issue_parts:
        print(f"  ⚠️  Issues:           {' | '.join(issue_parts)}")
    else:
        print(f"  ✅ Issues:           {c.GREEN}No issues found{c.RESET}")

    print()


def _print_dependency_table(report, verbose=False):
    """Print dependency health table."""
    c = _c()

    print(f"{c.BOLD}📦 Dependency Health Report{c.RESET}")
    print()

    # Sort by health score (ascending = worst first)
    sorted_reports = sorted(report.dependency_reports, key=lambda r: r.health_score.total)

    for dr in sorted_reports:
        dep = dr.dependency
        score = dr.health_score
        grade_color = GRADE_COLORS.get(score.grade, c.WHITE)

        # Grade badge
        grade_str = f"{grade_color}{c.BOLD}[{score.grade.value}]{c.RESET}"

        # Score bar
        bar_len = 20
        filled = int(score.total / 100 * bar_len)
        bar = "█" * filled + "░" * (bar_len - filled)
        bar_color = grade_color

        # Version info
        version = dep.pinned_version or dep.version_spec or "*"
        if dr.metadata and dr.metadata.version:
            version = f"{version} (latest: {dr.metadata.version})"

        # License
        lic = "N/A"
        if dr.metadata:
            lic = dr.metadata.license.spdx_id

        print(f"  {grade_str} {c.BOLD}{dep.name}{c.RESET} {c.DIM}{version}{c.RESET}")
        print(f"       {bar_color}{bar}{c.RESET} {score.total:.0f}/100")
        print(f"       📜 License: {lic}")

        # Vulnerabilities
        if dr.vulnerabilities:
            vuln_strs = [f"{v.id}" for v in dr.vulnerabilities[:3]]
            print(f"       {c.RED}🛡️  Vulns:   {', '.join(vuln_strs)}{c.RESET}")

        # Issues (in verbose mode)
        if verbose and dr.issues:
            for issue in dr.issues:
                icon = SEVERITY_ICONS.get(issue.severity, "⚪")
                sev_color = SEVERITY_COLORS.get(issue.severity, "")
                print(f"       {icon} {sev_color}{issue.code}: {issue.message}{c.RESET}")

        print()


def _print_license_summary(report):
    """Print license summary."""
    c = _c()

    if not report.license_summary:
        return

    print(f"{c.BOLD}📜 License Summary{c.RESET}")
    for lic_id, count in sorted(report.license_summary.items(), key=lambda x: -x[1]):
        print(f"  {lic_id}: {count} package(s)")
    print()


def _print_issues_summary(report):
    """Print all issues grouped by severity."""
    c = _c()

    all_issues = []
    for dr in report.dependency_reports:
        for issue in dr.issues:
            all_issues.append((dr.dependency.name, issue))

    if not all_issues:
        return

    # Sort by severity
    severity_order = {
        Severity.CRITICAL: 0,
        Severity.HIGH: 1,
        Severity.MEDIUM: 2,
        Severity.LOW: 3,
        Severity.INFO: 4,
    }
    all_issues.sort(key=lambda x: severity_order.get(x[1].severity, 5))

    print(f"{c.BOLD}⚠️  Issues Detail{c.RESET}")
    print()

    for dep_name, issue in all_issues:
        icon = SEVERITY_ICONS.get(issue.severity, "⚪")
        sev_color = SEVERITY_COLORS.get(issue.severity, "")
        print(f"  {icon} {c.BOLD}{sev_color}[{issue.severity.value.upper()}]{c.RESET} {c.DIM}{dep_name}{c.RESET}: {issue.message}")
        if issue.suggestion:
            print(f"       💡 {issue.suggestion}")
        print()


def _progress_callback(current, total, name):
    """Simple progress indicator."""
    pct = current / total * 100
    bar_len = 30
    filled = int(pct / 100 * bar_len)
    bar = "█" * filled + "░" * (bar_len - filled)
    sys.stdout.write(f"\r  🔄 Scanning [{bar}] {pct:.0f}% ({current}/{total}) {name}")
    sys.stdout.flush()
    if current == total:
        print()


def create_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="dep-scope",
        description="🔍 dep-scope - Lightweight Python Dependency Health Diagnosis CLI Engine",
        epilog="Examples:\n"
               "  dep-scope scan .                    # Scan current directory\n"
               "  dep-scope scan ./myproject -v       # Scan with verbose output\n"
               "  dep-scope scan . --no-vuln          # Skip vulnerability check\n"
               "  dep-scope scan . --offline          # Offline mode (local only)\n"
               "  dep-scope scan . --export json      # Export as JSON\n"
               "  dep-scope scan . --export sarif     # Export as SARIF\n"
               "  dep-scope tree .                    # Show dependency tree\n",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"dep-scope {__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # scan command
    scan_parser = subparsers.add_parser(
        "scan",
        help="Scan project dependencies for health issues",
    )
    scan_parser.add_argument(
        "directory",
        nargs="?",
        default=".",
        help="Project directory to scan (default: current directory)",
    )
    scan_parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Show detailed output including all issues",
    )
    scan_parser.add_argument(
        "--no-vuln",
        action="store_true",
        help="Skip vulnerability checking",
    )
    scan_parser.add_argument(
        "--no-tree",
        action="store_true",
        help="Skip dependency tree resolution",
    )
    scan_parser.add_argument(
        "--offline",
        action="store_true",
        help="Offline mode - only parse local files, no network requests",
    )
    scan_parser.add_argument(
        "--max-depth",
        type=int,
        default=3,
        help="Maximum dependency tree depth (default: 3)",
    )
    scan_parser.add_argument(
        "--export",
        choices=["json", "sarif"],
        help="Export report in specified format",
    )
    scan_parser.add_argument(
        "-o", "--output",
        help="Output file path for exported report",
    )
    scan_parser.add_argument(
        "--min-score",
        type=float,
        default=0,
        help="Only show dependencies with health score below this threshold",
    )
    scan_parser.add_argument(
        "--severity",
        choices=["critical", "high", "medium", "low", "info"],
        help="Only show issues at or above this severity level",
    )

    # tree command
    tree_parser = subparsers.add_parser(
        "tree",
        help="Show dependency tree",
    )
    tree_parser.add_argument(
        "directory",
        nargs="?",
        default=".",
        help="Project directory (default: current directory)",
    )
    tree_parser.add_argument(
        "--max-depth",
        type=int,
        default=3,
        help="Maximum tree depth (default: 3)",
    )
    tree_parser.add_argument(
        "--format",
        choices=["ascii", "dot"],
        default="ascii",
        help="Output format (default: ascii)",
    )
    tree_parser.add_argument(
        "-o", "--output",
        help="Output file path (for dot format)",
    )

    # check command (quick check - exit code based on issues)
    check_parser = subparsers.add_parser(
        "check",
        help="Quick health check (exit 1 if critical/high issues found)",
    )
    check_parser.add_argument(
        "directory",
        nargs="?",
        default=".",
        help="Project directory (default: current directory)",
    )
    check_parser.add_argument(
        "--offline",
        action="store_true",
        help="Offline mode",
    )

    return parser


def main():
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    if args.command == "scan":
        return _cmd_scan(args)
    elif args.command == "tree":
        return _cmd_tree(args)
    elif args.command == "check":
        return _cmd_check(args)
    else:
        parser.print_help()
        return 0


def _cmd_scan(args):
    """Handle scan command."""
    _print_banner()

    directory = os.path.abspath(args.directory)
    if not os.path.isdir(directory):
        print(f"❌ Error: Directory '{directory}' does not exist.")
        return 1

    engine = AnalysisEngine(
        check_vulnerabilities=not args.no_vuln,
        resolve_tree=not args.no_tree,
        max_tree_depth=args.max_depth,
        offline_mode=args.offline,
    )

    print(f"🔍 Scanning dependencies in: {directory}")
    print()

    report = engine.analyze(directory, on_progress=_progress_callback)

    print()

    # Filter by min score if specified
    if args.min_score > 0:
        report.dependency_reports = [
            dr for dr in report.dependency_reports
            if dr.health_score.total < args.min_score
        ]

    _print_summary(report)
    _print_dependency_table(report, verbose=args.verbose)
    _print_license_summary(report)

    if args.verbose:
        _print_issues_summary(report)

    # Export
    if args.export == "json":
        output = args.output or "dep-scope-report.json"
        export_json_report(report, output)
        print(f"📄 JSON report saved to: {output}")
    elif args.export == "sarif":
        output = args.output or "dep-scope-report.sarif"
        write_sarif(report, output)
        print(f"📄 SARIF report saved to: {output}")

    # Exit code based on critical issues
    if report.critical_issues > 0:
        return 1
    return 0


def _cmd_tree(args):
    """Handle tree command."""
    _print_banner()

    directory = os.path.abspath(args.directory)
    if not os.path.isdir(directory):
        print(f"❌ Error: Directory '{directory}' does not exist.")
        return 1

    from .parsers import auto_detect_and_parse
    dep_files = auto_detect_and_parse(directory)

    if not dep_files:
        print("❌ No dependency files found in the directory.")
        return 1

    all_deps = []
    for df in dep_files:
        all_deps.extend(df.dependencies)

    # Deduplicate
    seen = set()
    unique_deps = []
    for dep in all_deps:
        if dep.normalized_name not in seen:
            seen.add(dep.normalized_name)
            unique_deps.append(dep)

    print(f"🌳 Building dependency tree (max depth: {args.max_depth})...")
    print()

    tree = build_dependency_tree(unique_deps, max_depth=args.max_depth)

    if args.format == "ascii":
        output = format_tree_ascii(tree, unique_deps)
        print(output)
    elif args.format == "dot":
        output = export_dot(tree)
        out_path = args.output or "dependency-tree.dot"
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"📄 DOT file saved to: {out_path}")

    # Show conflicts
    conflicts = detect_conflicts(tree)
    if conflicts:
        print()
        print("⚠️  Conflicts detected:")
        for conflict in conflicts:
            print(f"  • {conflict['message']}")

    return 0


def _cmd_check(args):
    """Handle check command (CI-friendly)."""
    directory = os.path.abspath(args.directory)
    if not os.path.isdir(directory):
        print(f"ERROR: Directory '{directory}' does not exist.", file=sys.stderr)
        return 1

    engine = AnalysisEngine(
        check_vulnerabilities=True,
        resolve_tree=False,
        offline_mode=args.offline,
    )

    report = engine.analyze(directory)

    # Print minimal output
    if report.critical_issues > 0:
        print(f"FAIL: {report.critical_issues} critical, {report.high_issues} high issues found.")
        return 1
    elif report.high_issues > 0:
        print(f"WARN: {report.high_issues} high issues found.")
        return 0
    else:
        print(f"PASS: No critical or high issues. Avg health: {report.average_health_score:.1f}")
        return 0


if __name__ == "__main__":
    sys.exit(main())
