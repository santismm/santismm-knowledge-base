---
id: PAT-011
title: Agent Registry
domain: Patterns
category: Orchestration
status: Draft
author: Santiago Santa María
created: 2026-06-21
updated: 2026-06-21
summary: An orchestration pattern providing a discoverable, authoritative catalog of agents and their capabilities, so orchestrators can find and bind to the right agent at runtime instead of hardcoding references.
evidence_level: theoretical
confidence_level: medium
source_type:
  - personal_experience
  - industry_observation
related:
  - PAT-002
  - PAT-005
  - HRN-010
tags:
  - orchestration
  - registry
  - discovery
  - capabilities
  - service-directory
---

# Agent Registry

## Executive Summary
An Agent Registry is the authoritative, queryable catalog of available agents — what each can do, how to reach it, and whether it is healthy. It lets an orchestrator *discover* the right agent for a task at runtime rather than hardcoding who-calls-whom, decoupling the fleet so agents can be added, retired, or versioned without rewiring callers. Reach for it the moment you have more than a handful of agents or any need to route dynamically.

## Key Concepts
- **Capability descriptor:** A machine-readable statement of what an agent can do, its inputs, and its outputs.
- **Registration:** The act of an agent publishing its descriptor to the registry.
- **Discovery query:** A lookup that returns agents matching a required capability.
- **Binding:** Selecting and connecting to a concrete agent instance from the matches.
- **Health/heartbeat:** Liveness signals that keep the registry from returning dead agents.
- **Versioning:** Distinguishing capability or contract versions of the same logical agent.

## Definition
An Agent Registry is an orchestration pattern that maintains an authoritative, queryable catalog of agents and their capabilities, enabling runtime discovery and binding so callers select agents by *what they do* rather than by hardcoded identity.

## Architecture Diagram
```mermaid
flowchart TD
  subgraph Fleet
    A1[Agent A] -->|register descriptor + heartbeat| REG[(Agent Registry)]
    A2[Agent B] -->|register descriptor + heartbeat| REG
    A3[Agent C] -->|register descriptor + heartbeat| REG
  end
  ORCH[Orchestrator / Supervisor] -->|discovery query: capability| REG
  REG -->|matching, healthy agents| ORCH
  ORCH -->|bind & invoke| A2
  REG -. evicts on missed heartbeat .-> A3
```

## Detailed Explanation
**Forces.** In a small system you can hardcode "the billing agent calls the refund agent." That collapses as the fleet grows: every new agent forces edits to every caller, versioning becomes a minefield, and there is no single place to ask "what can this system do?" A registry centralises that knowledge and makes the fleet self-describing.

**Structure.** Agents *register* a *capability descriptor* — a typed contract of what they accept and return — and emit *heartbeats* so the registry knows they are alive. An orchestrator issues a *discovery query* by required capability; the registry returns matching, healthy agents; the orchestrator *binds* to one and invokes it. The registry is the single source of truth for capability-to-agent resolution.

**Participants.** *Registrants* (the agents), the *registry* itself, *orchestrators / supervisors* (PAT-002) that query it, and a *health monitor* that evicts unresponsive entries.

**Trade-offs.** The registry decouples the fleet but becomes a critical dependency and a potential single point of failure — it must be highly available and ideally cached at callers. Descriptors can drift from actual behaviour (a registered capability the agent no longer honours), so contracts should be validated. Stale entries are dangerous; aggressive heartbeat eviction is essential. The pattern earns its keep with fleet size and churn; below a handful of static agents it is overhead.

**When to use:** dynamic delegation (PAT-005), multi-team agent fleets, plug-in ecosystems, and anywhere agents are added or versioned independently. **When not to use:** a fixed, tiny set of agents with stable wiring, where direct references are simpler and have no single point of failure.

## Production Evidence
> **Evidence level:** theoretical · **Confidence:** medium · **Source:** personal_experience
>
> _Illustrative, representative scenario — not a verified production measurement._

- **Context:** An AI workforce of specialised agents owned by different teams (finance, HR, IT).
- **Scenario:** Hardcoded cross-agent calls broke whenever a team renamed or re-versioned its agent; a central registry let callers resolve by capability instead.
- **Technology:** Registry holding typed capability descriptors keyed by capability tag and version; heartbeat-based eviction; client-side caching of discovery results.
- **Load:** ~40 registered agents, thousands of discovery queries/day.
- **Results:** Representative outcomes show that decoupling via capability lookup reduced breakage on agent changes and made onboarding new agents a registration step rather than a fleet-wide code change.

## Observed Failure Modes
- **Stale entries:** A crashed agent stayed listed, so orchestrators routed work to a dead endpoint.
- **Descriptor drift:** The registered capability no longer matched the agent's real behaviour.
- **Registry outage:** The registry became a single point of failure that took the whole fleet down.
- **Ambiguous matches:** Multiple agents claimed the same capability with no tie-breaking policy.
- **Version confusion:** Callers bound to an incompatible contract version of a logical agent.

### Lessons Learned
Treat the registry as critical infrastructure: replicate it, and cache discovery results at callers so a brief registry outage does not freeze the fleet. Make heartbeats and eviction aggressive — a stale entry is worse than a missing one. Validate descriptors against real behaviour and version contracts explicitly. Define a deterministic tie-break (load, version, locality) when several agents match the same capability.

## KPIs
| Metric | Target | Notes |
|--------|--------|-------|
| Discovery latency (p95) | < 50 ms | Often served from cache |
| Registry availability | > 99.9% | It is a critical dependency |
| Stale-entry rate | < 1% | Dead agents still listed |
| Resolution success rate | > 99% | Queries that return a usable agent |
| Onboarding time per agent | minutes | Register, do not rewire |

## Cost Metrics
The registry is cheap to run relative to the agents it indexes — its cost is a small, steady infrastructure footprint (storage of descriptors, heartbeat traffic, query handling). Client-side caching of discovery results keeps per-query cost negligible. The real economic value is operational: it removes the labour cost of rewiring callers on every fleet change and shrinks onboarding to a registration step.

## Scaling Characteristics
The registry scales with the number of agents (entries) and the rate of discovery queries, not with task volume directly. Reads vastly outnumber writes, so it scales by replication and caching; discovery is effectively O(1) from a cache. Heartbeat traffic grows linearly with agent count and is the main write load. As the fleet grows, partitioning the registry by domain or capability namespace keeps queries fast and blast radius small.

## Related Content
- **PAT-002 Supervisor Agent** — the primary consumer, querying the registry to route work.
- **PAT-005 Multi-Agent Delegation** — uses discovery to pick a delegate dynamically.
- **HRN-010 Orchestration** — the harness layer the registry underpins.

## References
- Internal pattern catalogue, Santismm Knowledge Platform.
- Industry practice on service discovery and capability-based routing.

## FAQs
**Q:** Isn't this just service discovery?
**A:** It borrows from it, but the unit is an *agent capability* (a typed what-it-can-do contract) rather than a network service, and matching is by capability and version, not just address.

**Q:** What happens if the registry goes down?
**A:** Callers should serve recent discovery results from a local cache, so a short outage degrades gracefully rather than freezing the fleet. The registry must also be replicated.

**Q:** How do I handle two agents that do the same thing?
**A:** Define a deterministic tie-break policy — by version, current load, or locality — so resolution is predictable rather than arbitrary.
