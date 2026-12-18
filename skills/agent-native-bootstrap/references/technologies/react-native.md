# React Native rules

Load this file only for React Native and Expo work. Globs: `**/*.tsx`, `**/*.jsx`, `src/**/*.ts`, `src/**/*.js`, `App.js`, `app/**/*.tsx`, `app/**/*.ts`. Do not load it while editing Python, Ansible, or Next.js server code.

This file owns screens, navigation, styling, and client data. For React Native and Expo tasks, load the project skill `vercel-react-native-skills` when its mobile UI, performance, animation, or native-module guidance applies. The skill supplements these local rules; it does not override architecture or security constraints.

## TOC

- [Architecture](#architecture)
- [Navigation and layout](#navigation-and-layout)
- [UI](#ui)
- [Data and security](#data-and-security)
- [Mechanical checks](#mechanical-checks)

## Architecture

1. One change has one outcome. Do not add a screen, provider, cache, or fallback the task did not ask for.
2. A screen composes named components and hooks. Data shaping and request logic stay in the hook or module those callers use. Do not split a file only to shorten it when the caller must then assemble the pieces.
3. A behavior several screens need lives in one hook, function, or component. Those screens call it. Do not copy the body into each screen. This does not authorize a sweep that merges unrelated copies.
4. Required configuration is explicit. A missing API base URL or auth setting fails visibly. Do not substitute a localhost URL or a default credential.
5. Where `tsconfig.json` sets `strict`, new and modified code stays strict. Do not use `any`. Define the props type before the component body. Prefer an interface for an object shape that may gain fields. Do not convert an existing `.js` module to TypeScript unless the task asks.
6. A UI bug is traced to the first bad step: navigation params, hook state, render logic, style, or the running Expo or Metro environment. Do not patch only the pixel that looks wrong while that step is unknown.
7. Do not add a component library the repository does not already depend on.

## Navigation and layout

8. Keep the navigator the repository already uses. If `package.json` depends on `@react-navigation/*` and does not depend on `expo-router`, new routes are screens registered on that navigator. Do not add an `app/` Expo Router tree.
9. If the repository already depends on `expo-router` and has an `app/` route tree, new screens are files in that tree. Do not add a second navigator beside it.
10. When `src/screens`, `src/components`, `src/navigation`, `src/hooks`, or `src/styles` already exist, keep those folders. New screens go in `src/screens`. Shared UI goes in `src/components`. The route table stays in `src/navigation`. Shared tokens stay in `src/styles`. Do not reorganize those folders into Feature-Sliced Design unless the user asks.
11. When a repository has no screen folders yet, start with `src/screens`, `src/components`, `src/navigation`, and `src/styles`. Do not start with Feature-Sliced Design.
12. Do not use class components for new UI.

## UI

13. A component file stays under 200 lines. Past that, extract a child component. Do not split a file only to satisfy the number when the extract would be a pass-through wrapper.
14. Styles use the repository's existing token module and `StyleSheet.create`. Do not add a second styling system (NativeWind, styled-components, or a new theme package) unless the user asks.
15. Check a phone-width layout before calling a screen change done. On web, that phone-width column is the layout that matters.
16. `Platform.OS` splits stay at the edge that differs, such as a web shell, the keyboard, or the status bar. Do not fork a whole screen per platform for one style.

## Data and security

17. Do not store session tokens or refresh tokens in `AsyncStorage`. Use the secure store the app already chose. If none exists, ask before adding one.
18. Do not log tokens, cookies, or full message bodies.

## Mechanical checks

19. The PostToolUse hook formats a TypeScript or JavaScript file only when Biome or Prettier is already installed. Do not add Biome, Prettier, or ESLint as part of a feature change. A repository with none of those keeps its current formatting. The model does not hand-format.
20. The same hook runs `tsc --noEmit` when a `tsconfig.json` exists and the edited file is TypeScript. A type error stops the task.
