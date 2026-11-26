from app.ai.contracts import SubstitutionInput, SubstitutionOutput

class SubstitutionProvider:
    async def get_candidates(self, data: SubstitutionInput) -> SubstitutionOutput:
        # RxNorm terminology alone does not establish therapeutic equivalence.
        # Until a verified clinical reference source is configured, return no
        # candidates rather than rank or invent substitutes.
        return SubstitutionOutput(alternatives=[])
