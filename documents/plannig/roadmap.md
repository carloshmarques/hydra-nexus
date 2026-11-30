# Hydra-Nexus — Development Roadmap

## Phase 1: Foundation & Repository (`v0.0.1` — Completed)
- [x] Initialize `carloshmarques/hydra-nexus` under `Apache-2.0` license.
- [x] Configure `.gitignore` and `.gitattributes` to isolate runtime instances from blueprints.
- [x] Design custom vector branding (`assets/images/logo.svg`) and documentation structure (`documents/`).

## Phase 2: Discovery Engine & Blueprints (`v0.0.2` — In Progress)
- [x] Implement `SystemDiscoveryDriver` (`Paths`, `Drivers`, `Tools`, `Application`, `Codex`, `Index`).
- [x] Render `defaults.cfg`, `host.json`, and `application.json` from `.tpl` templates.
- [ ] Add `mydata_schema.sql.tpl` blueprint for clean zero-state database generation.
- [ ] Extend storage discovery for physical drives and virtual cloud mounts.

## Phase 3: HydraLauncher Session Lifecycle (`v0.0.3`)
- [ ] Build `First Use` onboarding wizard (`User` vs. `Company` mode, avatar, password hash).
- [ ] Implement system tray minimization and process watchdog in `SessionManager.py`.
- [ ] Automate post-session `MyData.db` logging, `CHANGELOG.md` entries, and Git commits.

## Phase 4: Modular Desktop Shell (`v0.1.0`)
- [ ] Pure Obsidian UI shell consuming `MyData.db` and `Codex` domain lenses.
- [ ] Dynamic domain and subsystem plugin loader.
