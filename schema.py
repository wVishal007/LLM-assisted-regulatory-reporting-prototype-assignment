from pydantic import BaseModel
from typing import List, Optional

class CorepField(BaseModel):
    row: str                     # e.g. "010"
    name: str                    # e.g. "CET1 capital"
    value: str                   # string to preserve formatting
    rule_reference: str          # e.g. "Article 26(1)(a) CRR"

class CorepOutput(BaseModel):
    template: str
    fields: List[CorepField]
    justification: Optional[str] = ""

class CorepResponse(BaseModel):
    corep_output: CorepOutput
    rules_used: List[str]        # aggregated unique rule references
    warnings: List[str]