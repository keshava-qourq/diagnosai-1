<!-- sdlc:auto:start adr -->
# ADR-0001: Use React 19 for Frontend

Status: Accepted  
Date: 2026-12-03

## Context and Problem Statement

Which Frontend technology does the project use? Decided in architecture v1.

## Considered Options

- React 19
- Vue
- Svelte

## Decision Outcome

Chosen option: React 19, because One codebase covers all three audiences in this design: the clinician worklist and one-page case summary where the drill-down panel opens over the summary and returns to the same scroll position, Priya's one-question-per-screen mobile intake, and the demo viewer's side-by-side odyssey replay. It maps directly onto the six MVP screens already drafted. Built as a Vite SPA and deployed as static assets on its own origin, reading the API host from VITE_API_BASE_URL.

## Consequences

Being a separate origin from the API, it cannot use cookie sessions, so it holds the opaque session token and attaches Authorization: Bearer itself, and must clear that token on sign-out and on a 401. Server rendering is not used, so the referral packet is rendered server-side by the backend rather than from the browser.
<!-- sdlc:auto:end adr -->