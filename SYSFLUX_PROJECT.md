# SysFlux — Project specification

> Observe. Understand. Adapt.

**Status:** Planned · **First release:** 0.1.0 · **Target:** Linux (Linux Mint first)

**Development mode:** Human-controlled implementation with AI mentorship. `AGENTS.md` governs AI behaviour; this specification governs technical scope; `CODEX_START_PROMPT.md` starts the first milestone. No document authorizes autonomous implementation.

## 1. Vision and purpose

SysFlux is a lightweight, Linux-first network diagnostics toolkit that will evolve into an adaptive network monitoring and intelligent troubleshooting system. It is both a practical open-source portfolio project and a practical way to apply the developer’s existing networking knowledge to Python systems programming, testing and experimental evaluation.

Existing tools such as iproute2, ping, MTR, Wireshark and network monitoring platforms already solve many individual diagnostic problems. The initial release is deliberately a learning-oriented foundation, not a claim of novelty. The eventual differentiator is an extensible, local-first adaptive probing engine with transparent decisions and reproducible comparisons against fixed-rate monitoring. Adaptive monitoring itself is established; any claimed improvement must be measured.

### Identity

- Repository: `sanjaykirupaharan/sysflux` (proposed path, not created here).
- Distribution and import name: `sysflux` (PyPI availability not conclusively verified).
- Executable: `sysflux`.
- License: MIT, subject to owner approval.
- Audience: Linux users, networking students and developers investigating connectivity problems.
- Description: A Linux-first network diagnostics toolkit evolving towards adaptive network monitoring and intelligent troubleshooting.

## 2. Release scope

| Release | Scope | Exit criterion |
|---|---|---|
| 0.1.0 | Help, interface discovery, routing table, IPv4 subnet calculator | Commands work locally; tests and documentation pass |
| 0.2.0 | Ping, DNS, traceroute, TCP connectivity | Bounded probes, clear failure states and tests |
| 0.3.0 | Live telemetry and local history | Timestamped samples, reliable rate calculation and retention |
| 0.4.0 | Anomaly detection, diagnosis, incident timeline | Explainable alerts validated against controlled faults |
| 0.5.0 | Adaptive intervals and probe selection | Bounded scheduling, baseline comparison and decision logs |
| 0.6.0 | Experiment harness and benchmarking | Reproducible scenarios and published measurements |
| 1.0.0 | Stable adaptive monitoring toolkit | Documented interfaces, robust tests, measured trade-offs and release artifacts |

These are proposed milestones, not deadlines. Later releases can change based on findings. No dashboard, database, packet capture, background daemon, ML model, cloud service or adaptive engine in 0.1.0.

## 3. v0.1.0 functional requirements

All example output below is illustrative, not measured on the user's computer. Four initial entry points are help plus three functional commands. `--version` is a small packaging convenience.

### FR-01 — CLI and help

By the end of v0.1.0, `sysflux --help` lists `info`, `routes`, `subnet`, and global options. `sysflux --version` prints the installed package version. No arguments show help. Invalid usage returns a nonzero exit code and a useful message. Do not print a large banner on every command.

### FR-02 — Interface discovery

`sysflux info` lists interfaces, administrative/operational information available from psutil, IPv4/IPv6 addresses, MAC address when available, MTU and status. Preserve multiple addresses; include loopback and inactive interfaces. Do not infer internet connectivity from an UP flag. Missing values are represented as unavailable, not zero. IPv6 scope identifiers must be preserved where returned. Collect using `psutil.net_if_addrs()` and `psutil.net_if_stats()`; join by interface name, including interfaces present in only one result.

```text
$ sysflux info
INTERFACE  STATUS  IPv4           MTU
lo         UP      127.0.0.1      65536
wlp2s0     UP      192.168.1.105  1500
```

The actual display must also expose IPv6 and MAC data, for example through additional columns or per-interface rows.

### FR-03 — Routing table

`sysflux routes` reads the Linux main IPv4 routing table via `ip -j -4 route show table main`. Use `subprocess.run` with an argument list, timeout, captured output and no shell. Parse JSON rather than human-readable output. Show destination, gateway, interface and metric when present. Preserve default routes, on-link routes and multiple next hops where provided; do not invent a gateway or metric. Document that policy routing, other tables and IPv6 routing are outside this initial command's scope. Missing iproute2, invalid JSON, timeouts and command failures produce actionable errors. Empty valid tables are not errors.

```text
$ sysflux routes
DESTINATION      GATEWAY      INTERFACE  METRIC
default          192.168.1.1  wlp2s0     600
192.168.1.0/24   -            wlp2s0     -
```

### FR-04 — IPv4 subnet calculator

`sysflux subnet 192.168.1.10/26` normalizes host bits using `ipaddress.ip_network(value, strict=False)` after validating explicit IPv4 CIDR notation. Report network, mask, prefix, broadcast, total addresses, usable host count, first and last usable address. For /0 through /30 use total minus two; /31 has two usable endpoints under RFC 3021; /32 has one address. Label the /31 broadcast field as not applicable for point-to-point use; /32 has no directed broadcast. Avoid enumerating all hosts (especially /0). Reject invalid addresses, missing prefixes and IPv6 with a helpful message. IPv6 subnet support is deferred.

```text
$ sysflux subnet 192.168.1.10/26
Network: 192.168.1.0/26
Mask: 255.255.255.192
Broadcast: 192.168.1.63
Total: 64
Usable: 62
First: 192.168.1.1
Last: 192.168.1.62
```

## 4. Non-functional requirements

- Read-only operations; no root privileges required for initial commands. Never change routes, interfaces, DNS or firewall settings.
- Local-first: no external network requests, telemetry uploads or credentials in v0.1.0.
- Predictable stdout for results, stderr for errors, exit 0 for success, nonzero for failures (usage errors may use 2).
- Python 3.10+ proposed; test supported versions in CI. Use type hints and small functions.
- Accessible terminal output: do not rely on color alone; respect non-interactive terminals and NO_COLOR.
- No shell interpolation; bounded subprocess execution; no secrets or real private client data in fixtures or screenshots.
- Prefer structured results independent of terminal rendering. No unnecessary abstraction or speculative plugin framework.

## 5. Technology choices

| Component | Technology | Reason |
|---|---|---|
| CLI | Typer | Typed command definitions and help |
| Presentation | Rich | Readable terminal tables |
| Interface collection | psutil | OS interface data |
| Routing | iproute2 + subprocess + json | Structured Linux routing output |
| Subnetting | ipaddress | Standard library, correct address arithmetic |
| Packaging | pyproject.toml, setuptools | Installable src-layout package |
| Tests | pytest, Typer CliRunner | Deterministic unit and CLI tests |
| Quality | Ruff | Lightweight lint and formatting |
| CI | GitHub Actions on Ubuntu | Repeatable Linux checks |

Python version, build backend and Ruff are proposed implementation defaults. Keep dependencies limited to those needed. No external services required.

## 6. Architecture

```mermaid
flowchart TD
    U[Terminal user] --> C[Typer CLI]
    C --> I[Interface collector]
    C --> R[Route collector]
    C --> S[Subnet calculator]
    I --> P[psutil]
    R --> L[iproute2 JSON]
    S --> A[ipaddress]
    I --> D[Structured results]
    R --> D
    S --> D
    D --> F[Rich presentation]
    F --> U
    D -. future .-> M[Monitoring and adaptive scheduler]
```

CLI orchestrates collection and presentation; collectors return typed data and never print. Pure subnet logic is independent of the operating system. Use dataclasses or similarly simple typed records as needed. Wrap expected collection failures in clear domain errors; CLI translates them to messages and exit codes. Do not catch all exceptions indiscriminately. Inject or mock OS boundaries in tests. Future scheduling should reuse collectors rather than parse terminal output.

### Target layout for 0.1.0

```text
sysflux/
├── AGENTS.md
├── SYSFLUX_PROJECT.md
├── CODEX_START_PROMPT.md
├── README.md
├── LICENSE                 # only after license approval
├── .gitignore
├── pyproject.toml
├── src/sysflux/
│   ├── __init__.py
│   ├── cli.py
│   ├── interfaces.py
│   ├── routes.py
│   └── subnet.py
├── tests/
│   ├── test_cli.py
│   ├── test_interfaces.py
│   ├── test_routes.py
│   └── test_subnet.py
├── docs/
│   ├── architecture.md
│   ├── roadmap.md
│   └── learning-notes.md
└── .github/workflows/ci.yml
```

Create modules when implementing them, not empty placeholders. Use package metadata as the version source. Console entry point: `sysflux = sysflux.cli:app` (or a small main wrapper).

## 7. Development workflow and milestones

### Human-controlled, AI-assisted development

The developer is responsible for creating and replacing files (copying and pasting AI-provided code is encouraged), running all commands, installing dependencies, testing, debugging with guidance and managing Git. The AI is a mentor, code provider and reviewer. It may inspect relevant workspace files in read-only mode through non-mutating inspection tools, but must never execute terminal commands, write files, install dependencies, delegate execution or perform Git operations. If an inspection requires a terminal command, the developer runs it and shares the result. See `AGENTS.md` for the full contract.

Prioritize rapid progress and practical implementation, assuming a good networking foundation. Skip basic theory unless relevant to a correctness issue; explain unfamiliar APIs, Python/Linux implementation details, architecture and significant trade-offs. Avoid unnecessary approvals, but leave significant decisions with the developer.

For each scoped task:

1. State the objective, essential implementation concepts and expected behaviour before coding.
2. Recommend an approach, noting material alternatives and trade-offs.
3. Supply complete copy-paste-ready contents for each new or changed file, with exact relative paths and create/replace instructions. Inspect existing files first; preserve unrelated code and developer changes. Do not use partial snippets as implementation instructions unless explicitly requested.
4. Explain important logic and what changed. The developer applies the files and executes the supplied commands.
5. Guide troubleshooting: explain errors, investigate root causes when needed, provide full corrected files and verification steps. For obvious errors, give the fix directly.
6. Supply tests after feature implementation, including relevant normal, boundary and failure cases. The developer runs them; distinguish expected from actual results.
7. Ask two or three practical project-specific questions after each feature. Keep these brief and do not turn them into rigid gates.
8. At milestone completion, review, test, document and suggest Git commands and a commit message for the developer to execute. Continue once the developer confirms readiness.

### M1 — Foundation

Guide the developer through workspace/environment checks, Git initialization if needed, packaging, CLI help/version, README and minimal docs. Preserve the supplied `AGENTS.md`; do not regenerate or overwrite it. Provide CLI tests after the basic CLI is implemented. No network collectors yet. If future commands are mentioned, label them planned; do not register them as working commands. The developer verifies editable installation and help/version.

### M2 — Interfaces

Briefly compare `ip link` and `ip addr` with psutil; focus on data collection and representation rather than introductory NIC/address theory. Guide implementation of the collector, display and mocked tests. Review the code and confirmed results before proceeding.

### M3 — Routes

Inspect `ip -j -4 route show table main` output supplied by the developer. Focus on JSON representation, missing fields, multipath and error handling. Guide implementation and tests; the developer compares output with the actual OS table.

### M4 — Subnet

Focus on Python's `ipaddress` API, validation and boundary cases rather than repeating basic subnetting theory. Guide implementation of pure calculation and validation. Provide tests for /0, /24, /26, /30, /31, /32 and invalid inputs.

### M5 — Release

Guide the developer through tests, lint and formatting checks, Linux Mint smoke tests, dependency and limitation documentation, CI setup, distribution build, README and release notes review. Only the developer runs release/tag/publishing commands. Publishing to PyPI is optional and requires verified name availability and owner approval.

### Local setup (proposed)

Commands for the developer to run from the project root, after creating the required files:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
sysflux --help
sysflux --version
python -m pytest
ruff check .
ruff format --check .
```

If venv or iproute2 is absent, the AI explains the missing prerequisite and provides safe setup instructions; only the developer installs packages. Do not use sudo pip or modify system Python. After implementation, users can install from a local checkout using `pipx install .`; public package installation is not available until publication.

## 8. Test and acceptance plan

| Area | Cases |
|---|---|
| CLI | help, version, no args, invalid command, invalid subnet, exit codes |
| Interfaces | loopback, inactive NIC, multiple addresses, IPv6, missing stats, empty data |
| Routes | default, on-link, metric, multipath, empty list, missing executable, timeout, malformed JSON, nonzero return |
| Subnet | host-bit normalization, /0, /24, /26, /30, /31, /32, malformed CIDR, IPv6 rejection |
| Packaging | editable install, build wheel, install wheel in clean environment, CLI entry point |

Unit tests must not depend on live internet, particular interface names or root. Mock psutil and subprocess; keep optional integration tests separate. Avoid brittle assertions on terminal spacing. Release acceptance: all four initial entry points work, expected failures are understandable, no network configuration is modified, CI passes and documentation matches implemented behavior.

## 9. Future adaptive monitoring design (not implementation scope)

### Measurement pipeline

Probe collectors -> timestamped observations -> state estimator -> anomaly detector -> scheduling policy -> bounded probe execution -> incident log and evaluation.

Candidate observations: RTT, loss, DNS latency, TCP connect latency, interface counters, route changes. Distinguish missing observations from failures and successes. Use monotonic time for durations and UTC wall-clock timestamps for records. Interface throughput is byte-counter delta divided by elapsed time; handle resets and missing samples. Do not confuse observed throughput with available link capacity.

### Adaptive policy

Start with fixed-interval baseline. Then implement a transparent threshold-based policy with minimum/maximum intervals, hysteresis, cooldown and explicit probe budget. Stable conditions may permit less frequent probing; suspicious conditions trigger bounded additional checks. A maximum interval limits observation gaps but cannot guarantee detection of short outages. Local passive signals may trigger checks where available. Record why each scheduling decision was made.

Illustrative policy (parameters are hypotheses, not measured defaults): stable interval 30 s, suspicious interval 5 s, confirmed anomaly interval 1 s, recovery after several normal samples. Enforce rate limits, timeouts, concurrency caps and backoff. Only probe authorized targets; avoid broad scans and unnecessary traffic. Future learning-based policy (e.g. contextual bandits) is optional after baselines are established, not required to call the system adaptive.

### Diagnosis

Compare evidence from local link, gateway, external reachability, DNS and service connectivity. ICMP can be filtered, so ping failure alone is not proof of outage. Return likely causes, supporting evidence and uncertainty rather than claiming definitive root cause. Keep remediation advisory by default.

### Data and privacy

Future storage may use SQLite with retention limits and explicit export. Store only necessary measurements; redact addresses, hostnames and other identifying data from public reports. No payload capture by default. No external upload without opt-in.

### Benchmarking

Use isolated Linux network namespaces/veth and tc netem or Mininet in a dedicated lab. Fault injection requires explicit permission and must never modify the user's production connection. Scenarios: stable network, latency spikes, sustained loss, short outages, route changes and DNS failures. Record fault start/end ground truth. Compare fixed policies at several intervals, threshold-adaptive policy and optional learning-based policy using matched scenarios, repeated trials, documented seeds and comparable budgets. Separate tuning and evaluation scenarios.

Metrics: probes and bytes per time unit, CPU/memory, detection delay, missed events, false positives, precision/recall where applicable, and recovery delay. Report detection delay alongside missed events to avoid survivor bias. Report variability and limitations, not just best runs. No claims of superiority until measured.

## 10. Learning plan and references

| Topic | Resource |
|---|---|
| Networking fundamentals | https://www.practicalnetworking.net/ |
| Linux interfaces and routes | https://man7.org/linux/man-pages/man8/ip.8.html and https://man7.org/linux/man-pages/man8/ip-route.8.html |
| psutil | https://psutil.readthedocs.io/ |
| Subnetting API | https://docs.python.org/3/library/ipaddress.html |
| /31 semantics | https://www.rfc-editor.org/rfc/rfc3021 |
| CLI and formatting | https://typer.tiangolo.com/ and https://rich.readthedocs.io/ |
| Packaging | https://packaging.python.org/ |
| Testing | https://docs.pytest.org/ |
| Socket programming (later) | https://beej.us/guide/bgnet/ |
| Network emulation (later) | https://mininet.org/walkthrough/ |

For each milestone: review only necessary concepts, run relevant commands, design the implementation, apply complete AI-provided files, verify, test, document findings, then commit. References are available for unfamiliar topics rather than mandatory reading before every task. Learning notes should contain actual observations and questions, not fabricated results. These links are reference starting points, not a fresh literature review.

## 11. Repository and release governance

Use small commits, e.g. `chore: initialize package`, `feat: add interface discovery`, `test: cover subnet edge cases`. Keep README focused on actual features; roadmap separately labels planned features. Use semantic versioning and release notes. Do not commit .venv, caches, credentials or private client material. Only the developer executes Git operations, including creating repositories, committing, pushing and tagging, or publishing packages. The AI suggests commands but never executes them. Confirm MIT license and PyPI name before publication; a 404 from PyPI does not guarantee registration.

## 12. Risks and open decisions

- Name availability is not guaranteed; verify before publishing.
- Linux routing and interface behavior varies; document supported scope and test on Linux Mint.
- Adaptive sampling can miss brief faults; evaluate rather than promise improvements.
- Scope creep can slow development; keep each task focused and stop at milestone boundaries.
- Python minimum version, exact dependency constraints, license and future storage are proposed choices subject to review.
- No implementation or performance results exist yet in this specification.
