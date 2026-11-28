# server.py
# The new way to start Baousala:   py -m streamlit run server.py
#
# Why this file exists: to keep students signed in, the browser must store the session code in an httpOnly cookie
# (JavaScript can't read those, so a bad script can't steal them). Only an HTTP *response* can create such a cookie,
# and Streamlit pages talk to the browser through a websocket, not HTTP responses. So we wrap the app in st.App and
# add three tiny web addresses ("routes") that the browser calls in the background:
#
#   POST /api/session/start     body {"code": <one-time handoff code>}  -> sets the cookie (right after login)
#   POST /api/session/refresh   uses the cookie                          -> pushes the 30 days further (each visit)
#   POST /api/session/end       uses the cookie                          -> ends the session and deletes the cookie
#
# Everything else (pages, login screens) is still app.py, exactly as before.
# Starting app.py directly still works, but then nobody stays signed in after a refresh (the login screen warns).

from urllib.parse import urlparse

import streamlit as st
from starlette.responses import JSONResponse
from starlette.routing import Route

import accounts

COOKIE_SECONDS = accounts.SESSION_DAYS * 24 * 3600


def _from_our_page(request):
    """Only accept calls made by Baousala's own page: JSON body, and (if the browser says) the same website.
    This stops another website from making a visitor's browser call these routes (CSRF)."""
    if not request.headers.get("content-type", "").startswith("application/json"):
        return False
    origin = request.headers.get("origin")
    return origin is None or urlparse(origin).netloc == request.headers.get("host")


def _put_cookie(response, request, session_code):
    response.set_cookie(
        accounts.COOKIE_NAME, session_code,
        max_age=COOKIE_SECONDS,                    # the browser forgets it after 30 days without a refresh
        path="/",
        httponly=True,                             # JavaScript can't read it
        samesite="lax",                            # not sent when another website posts to us
        secure=request.url.scheme == "https",      # https only, whenever the app runs in https
    )


def _remove_cookie(response, request):
    response.delete_cookie(accounts.COOKIE_NAME, path="/", httponly=True, samesite="lax",
                           secure=request.url.scheme == "https")


async def start_session(request):
    if not _from_our_page(request):
        return JSONResponse({"ok": False}, status_code=403)
    try:
        handoff = (await request.json()).get("code", "")
    except ValueError:
        handoff = ""
    session_code = accounts.use_handoff(handoff)
    if not session_code:
        return JSONResponse({"ok": False}, status_code=400)
    response = JSONResponse({"ok": True})
    _put_cookie(response, request, session_code)
    return response


async def refresh_session(request):
    if not _from_our_page(request):
        return JSONResponse({"ok": False}, status_code=403)
    session_code = request.cookies.get(accounts.COOKIE_NAME)
    response = JSONResponse({"ok": bool(session_code)})
    if session_code and accounts.check_session(session_code):     # valid: 30 more days, on the server AND the cookie
        _put_cookie(response, request, session_code)
    else:
        _remove_cookie(response, request)
    return response


async def end_session(request):
    if not _from_our_page(request):
        return JSONResponse({"ok": False}, status_code=403)
    session_code = request.cookies.get(accounts.COOKIE_NAME)
    if session_code:
        accounts.end_session(session_code)
    response = JSONResponse({"ok": True})
    _remove_cookie(response, request)
    return response


app = st.App("app.py", routes=[
    Route("/api/session/start", start_session, methods=["POST"]),
    Route("/api/session/refresh", refresh_session, methods=["POST"]),
    Route("/api/session/end", end_session, methods=["POST"]),
])
