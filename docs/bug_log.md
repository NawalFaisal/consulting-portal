# Bug Log

Consulting Portal — CPSC 3720 — Nawal Mohamuud

| ID | Date | Severity | Status | Summary |
|---|---|---|---|---|
| BUG-01 | 6 Dec 2026 | Major | Fixed | Site root returned 404 while the API was live |
| BUG-02 | 7 Dec 2026 | Major | Open | API accepts an invalid email address on an inquiry |
| BUG-03 | 7 Dec 2026 | Minor | Open | API accepts an inquiry with every field empty |

---

## BUG-01. Site root returned 404 while the API was live

**Found.** 6 December 2026, manual testing.

**Symptom.** With uvicorn running and all 18 tests passing, GET / returned
{"detail":"Not Found"} in the browser. The server log showed 404 Not Found for /,
with no error raised anywhere.

**Cause.** static/ was empty. StaticFiles was mounted correctly but had no
index.html to serve, so the application had a working API and no entry point.

**Fix.** Built the four HTML pages, the stylesheet and the page scripts.
StaticFiles reads from disk per request, so no restart was needed.

**Note.** The test suite could not have caught this. Every API test passes against
a system with no frontend at all, which is a limitation of testing only through
TestClient.

---

## BUG-02. API accepts an invalid email address on an inquiry

**Found.** 7 December 2026, exploratory testing with curl against the running server.

**Symptom.** Posting an inquiry with "email": "not-an-email" is accepted and stored.

    $ curl -s -w "\nHTTP %{http_code}\n" -X POST http://127.0.0.1:8000/inquiries \
        -H "Content-Type: application/json" \
        -d '{"company_name":"Acme","contact_name":"Jane",
             "email":"not-an-email","message":"hello"}'

    {"id":2,"company_name":"Acme","contact_name":"Jane",
     "email":"not-an-email","message":"hello","status":"New",
     "created_at":"2026-12-07T08:31:41.643022"}
    HTTP 201

**Cause.** InquiryCreate.email is typed as a plain str, so Pydantic checks that the
value is a string and nothing further. The inquiry form enforces a valid address
through type="email" in the browser, which means validation exists at the interface
layer but not at the API. Any client that posts directly to the endpoint bypasses it.

**Impact.** An inquiry arrives on the dashboard that Amal cannot reply to. Since the
stated purpose of the system is that leads stop getting lost, a lead stored with an
unreachable address defeats FR2.

**Fix (not applied).** Type the field as EmailStr in app/schemas.py and add
email-validator to requirements.txt. Pydantic then returns 422 before the route is
reached, matching the behaviour already in place for missing fields.

**Status.** Open. Carried into Section 7 as a known limitation.

---

## BUG-03. API accepts an inquiry with every field empty

**Found.** 7 December 2026, exploratory testing with curl.

**Symptom.** Posting an inquiry with every string field set to "" is accepted and
stored as a row with an ID.

    $ curl -s -w "\nHTTP %{http_code}\n" -X POST http://127.0.0.1:8000/inquiries \
        -H "Content-Type: application/json" \
        -d '{"company_name":"","contact_name":"","email":"","message":""}'

    {"id":3,"company_name":"","contact_name":"","email":"","message":"",
     "status":"New","created_at":"2026-12-07T08:31:59.490774"}
    HTTP 201

**Cause.** Same root cause as BUG-02. The fields are bare str with no min_length,
and an empty string is a valid string. The form marks all four inputs required, so
the browser blocks this and the API does not.

**Impact.** Blank rows appear in the admin dashboard with no company, no contact and
no message, and nothing distinguishes them from real inquiries except their emptiness.

**Fix (not applied).** Add Field(min_length=1) to the four string fields in
InquiryCreate.

**Status.** Open. Carried into Section 7 as a known limitation.

---

## Design note. Static mount ordering

Not a defect, recorded because the failure mode is silent.

StaticFiles is mounted at /, which matches every path, and FastAPI resolves routes in
registration order. If the mount were registered before include_router, the static
handler would claim /services, /inquiries and every other endpoint, and the API would
return 404 for routes that exist in the source. Nothing errors and the routes look
correct in the code.

The mount is registered last in main.py for this reason.

---