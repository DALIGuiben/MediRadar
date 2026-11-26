from app.ai.contracts import PublicSignalInput, PublicSignalOutput
from app.ai.llm_service import analyze_community_text

class PublicSignalAnalyzer:
    async def analyze(self, data: PublicSignalInput) -> PublicSignalOutput:
        extracted = await analyze_community_text(data.text)
        # This boundary has no database/catalogue resolver. Never manufacture
        # medicine IDs or normalized shortage signals from an extracted string.
        mentions = [extracted.medicine_mention] if extracted and extracted.medicine_mention else []
        availability = ("unavailable" if extracted.intent == "NEED" else
                        "available" if extracted.intent == "Available" else None) if extracted else None
        return PublicSignalOutput(medicine_mentions=mentions, signals=[], confidence=None,
                                  availability_information=availability)
