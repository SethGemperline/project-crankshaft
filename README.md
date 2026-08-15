# Project Crankshaft

**Historical multi-agent AI research system exploring hierarchical reasoning, persistent memory, retrieval, orchestration, and large-scale artifact production.**

Project Crankshaft was an independent AI research and engineering project developed during 2026.

The project centered on a difficult question:

> **Can a local AI system break a large objective into smaller reasoning problems, distribute those problems across specialized agents, preserve what they learn, and later synthesize the results into useful work?**

Crankshaft eventually grew into a substantial local Python application with a PyQt6 interface, hierarchical agent architecture, deterministic runtime orchestration, SQLite-backed persistent memory, embedding-based retrieval, local Ollama model integration, testing and diagnostic infrastructure, and an experimental artifact-production pipeline.

The repository preserves **more than 580 commits of development history** spanning major architectural generations from early experiments through Version 8.13.

---

## Why I Built It

Crankshaft began partly as an AI-systems experiment and partly as a way for me to learn how increasingly large software systems actually fit together.

I wanted to move beyond discussing AI architectures conceptually and begin building systems with:

- multiple interacting components
- persistent state
- model calls behind explicit interfaces
- routing and orchestration
- retrieval
- deterministic testing
- failure handling
- local user interfaces
- increasingly large code and project structures

The project evolved through repeated experimentation, failure, redesign, reconstruction, and testing.

It was never intended to be a polished commercial product.

It was a research system that I used to learn by building.

---

## Development Approach

Crankshaft was built **before I adopted dedicated coding-agent workflows**.

I used ChatGPT conversationally for:

- architecture discussion
- explanations
- debugging
- proposed code changes
- test interpretation
- implementation guidance

But I personally carried out the implementation process in VS Code.

The workflow was generally:

1. discuss an architectural problem or coding change with AI;
2. understand the proposed change well enough to locate the relevant code;
3. manually edit or create the files;
4. run the application or tests;
5. inspect failures;
6. return with the results;
7. debug and iterate.

I would not describe myself as having been an independent Python developer during this project.

I was learning Python and software architecture while building Crankshaft.

The process gave me practical experience working with:

- Python project structure
- imports and module boundaries
- functions and helpers
- object relationships
- persistence
- debugging
- testing
- model integration
- retrieval systems
- Git checkpoints
- architectural refactoring
- increasingly large codebases

Crankshaft eventually became large enough that this manual AI-guided workflow itself became difficult to sustain.

When I later began Project Mind Meld, I shifted toward dedicated coding agents for implementation while focusing more explicitly on architecture, requirements, model behavior, testing strategy, system boundaries, and acceptance.

---

## Core System Concept

Crankshaft was built around a hierarchical objective structure.

A large objective could be decomposed into smaller reasoning domains.

Different agents operated at different points in that structure.

Questions could move downward toward more specialized reasoning, while answers and synthesized results could move upward.

The goal was not simply to simulate several AI personalities talking to one another.

The goal was to build a **reasoning system with explicit structure, responsibilities, state, routing, memory, and deterministic runtime control.**

---

## Architecture at a Glance

The mature Crankshaft system includes working source for:

- hierarchical objective trees
- specialized agent roles
- deterministic runtime-step orchestration
- downhill question routing
- uphill answer routing
- parent/child synthesis
- persistent reasoning state
- SQLite-backed durable memory
- embedding generation
- cosine-similarity retrieval
- retrieval-augmented reasoning
- local Ollama model integration
- local Qwen model use
- persistent canon / fact lineage
- Seed-driven structural growth experiments
- canopy / artifact-production machinery
- diagnostics and runtime inspection
- PyQt6 desktop UI
- extensive smoke and integration testing

The final cleaned public archive contains more than **400 Python source and test files**.

---

## Architecture Evolution

Crankshaft changed substantially as experiments exposed weaknesses in earlier designs.

The Git history preserves that evolution rather than presenting only a cleaned final snapshot.

### Early Versions — Exploration

The earliest surviving repository history begins before Version 2.

These versions explored foundational concepts around structured AI reasoning, UI integration, state handling, and different approaches to evaluating and organizing model output.

Many of these approaches were later replaced.

That history remains intentionally visible because it shows how the architecture developed rather than pretending the final design appeared fully formed.

### Version 4 — Objective Tree Foundation

Version 4 established the objective-tree structure that later became central to Crankshaft.

The system began representing a large objective as a hierarchy of reasoning responsibilities rather than one monolithic model interaction.

This created the structural foundation for later routing, synthesis, orchestration, and memory systems.

### Version 5 — Multilevel Reasoning and Orchestration

Version 5 became the longest and most substantial architectural era.

It developed the mature multilevel reasoning engine around:

- hierarchical objective structure
- parent, intermediate, and leaf responsibilities
- explicit question-down / answer-up communication
- persistent agent identity
- separated runtime stages
- model-provider boundaries
- deterministic runtime scanning
- sequential routing
- synthesis
- diagnostic tooling
- extensive test and freeze checkpoints

Crankshaft increasingly operated as a structured local reasoning system rather than a collection of independent model calls.

### Version 6 — Organic Structural Growth

Version 6 challenged another assumption:

> **Why should the human have to design the entire reasoning structure in advance?**

A separate coordinating concept called the **Seed** was explored.

The Seed was distinct from the agents reasoning inside the objective.

Its job was to reason about **how the reasoning structure itself should grow around a problem**.

These experiments explored whether different objectives could generate useful organizational structures rather than being forced into one predefined template.

### Version 7 — Durable Memory and Retrieval

Version 7 introduced the **trunk store**, a SQLite-backed persistent memory system.

The goal was to allow long-running reasoning processes to recover their actual prior work rather than depending on whatever happened to remain inside a model context window.

This work included:

- persistent commitments
- canon/fact lineage
- embeddings
- semantic retrieval
- deterministic lookup
- supersession-aware state
- cosine-similarity vector search
- scoped retrieval

One principle that emerged from this work was:

> **Geometry narrows; reasoning decides.**

Vector similarity can help identify potentially relevant information.

Similarity alone should not decide what that information means.

### Version 8 — Artifact Production

The later Crankshaft architecture attempted to move beyond reasoning and into production.

The goal was to create artifacts larger than a single model context by dividing production into bounded units while preserving continuity between them.

This work explored:

- sequence-aware production
- carryforward between production units
- retrieval of distant prior information
- persistent canon
- reconciliation
- incremental artifact construction
- synthesis across larger bodies of work

The production pipeline reached functioning end-to-end experimental runs.

It also exposed Crankshaft's most important architectural limitation.

---

## Where Crankshaft Broke Down

Crankshaft became increasingly capable at:

- decomposition
- routing
- persistent memory
- retrieval
- autonomous reasoning
- synthesis
- incremental production

But those capabilities had been designed **before sustained human collaboration became the center of the product**.

The architecture largely began with:

**Objective → decomposition → autonomous reasoning → synthesis → production**

Only afterward did I seriously confront a different question:

> **How does a human actually develop a complicated idea together with this system over time?**

That turned out to matter enormously.

A reasoning system can remain logically related to an objective while still drifting away from what the human actually wants to create.

Crankshaft had developed much of an engine before I fully understood the vehicle that engine needed to power.

Rather than continuing to indefinitely patch the architecture, I eventually decided its organizing center needed to change.

---

## What Crankshaft Taught Me

Crankshaft did not become the finished product I originally hoped to build.

It did teach me many of the principles that now shape how I think about AI systems.

Among them:

- **Model memory is not system memory.**
- AI-generated output should be treated as proposed state rather than unquestioned authority.
- Persistent systems need explicit state reconstruction.
- Similarity search should narrow relevance rather than make semantic judgments.
- Failure should be visible rather than silently hidden behind fallback behavior.
- Architectural stages should have clear responsibilities.
- Large work should be divided into bounded units.
- History and supersession matter.
- AI judgment and deterministic system authority should not be the same thing.
- A technically sophisticated reasoning system can still fail if it is not organized around the human experience it is supposed to support.

Many of these lessons later became explicit architectural principles in Project Mind Meld.

---

## From Crankshaft to Project Mind Meld

Project Mind Meld was not simply **Crankshaft Version 9**.

It changed the organizing center of the system.

Crankshaft largely followed:

**Objective → decomposition → autonomous reasoning → synthesis → production**

Mind Meld instead begins with:

**Human conversation → shared understanding → durable project state → bounded reasoning → production**

Crankshaft asked:

> **How can AI reason through a large objective?**

Mind Meld asks a broader question:

> **How can a human and AI develop a large project together over time while preserving useful structure, memory, authority, and continuity?**

Some Crankshaft concepts may eventually return inside larger collaborative systems as bounded reasoning or production subsystems rather than as the system that owns the human relationship.

---

## Technology

Major technologies and techniques used in Crankshaft include:

- Python
- PyQt6
- SQLite
- Ollama
- local Qwen models
- local embedding models
- HTTP-based model-provider integration
- cosine-similarity retrieval
- retrieval-augmented reasoning
- persistent reasoning state
- Git-based iterative development

The system deliberately avoided relying on model context alone for durable memory.

---

## Start Here

Crankshaft grew into a large and intentionally historical repository.

If you are inspecting the code, useful entry points include:

- `crankshaft_ui.py` — primary desktop application and UI entry point
- `crankshaft_runtime_bridge.py` — bridge between UI and runtime execution
- `crankshaft_workflow_bootstrap.py` — runtime wiring/bootstrap
- `objective_tree.py` — objective-tree representation
- `objective_agent.py` — core agent representation
- `objective_agent_runtime_scanner.py` — runtime eligibility/step scanning
- `objective_agent_runtime_step.py` — runtime-step representation
- `crankshaft_trunk_store.py` — SQLite persistence and vector retrieval
- `crankshaft_embedding_provider.py` — embedding integration
- `crankshaft_provider_bridge.py` — local model-provider communication
- `crankshaft_ollama_config.py` — Ollama configuration
- `crankshaft_canon_facts.py` — persistent canon/fact handling
- `crankshaft_canopy_tree.py` — artifact-production structure
- `crankshaft_canopy_writing_leaf.py` — bounded writing/production units
- `crankshaft_canopy_assembly.py` — final artifact assembly
- `smoke_all.py` — smoke-test runner

The repository also contains a large collection of versioned tests, smoke tests, freeze checkpoints, and narrowly scoped modules created during incremental development.

Those files are intentionally preserved as part of the project's development history.

---

## About the Public Archive

This repository is a **sanitized historical archive** of Project Crankshaft.

The public history preserves the meaningful source-code evolution and commit progression while excluding material that did not belong in a public source archive, including:

- generated runtime state
- diagnostic state dumps
- Python bytecode caches
- local databases
- generated demo artifacts
- unrelated patent-adjacent research material

The source code itself has **not been broadly refactored or rewritten simply to make the historical project look cleaner**.

Some structures are unusual.

Some approaches were superseded.

Some code reflects an active learning process.

That is intentional.

The purpose of this repository is to preserve an honest record of a substantial experimental AI system and how it evolved.

---

## Project Status

**Status: Historical experimental R&D / predecessor architecture**

Crankshaft is not actively developed as a standalone product.

Its value is in:

- the system that was built
- the experiments it enabled
- the architectural progression preserved in Git
- the mechanisms that worked
- the approaches that failed
- the lessons that directly shaped later projects

---

## Project Lineage

**Artificial Judgment → Project Crankshaft → Project Mind Meld**

**Artificial Judgment** began with research into relationships and structural change among embedded informational states.

**Project Crankshaft** expanded the work into hierarchical multi-agent reasoning, persistent memory, retrieval, orchestration, and incremental production.

**Project Mind Meld** carried forward lessons from both while shifting the architecture toward sustained human-AI collaboration, durable shared project state, bounded cognitive agents, and explicit separation between AI judgment and deterministic system authority.

---

**Development period represented by this archive:** April–July 2026
**Final historical development state:** Version 8.13
**Current role:** Historical R&D branch and architectural predecessor to Project Mind Meld