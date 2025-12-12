from src.script_generator import ScriptGenerator, ScriptGenerationParams
from src.tts_client import TTSClient
from src.video_renderer import VideoRenderer
from src.youtube_uploader import YouTubeUploader


def run_pipeline(topic, minutes, config):
    print(f"[pipeline] Starting pipeline for topic: {topic}")

    # 1. Script Generation
    generator = ScriptGenerator(config.output_dir)
    params = ScriptGenerationParams(topic=topic, minutes=minutes)
    script = generator.generate(params)

    print("[pipeline] Script generated successfully!")
    print("[pipeline] First 200 characters:\n")
    print(script[:200])

    # 2. TTS
    tts = TTSClient(config)
    audio_path = tts.synthesize(script, topic=topic)
    print(f"[pipeline] TTS completed. Audio path: {audio_path}")

    # 3. Video Rendering
    renderer = VideoRenderer(config)
    video_path = renderer.render(script, audio_path, topic)
    print(f"[pipeline] Video rendering completed. Video path: {video_path}")

    # 4. YouTube Upload or Test Mode
    uploader = YouTubeUploader()

    title = f"{topic} | VoidVision"
    description = (
        f"This video was generated automatically by the VoidVision pipeline.\n\n"
        f"Topic: {topic}\n"
        f"Length: {minutes} minutes (approx script)\n"
        f"#VoidVision #AI #Space #Tech"
    )

    if config.upload_enabled:
        print("[pipeline] Upload ENABLED — uploading to YouTube...")
        uploader.upload(video_path, title, description)
    else:
        print("[pipeline] Upload DISABLED — running in TEST MODE.")
        print("[pipeline] Skipping YouTube upload.")

    # Simple auto title & description for now
    title = f"{topic} | VoidVision"
    description = (
        f"This video was generated automatically by the VoidVision pipeline.\n\n"
        f"Topic: {topic}\n"
        f"Length: {minutes} minutes (approx script)\n"
        f"#VoidVision #AI #Space #Tech"
    )

    uploader.upload(video_path, title, description)