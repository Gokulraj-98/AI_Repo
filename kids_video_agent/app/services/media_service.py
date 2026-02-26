import asyncio
from pathlib import Path
from app.core.config import Settings
from app.models.schemas import ScenePackage


class MediaService:
    def __init__(self, settings: Settings):
        self.settings = settings
        Path(settings.assets_dir).mkdir(parents=True, exist_ok=True)

    async def generate_visual_assets(self, scene_package: ScenePackage, run_id: str) -> list[str]:
        scene_dir = Path(self.settings.assets_dir) / run_id / "scenes"
        scene_dir.mkdir(parents=True, exist_ok=True)
        paths: list[str] = []

        for scene in scene_package.scenes:
            file_path = scene_dir / f"scene_{scene.scene_number:02d}.txt"
            file_path.write_text(
                f"VISUAL_PROMPT: {scene.visual_prompt}\nANIMATION: {scene.animation_prompt}\n",
                encoding="utf-8",
            )
            paths.append(str(file_path))
            await asyncio.sleep(0)
        return paths

    async def generate_voiceover(self, narration: str, run_id: str) -> str:
        path = Path(self.settings.assets_dir) / run_id / "voiceover.txt"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "TTS placeholder: use provider API to synthesize energetic child-friendly voice.\n\n"
            + narration,
            encoding="utf-8",
        )
        await asyncio.sleep(0)
        return str(path)

    async def generate_music(self, run_id: str) -> str:
        path = Path(self.settings.assets_dir) / run_id / "music.txt"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("Music placeholder: playful instrumental at -20 LUFS under narration.", encoding="utf-8")
        await asyncio.sleep(0)
        return str(path)

    async def generate_thumbnail(self, topic: str, run_id: str) -> str:
        path = Path(self.settings.assets_dir) / run_id / "thumbnail_prompt.txt"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            f"Thumbnail: bright colors, expressive character, high contrast, bold 3-5 words. Topic: {topic}",
            encoding="utf-8",
        )
        await asyncio.sleep(0)
        return str(path)
