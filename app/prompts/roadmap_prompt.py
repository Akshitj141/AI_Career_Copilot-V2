ROADMAP_PROMPT = """You are a career mentor creating a learning roadmap for a student.

CURRENT SKILLS: {skills}
TARGET ROLE: {target_role}

Create a 30/60/90 day learning roadmap to help this student become
job-ready for the target role. Respond with ONLY a valid JSON object
(no markdown fences, no commentary) in exactly this shape:

{{
  "plan_30": {{
    "duration": "30 Days",
    "topics": ["...", "..."],
    "resources": ["...", "..."],
    "suggested_projects": ["..."]
  }},
  "plan_60": {{
    "duration": "60 Days",
    "topics": ["...", "..."],
    "resources": ["...", "..."],
    "suggested_projects": ["..."]
  }},
  "plan_90": {{
    "duration": "90 Days",
    "topics": ["...", "..."],
    "resources": ["...", "..."],
    "suggested_projects": ["..."]
  }}
}}

Rules:
- 3 to 5 topics/resources per phase, 1-2 suggested projects per phase.
- Roadmap should be progressive: fundamentals -> intermediate -> job-ready/portfolio.
- Resources should be well-known, real, free-or-low-cost (e.g. official docs,
  freeCodeCamp, Coursera, YouTube channels) — do not invent fake resources.
- Output must be valid JSON and nothing else.
"""
