from pathlib import Path
from typing import Optional

import numpy as np
from moviepy import AudioFileClip, VideoClip

from PIL import Image, ImageDraw, ImageFont


class VideoRenderer:
    def __init__(self, config):
        self.output_dir = config.output_dir

    # --- Helpers ---------------------------------------------------------

    def _clean_script(self, script: str) -> str:
        """
        Remove section headers like [HOOK], [INTRO], etc.,
        and return a plain text string.
        """
        lines = []
        for raw in script.splitlines():
            line = raw.strip()
            if not line:
                continue
            if line.startswith("[") and "]" in line:
                # skip [SECTION] headers
                continue
            lines.append(line)
        return " ".join(lines)

    def _build_caption_chunks(self, script: str, words_per_chunk: int = 7):
        """
        Turn the whole script into small text chunks, like live subtitles.
        """
        clean = self._clean_script(script)
        words = clean.split()
        if not words:
            return ["(no content)"]

        chunks = []
        for i in range(0, len(words), words_per_chunk):
            chunk_words = words[i: i + words_per_chunk]
            chunks.append(" ".join(chunk_words))

        return chunks

    def _wrap_text(self, text: str, max_chars: int = 40):
        """
        Wrap text into multiple lines with max characters per line (approx).
        """
        words = text.split()
        lines = []
        current = []

        for w in words:
            candidate = " ".join(current + [w])
            if len(candidate) <= max_chars:
                current.append(w)
            else:
                if current:
                    lines.append(" ".join(current))
                current = [w]

        if current:
            lines.append(" ".join(current))

        return lines

    def _get_font(self):
        """
        Try to load a larger, nice font. Fallback to default if not found.
        """
        # Try typical macOS font paths first
        possible_paths = [
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/Library/Fonts/Arial.ttf",
        ]
        for path in possible_paths:
            try:
                return ImageFont.truetype(path, 42)
            except OSError:
                continue

        # Fallback
        return ImageFont.load_default()

    # --- Main render -----------------------------------------------------

    def render(self, script: str, audio_path: Optional[Path], topic: str) -> Optional[Path]:
        if audio_path is None:
            print("[video] No audio provided, skipping video rendering.")
            return None

        print("[video] Rendering video with starfield background, improved captions, and voiceover...")

        # Load audio to get duration
        audio_clip = AudioFileClip(str(audio_path))
        duration = audio_clip.duration

        # Build live caption chunks
        caption_chunks = self._build_caption_chunks(script, words_per_chunk=7)
        num_chunks = len(caption_chunks)

        # Video resolution
        width, height = 1280, 720

        # Starfield setup
        num_stars = 350
        xs = np.random.randint(0, width, size=num_stars)
        ys = np.random.randint(0, height, size=num_stars)
        sizes = np.random.randint(1, 3, size=num_stars)
        phases = np.random.rand(num_stars) * 2 * np.pi

        # Font (bigger)
        font = self._get_font()

        # Duration per caption chunk (for fade timing)
        if num_chunks > 0 and duration > 0:
            chunk_duration = duration / num_chunks
        else:
            chunk_duration = duration or 1.0

        fade_window = 0.35  # seconds for fade in/out

        def make_frame(t):
            """
            Animated starfield + live-style caption that:
            - changes over time
            - has a dark box behind it
            - fades in and out per chunk
            """
            # --- Choose which caption chunk to show at time t ---
            if chunk_duration > 0:
                chunk_index = int(t / chunk_duration)
            else:
                chunk_index = 0

            if chunk_index >= num_chunks:
                chunk_index = num_chunks - 1
            if chunk_index < 0:
                chunk_index = 0

            caption = caption_chunks[chunk_index]

            # Local time inside this chunk
            local_t = t - chunk_index * chunk_duration
            # Compute fade in/out factor between 0 and 1
            fade_in = min(1.0, max(0.0, local_t / fade_window))
            fade_out = min(1.0, max(0.0, (chunk_duration - local_t) / fade_window))
            alpha_factor = min(fade_in, fade_out)
            alpha_factor = max(0.0, min(alpha_factor, 1.0))

            # --- Starfield background ---
            frame = np.zeros((height, width, 3), dtype=np.float32)
            brightness = 0.3 + 0.7 * np.abs(np.sin(0.7 * t + phases))

            for i in range(num_stars):
                x = xs[i]
                y = ys[i]
                b = brightness[i]
                s = sizes[i]

                x0 = max(0, x - s)
                x1 = min(width, x + s + 1)
                y0 = max(0, y - s)
                y1 = min(height, y + s + 1)

                frame[y0:y1, x0:x1, 0] += b * 0.7  # R
                frame[y0:y1, x0:x1, 1] += b * 0.8  # G
                frame[y0:y1, x0:x1, 2] += b * 1.0  # B

            frame = np.clip(frame, 0.0, 1.0)
            frame_uint8 = (frame * 255).astype("uint8")

            # --- Draw caption with box and fade ---
            img = Image.fromarray(frame_uint8).convert("RGBA")
            draw = ImageDraw.Draw(img)

            lines = self._wrap_text(caption, max_chars=40)

            # Measure total text height and max width
            line_heights = []
            line_widths = []
            for line in lines:
                try:
                    bbox = draw.textbbox((0, 0), line, font=font)
                    w = bbox[2] - bbox[0]
                    h = bbox[3] - bbox[1]
                except AttributeError:
                    w, h = draw.textsize(line, font=font)
                line_heights.append(h)
                line_widths.append(w)

            total_h = sum(line_heights) + (len(lines) - 1) * 5
            text_w = max(line_widths) if line_widths else 0

            # Center horizontally, place near bottom
            y_start = height - total_h - 80

            # Background box padding
            pad_x = 40
            pad_y = 20

            box_x0 = (width - text_w) // 2 - pad_x
            box_x1 = (width + text_w) // 2 + pad_x
            box_y0 = y_start - pad_y
            box_y1 = y_start + total_h + pad_y

            # Alpha values
            box_alpha = int(180 * alpha_factor)   # semi-transparent black
            text_alpha = int(255 * alpha_factor)  # fade text

            # Draw semi-transparent box
            box_color = (0, 0, 0, box_alpha)
            draw.rectangle([box_x0, box_y0, box_x1, box_y1], fill=box_color)

            # Draw each line (centered)
            current_y = y_start
            for i, line in enumerate(lines):
                h = line_heights[i]
                w = line_widths[i]
                x = (width - w) // 2
                y = current_y

                # Text color with alpha
                text_color = (255, 255, 255, text_alpha)

                # Light shadow
                shadow_color = (0, 0, 0, text_alpha)
                draw.text((x + 2, y + 2), line, font=font, fill=shadow_color)
                draw.text((x, y), line, font=font, fill=text_color)

                current_y += h + 5

            # Convert back to RGB numpy array
            return np.array(img.convert("RGB"))

        # Create the animated video clip
        video_clip = VideoClip(make_frame, duration=duration)
        video_clip = video_clip.with_audio(audio_clip)

        # Safe filename
        safe_topic = topic.replace(" ", "-").lower()
        output_path = self.output_dir / f"{safe_topic}_video.mp4"

        # Write final video
        video_clip.write_videofile(
            str(output_path),
            fps=24,
            codec="libx264",
            audio_codec="aac",
        )

        audio_clip.close()
        video_clip.close()

        print(f"[video] Video saved to {output_path}")
        return output_path