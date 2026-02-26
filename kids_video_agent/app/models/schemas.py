from pydantic import BaseModel, Field


class TopicCandidate(BaseModel):
    topic: str
    rationale: str


class ScriptPackage(BaseModel):
    topic: str
    script: str = Field(min_length=600, max_length=1200)


class Scene(BaseModel):
    scene_number: int
    narration: str
    visual_prompt: str
    animation_prompt: str
    voice_tone_instruction: str


class ScenePackage(BaseModel):
    topic: str
    scenes: list[Scene]


class SeoPackage(BaseModel):
    title: str
    description: str
    tags: list[str] = Field(min_length=20, max_length=20)
    hashtags: list[str] = Field(min_length=5, max_length=5)


class PipelineResult(BaseModel):
    topic: str
    video_path: str
    thumbnail_path: str
    youtube_video_id: str
