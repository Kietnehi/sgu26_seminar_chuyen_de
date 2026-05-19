from urllib.parse import quote, unquote

def normalize_uri(uri: str) -> str:
    """Auto-encode special characters (e.g. @ # ? in passwords) in a database URI."""
    if not uri:
        return uri
    proto_end = uri.find('://')
    if proto_end == -1:
        return uri
    scheme = uri[:proto_end]
    rest = uri[proto_end + 3:]

    # The last '@' separates credentials from host
    at_positions = [i for i, c in enumerate(rest) if c == '@']
    if not at_positions:
        return uri

    last_at = at_positions[-1]
    auth = rest[:last_at]
    host_path = rest[last_at + 1:]

    colon_pos = auth.find(':')
    if colon_pos == -1:
        return f"{scheme}://{quote(unquote(auth), safe='')}@{host_path}"

    raw_user = auth[:colon_pos]
    raw_pass = auth[colon_pos + 1:]

    # Decode first to avoid double-encoding, then re-encode
    user_encoded = quote(unquote(raw_user), safe='')
    pass_encoded = quote(unquote(raw_pass), safe='')

    return f"{scheme}://{user_encoded}:{pass_encoded}@{host_path}"
