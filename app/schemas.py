from pydantic import BaseModel, ConfigDict


class MetroOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    cbsa_code: str
    name: str
    state: str


class MetroPage(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[MetroOut]