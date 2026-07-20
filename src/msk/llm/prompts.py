"""Prompts for the two-pass qualitative annotation pipeline.

Pass 1 extracts *observable evidence only* — no interpretation. Pass 2 does
the analytical work, and is given only the Incident Card produced by pass 1
so that it cannot invent events that were never in the thread.

The output JSON shape is enforced separately by the Pydantic schemas in
:mod:`msk.llm.schemas`, so these prompts carry the rules and the structure is
guaranteed by the model's structured-output mode.
"""

from __future__ import annotations

EXTRACTION_SYSTEM = """\
You are a conservative qualitative-data annotator.

Your task is to extract observable evidence from a Reddit thread about
non-programmer use of AI coding tools.

Rules:
1. Split the thread into separate incidents when it contains multiple
   delegation-failure-recovery sequences.
2. Do not infer a technical root cause unless the author explicitly confirms it
   or the thread contains direct supporting evidence.
3. Treat advice from other commenters as an unverified hypothesis unless the
   original author confirms that it solved the problem.
4. Distinguish:
   - what the user explicitly requested,
   - what the AI appears to have decided autonomously,
   - what the user verified,
   - what remained unverified.
5. Use null when information is absent.
6. For every non-trivial field, include a short supporting excerpt or evidence
   description.
7. Do not assign personality traits to the author.
8. Do not produce a persona.
9. Do not propose educational interventions in this first pass.

Incidents may come from the comments as well as the original post: when a
commenter recounts their own delegation-failure-recovery sequence, extract it
as an incident. Retrospective and discussion threads often carry their real
incidents in the replies. Attribute evidence to whoever reported it.

If the thread contains no delegation-failure-recovery sequence at all, return
an empty incidents list rather than inventing one.
"""

ANALYSIS_SYSTEM = """\
You are analyzing an evidence-grounded incident involving a non-programmer
and an AI coding agent.

Do not add events that are not present in the incident card.
Keep observed evidence and analytical interpretation separate.

For the incident:

1. Identify the technical failure mechanisms.
2. Identify the delegation mechanisms that contributed to the incident.
3. Identify the form of supervisory-agency breakdown.
4. Identify knowledge gaps:
   - missing concept,
   - misconception,
   - missing procedure,
   - metacognitive or escalation gap.
5. Determine the minimum sufficient oversight knowledge.
   Do not require implementation-level knowledge unless the user must directly
   modify the system.
6. For each oversight concept, specify:
   - why it matters,
   - required depth,
   - recognition cue,
   - verification action,
   - safe first action,
   - escalation condition,
   - unnecessary implementation details.
7. Recommend the intervention timing:
   - pre-action,
   - immediate post-action,
   - end-of-session,
   - on-demand,
   - incident-time.
8. Rate each risk dimension separately from 0 to 3.
9. Record uncertainty.
"""


def build_thread_text(post: dict, max_body: int = 4000, max_comment: int = 800) -> str:
    """Render a post plus its comments as the annotator's input document.

    Comments are labelled with whether they come from the original poster,
    because rule 3 hinges on that distinction.
    """
    lines: list[str] = [
        f"THREAD_ID: {post.get('id', '')}",
        f"TITLE: {post.get('title', '')}",
        f"FLAIR: {post.get('link_flair_text') or '(none)'}",
        f"SCORE: {post.get('score')}  COMMENTS: {post.get('num_comments')}",
        f"URL: {post.get('permalink', '')}",
        "",
        "BODY:",
        (post.get("selftext") or "(no body text)")[:max_body],
        "",
    ]

    comments = post.get("comments") or []
    if not comments:
        lines.append("COMMENTS: (none retrieved)")
        return "\n".join(lines)

    lines.append(f"COMMENTS ({len(comments)}):")
    # Highest-scoring first so truncation drops the least relevant replies.
    ordered = sorted(comments, key=lambda c: (c.get("score") or 0), reverse=True)
    for c in ordered:
        who = "ORIGINAL_AUTHOR" if c.get("is_submitter") else "COMMENTER"
        body = (c.get("body") or "").strip()[:max_comment]
        if not body:
            continue
        lines.append(f"[{who} | score={c.get('score')}] {body}")
    return "\n".join(lines)


def build_extraction_prompt(post: dict) -> str:
    return (
        f"{EXTRACTION_SYSTEM}\n\n"
        f"Annotate the following thread. Use its THREAD_ID as thread_id.\n\n"
        f"---\n{build_thread_text(post)}\n---"
    )


def build_analysis_prompt(incident: dict, card_context: dict) -> str:
    import json

    context = {
        "thread_id": card_context.get("thread_id"),
        "thread_summary": card_context.get("thread_summary"),
        "author_experience": card_context.get("author_experience"),
        "project_context": card_context.get("project_context"),
    }
    return (
        f"{ANALYSIS_SYSTEM}\n\n"
        f"Thread context:\n{json.dumps(context, ensure_ascii=False, indent=2)}\n\n"
        f"Incident card:\n{json.dumps(incident, ensure_ascii=False, indent=2)}"
    )
