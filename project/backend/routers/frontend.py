"""Frontend dashboard and SPA client-side fallback router."""

from typing import Any
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse
from utils import DIST_DIR, FRONTEND_DIR, get_index_html_response

router = APIRouter(tags=["Frontend"])


# root dashboard endpoint
@router.api_route("/", methods=["GET", "HEAD"], response_class=HTMLResponse)
async def root_dashboard() -> HTMLResponse:
    """Serve the root dashboard HTML page.

    Purpose:
        Returns the main dashboard view, loading either the production built React
        assets (frontend/dist/index.html) or a fallback HTML page.

    Steps:
        1. Check if built frontend dist/index.html or static index.html exists.
        2. Read HTML content with cache-control headers.
        3. If no file exists, return default status HTML.

    Returns:
        HTMLResponse: Rendered HTML content for the root dashboard.

    Raises:
        None.
    """
    return get_index_html_response()


# serve open graph preview image directly before SPA fallback
@router.api_route("/og.png", methods=["GET", "HEAD"])
async def og_image() -> FileResponse:
    """Serve the 1200x627 Open Graph preview image for social crawlers."""
    dist_file = DIST_DIR / "og.png"
    public_file = FRONTEND_DIR / "public" / "og.png"
    image_path = dist_file if dist_file.exists() else public_file
    if not image_path.exists():
        raise HTTPException(status_code=404, detail="og.png not found")
    return FileResponse(path=image_path, media_type="image/png")


# serve robots.txt directly before SPA fallback
@router.api_route("/robots.txt", methods=["GET", "HEAD"])
async def robots_txt() -> FileResponse:
    """Serve robots.txt allowing all crawlers."""
    dist_file = DIST_DIR / "robots.txt"
    public_file = FRONTEND_DIR / "public" / "robots.txt"
    robots_path = dist_file if dist_file.exists() else public_file
    if not robots_path.exists():
        raise HTTPException(status_code=404, detail="robots.txt not found")
    return FileResponse(path=robots_path, media_type="text/plain")


# client-side routing fallback for React SPA
@router.get("/{full_path:path}", response_class=HTMLResponse)
async def spa_fallback(full_path: str, request: Request) -> Any:
    """Catch-all route handler supporting client-side routing for the React SPA.

    Purpose:
        Serves the frontend single-page application for unmatched paths while ensuring
        reserved API prefixes are not accidentally shadowed.

    Steps:
        1. Check if the requested path starts with any reserved API, doc, or static prefix
           (health, linkedin, slack, posts, docs, redoc, openapi.json, assets, static).
        2. If path is a reserved route that was not matched by previous routers, raise HTTP 404.
        3. Otherwise, return index.html to allow client-side routing to handle the URL.

    Returns:
        Any: HTMLResponse containing the application entry point.

    Raises:
        HTTPException: 404 Not Found for unmatched paths under reserved API prefixes.
    """
    if full_path.startswith(("health", "linkedin", "slack", "posts", "docs", "redoc", "openapi.json", "assets", "static")):
        raise HTTPException(status_code=404, detail="Not found")
    return get_index_html_response()
