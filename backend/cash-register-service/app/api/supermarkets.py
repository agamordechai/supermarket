"""
Supermarkets API Router

Provides endpoints for supermarket location management including creation, listing,
lookup, updates, and deletion. Each supermarket has both an internal ID and an
external code (e.g., SMKT001) for identification.

Features
--------
- Supermarket CRUD operations
- Lookup by internal ID or external code
- Pagination support
- Location and name management

Notes
-----
All endpoints require a database session via dependency injection. External codes
(supermarket_id) must be unique across all locations.

Examples
--------
Common endpoint patterns::

    GET /api/supermarkets
    GET /api/supermarkets/{supermarket_id}
    GET /api/supermarkets/by-code/{code}
    POST /api/supermarkets
    PUT /api/supermarkets/{supermarket_id}
    DELETE /api/supermarkets/{supermarket_id}
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.models import get_db
from app.schemas import (
    SupermarketCreate,
    SupermarketUpdate,
    SupermarketResponse,
    SupermarketListResponse,
)
from app.services import SupermarketService

router = APIRouter(prefix="/supermarkets", tags=["supermarkets"])


def get_supermarket_service(db: Session = Depends(get_db)) -> SupermarketService:
    """
    Dependency to get supermarket service instance.

    FastAPI dependency that provides a SupermarketService instance configured with
    the current database session.

    Parameters
    ----------
    db : Session
        SQLAlchemy database session provided by FastAPI dependency injection.

    Returns
    -------
    SupermarketService
        A service instance ready to execute supermarket operations.

    Examples
    --------
    This dependency is used internally in endpoint handlers::

        @router.get("/supermarkets")
        def list_supermarkets(service: SupermarketService = Depends(get_supermarket_service)):
            return service.list_supermarkets()
    """
    return SupermarketService(db)


@router.get("", response_model=SupermarketListResponse)
def list_supermarkets(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    service: SupermarketService = Depends(get_supermarket_service),
):
    """
    List all supermarkets with pagination.

    Retrieves a paginated list of all supermarket locations.

    Parameters
    ----------
    skip : int, default=0
        Number of records to skip for pagination. Range: >= 0.
    limit : int, default=100
        Maximum records to return per page. Range: 1-1000.
    service : SupermarketService
        Injected supermarket service instance.

    Returns
    -------
    SupermarketListResponse
        Paginated list response containing:
        - total : int - Total supermarket locations
        - skip : int - Number of skipped records
        - limit : int - Maximum records requested
        - items : list[Supermarket] - Supermarket records for this page

    Examples
    --------
    To list all supermarkets::

        GET /api/supermarkets

    To list with custom pagination::

        GET /api/supermarkets?skip=10&limit=25

    Response::

        {
            "total": 50,
            "skip": 0,
            "limit": 100,
            "items": [
                {
                    "id": 1,
                    "supermarket_id": "SMKT001",
                    "name": "Downtown Store",
                    "location": "123 Main St",
                    "created_at": "2025-01-08T10:00:00",
                    "updated_at": "2025-01-08T10:00:00"
                },
                ...
            ]
        }
    """
    supermarkets, total = service.list_supermarkets(skip=skip, limit=limit)
    return SupermarketListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=supermarkets,
    )


@router.get("/{supermarket_id}", response_model=SupermarketResponse)
def get_supermarket(
    supermarket_id: int,
    service: SupermarketService = Depends(get_supermarket_service),
):
    """
    Get a supermarket by ID.

    Retrieves a single supermarket's complete information by internal ID.

    Parameters
    ----------
    supermarket_id : int
        The internal ID of the supermarket to retrieve.
    service : SupermarketService
        Injected supermarket service instance.

    Returns
    -------
    SupermarketResponse
        Supermarket object with all fields.

    Raises
    ------
    404 Not Found
        If supermarket with given ID does not exist.

    Examples
    --------
    To fetch supermarket details::

        GET /api/supermarkets/3

    Response::

        {
            "id": 3,
            "supermarket_id": "SMKT003",
            "name": "Mall Location",
            "location": "456 Shopping Center",
            "created_at": "2025-01-08T10:00:00",
            "updated_at": "2025-01-08T10:00:00"
        }
    """
    supermarket = service.get_supermarket_by_id(supermarket_id)
    if not supermarket:
        raise HTTPException(status_code=404, detail="Supermarket not found")
    return supermarket


@router.get("/by-code/{code}", response_model=SupermarketResponse)
def get_supermarket_by_code(
    code: str,
    service: SupermarketService = Depends(get_supermarket_service),
):
    """
    Get a supermarket by its external code (e.g., SMKT001).

    Retrieves a supermarket location using its external identifier code.

    Parameters
    ----------
    code : str
        The external code of the supermarket (e.g., 'SMKT001').
    service : SupermarketService
        Injected supermarket service instance.

    Returns
    -------
    SupermarketResponse
        Supermarket object with all fields.

    Raises
    ------
    404 Not Found
        If supermarket with given code does not exist.

    Examples
    --------
    To fetch supermarket by code::

        GET /api/supermarkets/by-code/SMKT001

    Response::

        {
            "id": 1,
            "supermarket_id": "SMKT001",
            "name": "Downtown Store",
            "location": "123 Main St",
            "created_at": "2025-01-08T10:00:00",
            "updated_at": "2025-01-08T10:00:00"
        }
    """
    supermarket = service.get_supermarket_by_code(code)
    if not supermarket:
        raise HTTPException(status_code=404, detail="Supermarket not found")
    return supermarket


@router.post("", response_model=SupermarketResponse, status_code=201)
def create_supermarket(
    supermarket_in: SupermarketCreate,
    service: SupermarketService = Depends(get_supermarket_service),
):
    """
    Create a new supermarket.

    Creates a new supermarket location with a unique external code.

    Parameters
    ----------
    supermarket_in : SupermarketCreate
        Supermarket creation data:
        - supermarket_id : str - External code (must be unique, e.g., 'SMKT001')
        - name : str - Store name
        - location : str, optional - Physical location/address

    Returns
    -------
    SupermarketResponse
        The created supermarket object with all fields populated.

    Raises
    ------
    400 Bad Request
        If external code already exists.
    422 Unprocessable Entity
        If request body validation fails.

    Examples
    --------
    To create a new supermarket::

        POST /api/supermarkets
        {
            "supermarket_id": "SMKT001",
            "name": "Downtown Store",
            "location": "123 Main St"
        }

    Response (201 Created)::

        {
            "id": 1,
            "supermarket_id": "SMKT001",
            "name": "Downtown Store",
            "location": "123 Main St",
            "created_at": "2025-01-10T10:00:00",
            "updated_at": "2025-01-10T10:00:00"
        }
    """
    try:
        supermarket = service.create_supermarket(supermarket_in)
        return supermarket
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{supermarket_id}", response_model=SupermarketResponse)
def update_supermarket(
    supermarket_id: int,
    supermarket_in: SupermarketUpdate,
    service: SupermarketService = Depends(get_supermarket_service),
):
    """
    Update a supermarket.

    Updates one or more supermarket fields. Only provided fields are updated
    (partial updates).

    Parameters
    ----------
    supermarket_id : int
        The ID of the supermarket to update.
    supermarket_in : SupermarketUpdate
        Update data with fields to change. All fields are optional.

    Returns
    -------
    SupermarketResponse
        The updated supermarket object.

    Raises
    ------
    404 Not Found
        If supermarket with given ID does not exist.

    Examples
    --------
    To update a supermarket's name::

        PUT /api/supermarkets/3
        {
            "name": "New Store Name"
        }

    Response::

        {
            "id": 3,
            "supermarket_id": "SMKT003",
            "name": "New Store Name",
            "location": "456 Shopping Center",
            "created_at": "2025-01-08T10:00:00",
            "updated_at": "2025-01-10T15:30:00"
        }
    """
    supermarket = service.update_supermarket(supermarket_id, supermarket_in)
    if not supermarket:
        raise HTTPException(status_code=404, detail="Supermarket not found")
    return supermarket


@router.delete("/{supermarket_id}", status_code=204)
def delete_supermarket(
    supermarket_id: int,
    service: SupermarketService = Depends(get_supermarket_service),
):
    """
    Delete a supermarket.

    Permanently removes a supermarket location from the database.

    Parameters
    ----------
    supermarket_id : int
        The ID of the supermarket to delete.

    Raises
    ------
    404 Not Found
        If supermarket with given ID does not exist.

    Returns
    -------
    None
        No content returned on successful deletion (status 204).

    Examples
    --------
    To delete a supermarket::

        DELETE /api/supermarkets/3

    Response (204 No Content)::

        (empty response body)
    """
    if not service.delete_supermarket(supermarket_id):
        raise HTTPException(status_code=404, detail="Supermarket not found")
    return None

