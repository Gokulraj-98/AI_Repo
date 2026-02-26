from app.models.schemas import TopicCandidate, ScriptPackage, ScenePackage, SeoPackage
from app.services.llm_service import LLMService


class ContentService:
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service

    async def generate_topic(self, recent_topics: list[str]) -> TopicCandidate:
        system_prompt = (
            "You are a kids content strategist for ages 6-12. Only produce safe, non-political, "
            "scientifically accurate topics. Avoid violence, fear-based content, religion, health advice, "
            "and controversial themes."
        )
        user_prompt = (
            "Generate exactly one trending educational + entertaining topic for a kids science/history/space/"
            "animals/tech channel. Return JSON: {topic, rationale}. Avoid repeated topics from this list: "
            f"{recent_topics}."
        )
        result = await self.llm_service.generate_json(system_prompt, user_prompt)
        return TopicCandidate(**result)

    async def generate_script(self, topic: str) -> ScriptPackage:
        system_prompt = "You are an expert kids scriptwriter."
        user_prompt = (
            "Write a 3-5 minute script (600-900 words) for ages 6-12 using simple English. "
            "Requirements: hook in first 10 seconds, storytelling format, light humor, exactly 3 curiosity "
            "triggers, strong CTA at end, accurate facts, and safe content. "
            "Return JSON: {topic, script}. Topic: "
            f"{topic}"
        )
        result = await self.llm_service.generate_json(system_prompt, user_prompt)
        return ScriptPackage(**result)

    async def generate_scenes(self, topic: str, script: str) -> ScenePackage:
        system_prompt = "You are a storyboard artist for animated kids videos."
        user_prompt = (
            "Split this script into 8-15 scenes. For each scene include narration, visual_prompt, "
            "animation_prompt, and voice_tone_instruction. Return JSON as {topic, scenes:[...]}. "
            f"Topic: {topic}\nScript:\n{script}"
        )
        result = await self.llm_service.generate_json(system_prompt, user_prompt)
        return ScenePackage(**result)

    async def generate_seo(self, topic: str, script: str) -> SeoPackage:
        system_prompt = "You are a YouTube SEO strategist for kids educational channels."
        user_prompt = (
            "Create click-worthy but honest SEO metadata. Return JSON: {title, description, tags, hashtags}. "
            "Provide exactly 20 tags and exactly 5 hashtags. Keep all content kid-safe. "
            f"Topic: {topic}\nScript:\n{script}"
        )
        result = await self.llm_service.generate_json(system_prompt, user_prompt)
        return SeoPackage(**result)
