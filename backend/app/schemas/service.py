from pydantic import BaseModel, ConfigDict


class ServicePublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    price: str
    term: str
    description: str
