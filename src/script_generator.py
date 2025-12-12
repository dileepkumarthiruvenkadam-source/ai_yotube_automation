from dataclasses import dataclass
from textwrap import dedent
from pathlib import Path
import re

def slugify(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")[:60] or "video"

@dataclass
class ScriptGenerationParams:
    topic: str
    minutes: int = 7
    target_words_per_minute: int = 140  # typical spoken speed

    @property
    def target_words(self) -> int:
        return self.minutes * self.target_words_per_minute

class ScriptGenerator:
    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir

    def generate(self, params: ScriptGenerationParams) -> str:
        script = self._generate_script_text(params)
        filename = f"script_{slugify(params.topic)}.txt"
        out_path = self.output_dir / filename
        out_path.write_text(script, encoding="utf-8")
        print(f"[script] Saved script to {out_path}")
        return script

    def _generate_script_text(self, params: ScriptGenerationParams) -> str:
        topic = params.topic.strip()

        hook = self._make_hook(topic)
        intro = self._make_intro(topic)
        sections = [
            self._make_section_big_picture(topic),
            self._make_section_how_it_works(topic),
            self._make_section_applications(topic),
            self._make_section_limits(topic),
        ]
        outro = self._make_outro(topic)

        parts = [hook, intro, *sections, outro]
        body = "\n\n".join(p.strip() for p in parts if p.strip())
        return dedent(body).strip()

    def _make_hook(self, topic: str) -> str:
        return dedent(f"""
        [HOOK]
        What if I told you that {topic.lower()} might completely change how we think about the universe and our place in it?
        """).strip()

    def _make_intro(self, topic: str) -> str:
        return dedent(f"""
        [INTRO]
        In today’s video, we’re diving into **{topic}**.

        We’ll keep things simple, visual, and focused on what actually matters:
        how this works, why it matters for technology and space exploration,
        and what it could mean for the future.
        """).strip()

    def _make_section_big_picture(self, topic: str) -> str:
        return dedent(f"""
        [SECTION 1 – The Big Picture]
        Where does **{topic}** fit into the bigger story of technology and space?

        Talk about:
        - how scientists or engineers discovered or developed it
        - the core idea in one or two simple analogies
        - why it’s exciting right now, not just “in theory”
        """).strip()

    def _make_section_how_it_works(self, topic: str) -> str:
        return dedent(f"""
        [SECTION 2 – How It Actually Works]
        Now let’s break down how this actually functions under the hood.

        Explain in plain language:
        - the main principles behind {topic.lower()}
        - any important physics, math, or engineering ideas
        - how we currently use this in real-world experiments, satellites, or missions
        """).strip()

    def _make_section_applications(self, topic: str) -> str:
        return dedent(f"""
        [SECTION 3 – Real-World Applications]
        So where does this show up in real technology and space missions?

        Cover examples like:
        - current or upcoming space missions that rely on this concept
        - how companies or space agencies (NASA, ESA, SpaceX, etc.) might use it
        - how it could change daily life on Earth in the long run
        """).strip()

    def _make_section_limits(self, topic: str) -> str:
        return dedent(f"""
        [SECTION 4 – Limits and Unknowns]
        Nothing in space or tech is all upside.

        Talk about:
        - the biggest limitations of {topic.lower()} today
        - technical and ethical challenges
        - unanswered questions scientists are still trying to solve
        """).strip()

    def _make_outro(self, topic: str) -> str:
        return dedent(f"""
        [OUTRO]
        So that’s **{topic}** in a nutshell.

        If you enjoyed this breakdown of space and technology, hit like,
        subscribe for more deep dives, and tell me in the comments:
        what part of {topic.lower()} do you want a full video on next?

        Thanks for watching, and I’ll see you in the next one.
        """).strip()