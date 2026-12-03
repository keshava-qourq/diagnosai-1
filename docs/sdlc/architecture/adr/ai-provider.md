<!-- sdlc:auto:start adr -->
# ADR-0007: Use Anthropic (Claude) for AI provider

Status: Accepted  
Date: 2026-12-03

## Context and Problem Statement

Which AI provider technology does the project use? Decided in architecture v1.

## Considered Options

- Anthropic (Claude)
- Template-only output with no model
- OpenAI

## Decision Outcome

Chosen option: Anthropic (Claude), because Used only for the optional fluency pass over template-generated prose - the health story, the visit-prep questions and the clinician wording. It never sets a tier, never picks evidence and never introduces a clinical claim, and the facts, dates, patterns and questions are compared against the template output before display.

## Consequences

An external dependency in a demo path, so it is behind a feature switch with a timeout: disabled, unkeyed, failing or slow, the full template text is returned with every section complete and the failure is logged (NFR-019).
<!-- sdlc:auto:end adr -->