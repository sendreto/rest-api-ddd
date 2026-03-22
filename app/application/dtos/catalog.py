from pydantic import BaseModel


class Link(BaseModel):
    rel: str
    href: str
    method: str


class CategoryBase(BaseModel):
    name: str


class CategoryResponse(CategoryBase):
    id: int
    links: list[Link] = []

    class Config:
        from_attributes = True


class MovieBase(BaseModel):
    title: str
    description: str | None = None
    release_year: int | None = None


class MovieCreate(MovieBase):
    category_ids: list[int] = []


class MovieUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    release_year: int | None = None
    category_ids: list[int] | None = None


class MovieResponse(MovieBase):
    id: int
    categories: list[CategoryResponse] = []
    links: list[Link] = []

    class Config:
        from_attributes = True


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: str | None = None
