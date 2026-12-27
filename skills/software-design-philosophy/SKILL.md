---
name: software-design-philosophy
disable-model-invocation: true
description: Use when reviewing code, designing features, or evaluating architecture decisions. Surfaces the most relevant design principles and red flags from "A Philosophy of Software Design" contextually.
---

# Software Design Philosophy

Evaluate code or designs against the principles from "A Philosophy of Software Design." 

## Mode Detection

Determine mode from the input:

- **Review mode**: You have code, a diff, file paths, or a PR to evaluate.
- **Design mode**: You have a feature description, design doc, or architecture proposal to evaluate.
- **Combined mode**: You have both the code and documentation. 

## Evaluation Process
Your goal is to deeply analyze the given input scope and surface the most relevant design principles and red flags. Be specific and provide actionable feedback. Be thorough, but concise. Avoid generic statements. Focus on the most important issues and provide concrete suggestions for improvement. Provide clear evidence that you have identified a principle or red flag, and explain why it is relevant to the input.

## Output Format

For each finding:

**[Principle or Red Flag Name]** — [one-line summary of relevance]
- **Where:** [file:line, function name, or design component]
- **Why:** [explain what the red flag is in detail]
- **Action:** [concrete suggestion or implementation guidance]

---

## Reference: Design Principles

1. Complexity is incremental: you have to sweat the small stuff.
2. Working code isn't enough.
3. Make continual small investments to improve system design.
4. Modules should be deep.
5. Interfaces should be designed to make the most common usage as simple as possible.
6. It's more important for a module to have a simple interface than a simple implementation.
7. General-purpose modules are deeper.
8. Separate general-purpose and special-purpose code.
9. Different layers should have different abstractions.
10. Pull complexity downward.
11. Define errors (and special cases) out of existence.
12. Design it twice.
13. Comments should describe things that are not obvious from the code.
14. Software should be designed for ease of reading, not ease of writing.
15. The increments of software development should be abstractions, not features.

## Reference: Red Flags

- **Shallow Module**: the interface for a class or method isn't much simpler than its implementation.
- **Information Leakage**: a design decision is reflected in multiple modules.
- **Temporal Decomposition**: the code structure is based on the order in which operations are executed, not on information hiding.
- **Overexposure**: An API forces callers to be aware of rarely used features in order to use commonly used features.
- **Pass-Through Method**: a method does almost nothing except pass its arguments to another method with a similar signature.
- **Repetition**: a nontrivial piece of code is repeated over and over.
- **Special-General Mixture**: special-purpose code is not cleanly separated from general-purpose code.
- **Conjoined Methods**: two methods have so many dependencies that it's hard to understand the implementation of one without understanding the implementation of the other.
- **Comment Repeats Code**: all of the information in a comment is immediately obvious from the code next to the comment.
- **Implementation Documentation Contaminates Interface**: an interface comment describes implementation details not needed by users of the thing being documented.
- **Vague Name**: the name of a variable or method is so imprecise that it doesn't convey much useful information.
