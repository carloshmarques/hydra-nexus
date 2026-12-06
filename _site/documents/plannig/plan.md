# Hydra-Nexus — Architectural Plan

> **Powered by HydraProjects** | *True HydraLauncher & Modular Systems/Subsystems Engine*

## 1. Core Philosophy
* **Zero-Assumption Drivers:** Hydra never guesses paths, runtimes, storage volumes, or repository states. Pure drivers probe the real machine at boot and persist verified facts into `MyData.db`.
* **Template-Driven Boot:** All instance files (`MyData.db`, `defaults.cfg`, `host.json`, `application.json`) are generated dynamically from immutable `.tpl` blueprints inside `Data/Core/Templates/`.
* **Single Unified Database (`MyData.db`):** No fragmented data silos. A central `Codex` and `Index` link all subsystems seamlessly.
* **Dual Usage Scope (`User` vs. `Company`):** Defined during `First Use` onboarding (`usage_mode = personal | commercial`), dynamically shaping root domains inside the Desktop environment.

## 2. Session Lifecycle (`HydraLauncher`)
1. **Console Boot & Probe:** `SessionManager.py` runs `SystemDiscoveryDriver` and verifies `first_use` and `is_git_repo`.
2. **Onboarding / Auth:** If `first_use == true`, guides user/company profile registration (credentials + avatar); otherwise validates session.
3. **Tray Minimization:** Launches the target subsystem and minimizes to the system tray.
4. **Session Consolidation:** Reopens console upon app exit to log session metrics in `MyData.db`, update `CHANGELOG.md`, and execute Git commits if applicable.
