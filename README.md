# Command Execution Detector (CEDE)

Static analysis tool that scans **Rust** source code for unsafe operating-system command execution
(command injection). Written in Python; uses `tree-sitter-rust` to parse Rust so comments and doc
strings are never matched.

## Setup
    pip install -r requirements.txt        # GUI also needs Tkinter (included with python.org / macOS Python)

## Use
    python -m cede rust_fixtures/demo                         # scan a project folder or a single .rs file
    python -m cede rust_fixtures/demo/vulnerable.rs --min-severity high
    python -m cede rust_fixtures/demo --format json -o report.json
    python -m cede rust_fixtures/demo --rules my_rules.json   # custom detection rules
    python -m cede --dump-default-rules > my_rules.json   # starting point for custom rules
    python -m cede --gui                           # graphical interface (or: python -m cede.gui)

Exit status: 0 = ok, 1 = a finding at/above `--fail-on` (default high), 2 = bad input.

Severity filters affect which findings appear in CLI output, but summary counts describe the entire scan. The GUI exports the full scan report even when a severity filter is selected.

## Custom detection rules demonstration

A ready-to-use file, `custom_rules_demo.json`, is included in the project root.
It overrides only `sanitizers` with an empty list; all other detection rules
keep their defaults. This deliberately makes the scanner more conservative
about sanitizer recognition. It is a classroom demonstration, not a recommended
production ruleset.

Compare the same file before and after the rules override:

```bash
python3 -m cede rust_fixtures/demo/safe.rs --fail-on none
python3 -m cede rust_fixtures/demo/safe.rs --rules custom_rules_demo.json --fail-on none
```

The default scan reports one **Low** finding; the custom-rules scan reports
one **High** finding. In the GUI, click **Detection Rules**, choose
`custom_rules_demo.json`, and scan `rust_fixtures/demo/safe.rs` again.
Restart CEDE to return to default rules.

## Tests
    python -m pytest tests

## Final verification

From the repository root:

```bash
python3 -m pip install -e ".[dev]"
python3 -m pytest tests -q -rs
python3 -m build
python3 -m cede rust_fixtures/demo/vulnerable.rs --fail-on none
python3 -m cede --gui
```

In the GUI, scan `rust_fixtures/demo/vulnerable.rs`, select **High**, and export
a JSON report. The saved report should still contain all severities,
including Low findings. Run the **Test Dashboard** separately on
`rust_fixtures/corpus` and `rust_fixtures/projects`; expected parse-error cases appear
as **SKIP** in that dashboard.

Build output goes under `dist/`. The benchmark fixtures are packaged
with the Python distribution; `rust_fixtures/corpus/` and `rust_fixtures/projects/` are
larger development-only regression collections.

## Rust test fixtures

All Rust demonstration and regression files are under `rust_fixtures/`:
- `demo/`: vulnerable, safe, and intentionally broken Rust files for class demonstrations.
- `edge_cases/`: extra detection examples.
- `corpus/`: 151 labeled individual files and their manifest.
- `projects/`: 30 independent multi-file projects and their manifest.

These files are analyzed as source text and should not be executed.

## Layout (maps to the SDS class diagram)
| Module | SDS class(es) |
|---|---|
| `cede/file_scanner.py` | FileScanner |
| `cede/rust_parser.py` | RustParser, SyntaxTree (ParseError in models) |
| `cede/detection_rules.py` | DetectionRules |
| `cede/sink_detector.py` | SinkDetector, Sink |
| `cede/taint_analyzer.py` | TaintAnalyzer, TaintPath, SourceKind |
| `cede/severity_scorer.py` | SeverityScorer, Severity |
| `cede/scan_controller.py` | ScanController |
| `cede/models.py` | Finding, VulnerabilityReport, Severity, SourceKind, ParseError, Sink, TaintPath |
| `cede/report_exporter.py` | ReportExporter |
| `cede/cli.py` | CliApp |
| `cede/gui.py` | MainWindow |

## Known limits
- Taint tracking is order-aware for simple straight-line code. Direct helper calls and return values are tracked within files, and unambiguous same-project module calls can be linked across files. Traits, wildcard imports, reexports, and general control flow are not resolved; branches may be combined conservatively.
- External sanitizer functions are recognized by configured names; local sanitizers are only accepted when their bodies match a narrowly recognized alphanumeric-filter pattern. This is not a proof of security.
- Simple `use std::process::Command as Cmd` aliases are recognized; more complex import resolution is not supported.
- Command builders stored in local variables are tracked across simple method calls and repeated executions. Full Rust ownership, aliasing, and conditional execution semantics are not modeled.
- The analyzer is intentionally heuristic; evaluate findings and potential false negatives manually.

## Development and installation (v0.2)
- Use Python 3.11 or newer and run `python -m pip install -e ".[dev]"`.
- CLI: `cede rust_fixtures/demo`; desktop GUI: `cede-gui` (requires Tkinter).
- Benchmark: `python -m cede.benchmark` reports precision and recall on a
  small synthetic security regression corpus, not real-world accuracy.
- Build wheel and source distribution with `python -m build`.
- CI tests run on Windows, macOS, and Linux.

## Additional v0.2 analysis limits
- Conditional assignments and shadowing are handled conservatively; this is
  not a Rust control-flow graph or Rust borrow checker.
- Explicit module-qualified or imported same-project calls are resolved when
  unambiguous; macros, traits, wildcard imports, and reexports are not.
- GUI supports one scan at a time, progress and cancellation between files,
  plus source context for findings.

## Desktop builds (experimental)
- The `Build desktop applications` GitHub Actions workflow packages the Tkinter
  GUI for Linux, Windows, and macOS using PyInstaller. Build artifacts are
  attached to each workflow run under Actions, not uploaded to PyPI.
- Builds are unsigned, have not been manually tested on physical machines,
  and might display platform warnings. An installed Python wheel and local
  Tkinter environment remain the most reliable starting point.
- Create a release after validation by pushing a semantic `v*` Git tag.
  The release workflow publishes wheel and source-distribution assets.

## Large Rust regression sets

- `rust_fixtures/corpus/` contains 151 labeled single-file Rust cases: safe, High,
  Medium, Low, flow, and invalid-syntax cases.
- `rust_fixtures/projects/` contains 30 labeled multi-file projects, including
  conventional Cargo `src/` layouts and nested modules.
- Run `python -m pytest tests/test_rust_corpus.py tests/test_rust_projects.py -q`
  to test them individually, or `python -m pytest tests -q` for everything.

These fixtures are for static analysis only, not compilation or execution.
The labels are regression expectations, **not** independent security ground truth.

## GUI Test Dashboard

Open the desktop GUI with `python -m cede --gui` (or `cede-gui`),
then click **Test Dashboard**. Select the `rust_fixtures/corpus` or `rust_fixtures/projects`
folder containing a `manifest.json`, and click **Run Tests**.

The dashboard compares findings against the **expected manifest labels**.
Each Rust file in `rust_fixtures/corpus` is scanned separately. Each numbered
Rust project in `rust_fixtures/projects` is likewise scanned independently, so
other projects cannot interfere with cross-file name resolution.

- **PASS**: finding severity, or the project's full findings and counts, match.
- **FAIL**: a missing, extra or different finding; unexpected parse error;
  file error; or incorrect scanned-file count.
- **SKIP**: the manifest *expects* an invalid Rust sample and it produces
  a parse error. These are intentional, not incomplete scans.

The window shows progress, totals, a filter for failures only, individual
expected/observed outcomes and details, and a Cancel button. It leaves
the normal scan-results window untouched. All Rust samples are analyzed
as source text and never executed.

Run `python -m pytest tests/test_testing_dashboard.py -q` to test the
comparison logic. During class, have the testing team check the GUI
and dashboard manually using the Software Test Plan.

**These labels are curated regression expectations, not independent
evidence of real-world vulnerability detection accuracy.** Suite folders
are in the repository checkout and are not bundled with pip wheels.
