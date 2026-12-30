CHAR_LABELS = {
    " ": "spaces",
    "#": "hash (#)",
    "\\": "backslash (\\)",
    ",": "comma (,)",
    "%": "percent sign (%)",
    "?": "question mark (?)",
}

def normalize_path(path: str) -> str:
    """ Guarantees that path parameter starts with / and doesn't ends with /

        Parameters:
        path (str): Endpoint's path (URL)

        Return:
        path (str): Endpoint's normalized path 
    """
    if not path.startswith("/"):
        path = "/" + path
    if len(path) > 1 and path.endswith("/"):
        path = path.rstrip("/")
    return path


def validate_request_parts(value: str, part_name: str = "Value") -> None:
    """

    """
    for ch in value:
        if not ch.isprintable():
            raise ValueError(
                f"{part_name} can't contain control or non-printable characters"
            )
        if label := CHAR_LABELS.get(ch):
            raise ValueError(
                f"{part_name} can't contain {label}"
            )

def prepare_mock_path(value: str) -> str:
    """
    
    """
    raw_path, sep, query = value.partition("?")
    
    normalized_path = normalize_path(raw_path)
    validate_request_parts(normalized_path, "Path")
    
    if sep and not query:
        raise ValueError("Query string is empty")
    validate_request_parts(query, "Query-string")
    
    return f"{normalized_path}?{query}" if sep else normalized_path
