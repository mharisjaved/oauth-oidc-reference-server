from fastapi import APIRouter, Request, Response
from fastapi.concurrency import run_in_threadpool
from urllib.parse import urlencode
from authlete.api.authlete_api_impl import AuthleteApiImpl
from authlete.conf.authlete_ini_configuration import AuthleteIniConfiguration
from authlete.dto.authorization_request import AuthorizationRequest
from authlete.dto.authorization_fail_request import AuthorizationFailRequest
from authlete.dto.authorization_fail_reason import AuthorizationFailReason
from fastapi.templating import Jinja2Templates

router = APIRouter()
conf = AuthleteIniConfiguration("authlete.properties")
authlete_api = AuthleteApiImpl(conf)

templates = Jinja2Templates(directory="templates")

# RFC 6749: MUST support GET and POST
@router.api_route("/api/authorization", methods=["GET", "POST"])
async def authorization_endpoint(request: Request):
    """
    Complete Action Dispatcher for the Authorization Endpoint.
    """
    # 1. Extract Parameters (Handle both GET query and POST form)
    if request.method == "GET":
        parameters = request.url.query
    else:
        form_data = await request.form()
        parameters = urlencode(form_data) # Convert form to URL-encoded string

    # 2. Call Authlete
    authlete_req = AuthorizationRequest()
    authlete_req.parameters = parameters
    authlete_res = await run_in_threadpool(authlete_api.authorization, authlete_req)

    # In authlete-python, the action is an Enum. We get its name.
    action = authlete_res.action.name if hasattr(authlete_res.action, 'name') else str(authlete_res.action)

    if action == "NO_INTERACTION":
        # Client requested prompt=none, but user is not logged in.
        # Authlete generates the answer with the error for the client.
        fail_request = AuthorizationFailRequest()
        fail_request.ticket = authlete_res.ticket
        fail_request.reason = AuthorizationFailReason.NOT_LOGGED_IN
        authlete_res = await run_in_threadpool(authlete_api.authorizationFail, fail_request)
        action = authlete_res.action.name if hasattr(authlete_res.action, 'name') else str(authlete_res.action)

    # 3. The Complete Action Switch (Mirroring Java Reference)
    if action == "BAD_REQUEST":
        return Response(
            content=authlete_res.responseContent,
            status_code=400,
            media_type="application/json",
            headers={"Cache-Control": "no-store", "Pragma": "no-cache"}
        )
        
    elif action == "INTERACTION":
        # TODO: Phase 2 - Render Jinja2 Login Form, save ticket to session
        return templates.TemplateResponse(
            "authorization.html",
            {
                "request": request,
                "ticket": authlete_res.ticket,
                "client": authlete_res.client,
                "scopes": authlete_res.scopes
            },
            # RFC 6749 section 10.13: no other site may show this page in a frame
            headers={"X-Frame-Options": "DENY", "Content-Security-Policy": "frame-ancestors 'none'"}
        )
        
    elif action == "LOCATION":
        # 302 Redirect back to the client application
        return Response(
            status_code=302,
            headers={"Location": authlete_res.responseContent, "Cache-Control": "no-store"}
        )
        
    elif action == "FORM":
        # The same for a client that asked for response_mode=form_post
        return Response(
            content=authlete_res.responseContent,
            status_code=200,
            media_type="text/html;charset=UTF-8",
            headers={"Cache-Control": "no-store"}
        )
        
    else: # INTERNAL_SERVER_ERROR
        return Response(
            content=authlete_res.responseContent,
            status_code=500,
            media_type="application/json"
        )