"""Small SQLAlchemy adapter for PostgreSQL's vector extension type."""
import json
from sqlalchemy.types import UserDefinedType, Float

class Vector(UserDefinedType):
    cache_ok = True
    class comparator_factory(UserDefinedType.Comparator):
        def cosine_distance(self, other):
            return self.expr.op("<=>", return_type=Float)(other)
    def __init__(self, dimensions: int):
        self.dimensions = dimensions
    def get_col_spec(self, **kw):
        return f"VECTOR({self.dimensions})"
    def bind_processor(self, dialect):
        def process(value):
            if value is None: return None
            if len(value) != self.dimensions: raise ValueError("Embedding dimension mismatch")
            return "[" + ",".join(format(float(x), ".9g") for x in value) + "]"
        return process
    def result_processor(self, dialect, coltype):
        def process(value):
            if value is None: return None
            return json.loads(value)
        return process
