@"
# APIs

An API (Application Programming Interface) is a defined way for one program to request data or actions from another, without knowing how the other program works inside.

Web APIs usually send requests over HTTP and return data as JSON, using methods such as GET to read data and POST to create it.

APIs are commonly protected with API keys or OAuth tokens, and should validate every input because they are a frequent target for attacks.
"@ | Set-Content -Encoding ascii data\documents\api.md