from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field

class PackSize(BaseModel):
    value: str = ""
    unit: str = ""

class AttributeValue(BaseModel):
    attribute: str
    value: str

class ProductSpecifications(BaseModel):
    pack_size: PackSize = Field(default_factory=PackSize)
    application_area: List[str] = Field(default_factory=list)
    packaging_type: str = ""
    packaging_material: List[str] = Field(default_factory=list)
    other: List[AttributeValue] = Field(default_factory=list)

class VariantAttributes(BaseModel):
    shade: List[str] = Field(default_factory=list)
    flavour: List[str] = Field(default_factory=list)
    fragrance: List[str] = Field(default_factory=list)
    other: List[str] = Field(default_factory=list)

class Weight(BaseModel):
    value: str = ""
    unit: str = ""

class Dimensions(BaseModel):
    height: str = ""
    width: str = ""
    depth: str = ""
    unit: str = ""

class ServingSize(BaseModel):
    value: str = ""
    unit: str = ""

class NutritionalInformation(BaseModel):
    serving_size: ServingSize = Field(default_factory=ServingSize)
    per_100g: Dict[str, float] = Field(default_factory=dict)
    per_serving: Dict[str, float] = Field(default_factory=dict)

class EnrichedProduct(BaseModel):
    article_id: int
    online_name: str = ""
    short_description: str = ""
    long_description: str = ""
    ingredient_information: Optional[List[str]] = None
    storage_instructions: Optional[List[str]] = None
    variant_attributes: Optional[VariantAttributes] = None
    product_specifications: Optional[ProductSpecifications] = None
    weight: Optional[Weight] = None
    dimensions: Optional[Dimensions] = None
    nutritional_information: Optional[NutritionalInformation] = None
