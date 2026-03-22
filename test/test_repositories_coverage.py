import pytest
from unittest.mock import AsyncMock, MagicMock
from app.infrastructure.repositories.user_repository_impl import SQLAlchemyUserRepository
from app.infrastructure.repositories.catalog_repository_impl import SQLAlchemyCategoryRepository, SQLAlchemyMovieRepository
from app.domain.entities.user import User as DomainUser
from app.domain.entities.catalog import Category as DomainCategory, Movie as DomainMovie
from app.infrastructure.orm.user import User as ORMUser
from app.infrastructure.orm.catalog import Category as ORMCategory, Movie as ORMMovie

@pytest.fixture
def mock_session():
    session = AsyncMock()
    return session

@pytest.mark.asyncio
async def test_user_repository(mock_session):
    repo = SQLAlchemyUserRepository(mock_session)
    
    # get_by_id found
    mock_result = MagicMock()
    mock_orm = ORMUser(id=1, username="test", hashed_password="h", is_active=True)
    mock_result.scalars.return_value.first.return_value = mock_orm
    mock_session.execute.return_value = mock_result
    
    user = await repo.get_by_id(1)
    assert user.id == 1
    
    # get_by_id not found
    mock_result.scalars.return_value.first.return_value = None
    userNone = await repo.get_by_id(99)
    assert userNone is None
    
    # get_by_username found
    mock_result.scalars.return_value.first.return_value = mock_orm
    user_un = await repo.get_by_username("test")
    assert user_un.username == "test"
    
    # get_by_username not found
    mock_result.scalars.return_value.first.return_value = None
    user_unNone = await repo.get_by_username("xx")
    assert user_unNone is None
    
    # create
    dom_user = DomainUser(username="test2", hashed_password="pw")
    created = await repo.create(dom_user)
    assert created.username == "test2"
    
    # delete
    mock_result.scalars.return_value.first.return_value = mock_orm
    dom_user_del = DomainUser(id=1, username="x", hashed_password="y")
    await repo.delete(dom_user_del)
    
    # delete not found
    mock_result.scalars.return_value.first.return_value = None
    await repo.delete(dom_user_del)


@pytest.mark.asyncio
async def test_category_repository(mock_session):
    repo = SQLAlchemyCategoryRepository(mock_session)
    
    mock_result = MagicMock()
    mock_orm = ORMCategory(id=1, name="cat")
    mock_result.scalars.return_value.all.return_value = [mock_orm]
    mock_result.scalars.return_value.first.return_value = mock_orm
    mock_session.execute.return_value = mock_result
    
    # get_all
    cats = await repo.get_all()
    assert len(cats) == 1
    
    # get_by_id
    cat = await repo.get_by_id(1)
    assert cat.id == 1
    
    mock_result.scalars.return_value.first.return_value = None
    assert await repo.get_by_id(99) is None
    
    # get_by_ids
    mock_result.scalars.return_value.all.return_value = [mock_orm]
    cats = await repo.get_by_ids([1])
    assert len(cats) == 1
    
    # create
    dom = DomainCategory(name="new")
    c = await repo.create(dom)
    assert c.name == "new"
    
    # update
    mock_result.scalars.return_value.first.return_value = mock_orm
    dom_upd = DomainCategory(id=1, name="upd")
    u = await repo.update(dom_upd)
    assert u.name == "upd"
    
    # update not found
    mock_result.scalars.return_value.first.return_value = None
    with pytest.raises(ValueError):
        await repo.update(dom_upd)
        
    # delete
    mock_result.scalars.return_value.first.return_value = mock_orm
    await repo.delete(dom_upd)
    
    # delete not found
    mock_result.scalars.return_value.first.return_value = None
    await repo.delete(dom_upd)


@pytest.mark.asyncio
async def test_movie_repository(mock_session):
    repo = SQLAlchemyMovieRepository(mock_session)
    
    mock_result = MagicMock()
    mock_orm_cat = ORMCategory(id=1, name="cat")
    mock_orm = ORMMovie(id=1, title="M", description="D", release_year=2021)
    mock_orm.categories = [mock_orm_cat]
    
    mock_result.scalars.return_value.all.return_value = [mock_orm]
    mock_result.scalars.return_value.first.return_value = mock_orm
    mock_session.execute.return_value = mock_result
    
    # get_all
    movs = await repo.get_all()
    assert len(movs) == 1
    
    # get_by_id
    m = await repo.get_by_id(1)
    assert m.id == 1
    
    mock_result.scalars.return_value.first.return_value = None
    assert await repo.get_by_id(99) is None
    
    # create
    dom = DomainMovie(title="M", description="D", release_year=2020)
    dom.categories = [DomainCategory(id=1, name="cat")]
    mock_result.scalars.return_value.all.return_value = [mock_orm_cat]
    c = await repo.create(dom)
    assert c.title == "M"
    
    dom_no_cat = DomainMovie(title="M2", description="D", release_year=2020)
    c2 = await repo.create(dom_no_cat)
    assert c2.title == "M2"
    
    # update
    mock_result.scalars.return_value.first.return_value = mock_orm
    dom_upd = DomainMovie(id=1, title="upd", description="D", release_year=2020)
    dom_upd.categories = [DomainCategory(id=1, name="cat")]
    u = await repo.update(dom_upd)
    assert u.title == "upd"
    
    dom_upd2 = DomainMovie(id=1, title="upd2", description="D", release_year=2020)
    u2 = await repo.update(dom_upd2)
    assert u2.title == "upd2"
    
    mock_result.scalars.return_value.first.return_value = None
    with pytest.raises(ValueError):
        await repo.update(dom_upd)
        
    # delete
    mock_result.scalars.return_value.first.return_value = mock_orm
    await repo.delete(dom_upd)
    
    mock_result.scalars.return_value.first.return_value = None
    await repo.delete(dom_upd)
    
    # add to watchlist
    await repo.add_to_watchlist(1, 1)

