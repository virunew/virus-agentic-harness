# React Native bootstrap notes

Living log of skill changes required before `agent-native-bootstrap` can install an Expo or React Native repository the same way it installs Python, Next.js, and Ansible.


## 2026-12-12 — RoommateApp (Expo SDK 48, React Navigation)

Tried on `RoommateApp`. Settings from the user: repo kind `new`, Beads prefix `roommate`, fast check `npx tsc --noEmit`, forbidden resources left unnamed.

### Gaps found

1. `TECHNOLOGIES` in `scripts/apply.py` had only `python`, `nextjs`, and `ansible`. `--technology react-native` exited with `Unknown technology`.
2. There was no `references/technologies/react-native.md`, so the installer had nothing to copy into `docs/references/technologies/` or `.cursor/rules/technologies/`.
3. `detect_technologies` never looked for a `react-native` dependency. An Expo app with no `next.config.*` got `technologies: none` and the ban line "No technology-specific ban list selected."
4. `detect_conflicts` had no React Native cases. Next.js layout and Pages Router checks do not describe `src/screens` plus React Navigation.
5. Conflicts were printed only when `--repo-kind existing` or `.agent-native/config.json` already existed. A first install (`--repo-kind new`) on a repository that already has screens hid every clash.
6. `_do_not_use` had no React Native bans, so `CLAUDE.md` would not forbid Expo Router, Feature-Sliced Design, or `AsyncStorage` tokens.
7. `SKILL.md`, `references/checklist.md`, and `references/context-and-formats.md` named only Python, Next.js, and Ansible. An agent following the skill table would open `nextjs.md` for this app.
8. Detecting `react-native-web` would be wrong. That package shows up in web apps that are not React Native.

### Changes made in the skill

| File | Change |
| --- | --- |
| `references/technologies/react-native.md` | New rule file. Keeps the existing navigator and `src/screens` / `src/components` / `src/navigation` / `src/styles`. Does not install the Vercel skill. |
| `scripts/apply.py` | Registered `react-native`. Detection is a direct `react-native` dependency, not `react-native-web`. Conflicts for layout, React Navigation vs Expo Router, and a missing formatter. Conflicts print on every preview, including `--repo-kind new`. Ban list added. |
| `scripts/test_apply.py` | `test_react_native_repo_is_detected_on_a_first_install` covers detection, the three conflicts, and that the Vercel skill and `getServerSideProps` are absent. |
| `SKILL.md` | Technology table row, and a note that React Native does not use the Next.js file or the Vercel skill. |
| `references/technologies/README.md` | Step 5: a mobile client stack gets its own file. |
| `references/context-and-formats.md` | Rule 9 includes React Native in the "do not paste the essay" list. |
| `references/checklist.md` | Item 14: React Native copies `react-native.md` only. |
| `references/react-native-bootstrap-notes.md` | This log. |

### Reviewed and left unchanged

- `templates/hooks/post_tool_use.sh` already runs `tsc --noEmit` for `.ts` and `.tsx`, and it skips formatting when Biome and Prettier are missing. RoommateApp added Biome after preview. The hook now prefers the project binary. No Expo-specific hook was added.
- `vercel-react-best-practices` stays behind `if "nextjs" in technologies`. A React Native apply must not run `npx skills add`.
- Next.js globs were not reused. React Native globs are `**/*.tsx`, `**/*.jsx`, `src/**/*.ts`, `src/**/*.js`, `App.js`, and `app/**/*.{tsx,ts}` so an Expo Router tree still loads the rule, without loading Python.

### Still open

- No PreToolUse ban for Expo credentials (`google-services.json`, `GoogleService-Info.plist`, EAS tokens) beyond the existing `.env` block.
- No Detox or Maestro command in the fast-check template. The fast check remains whatever the user names (`npx tsc --noEmit` here).

### RoommateApp decisions (2026-12-12)

The user confirmed `--apply`. Context7 was not available (invalid API key), so Expo and Biome docs were not re-fetched.

1. **Layout.** User asked to follow React Native practice and reorganize only if needed. Practice for this app is the folders it already has: `src/screens`, `src/components`, `src/navigation`, `src/hooks`, `src/styles`. Feature-Sliced Design is not the React Native layout. No files were moved.
2. **Navigation.** User asked for the navigator best suited to React Native. Expo Router is the default for a new app on a current Expo SDK. This repo is Expo SDK 48 with screens already registered on `@react-navigation/stack`, and the Expo Router `app/` tree was removed earlier because Expo Go crashed. React Navigation stays. Do not add a second navigator. Revisit Expo Router only as part of an SDK upgrade.
3. **Formatter.** User chose Biome. On branch `agent-native-bootstrap`, the repo gets `@biomejs/biome` 2.6.10 and `biome.jsonc`. Indent is two spaces, not Biome's tab default, so the format hook does not rewrite every screen. The fast check stays `npx tsc --noEmit`. Existing screens were not mass-reformatted.
4. **Branch.** User asked for the repo changes on a new branch. They are on `agent-native-bootstrap`, not `main`. Skill edits stay in this skill directory, which is outside the RoommateApp git repo.
5. **Fast check.** `npx tsc --noEmit` failed because `BottomNavigation` emitted `string` into screen callbacks typed as a smaller union. `TabKey` is the shared union. Biome `check` still reports format and lint on existing files. Those files were not rewritten. The PostToolUse hook formats a file only when that file is edited.

## 2026-12-13 — Vercel React Native skill

The bootstrap now installs `vercel-react-native-skills` for detected React Native projects. The local technology rules point to the Vercel skill for relevant mobile UI, performance, animation, and native-module guidance; architecture and security rules remain local. `ce-work` invokes the skill conditionally instead of expanding its main workflow narrative. The acceptance check now requires the installed skill for React Native projects.
