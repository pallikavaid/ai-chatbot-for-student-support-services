from src.ingest import chunk


def test_chunks_overlap():
    pieces = chunk("abcdefghij", size=6, overlap=2)
    assert pieces[0] == "abcdef"
    assert pieces[1].startswith("ef")


def test_empty_page():
    assert chunk("") == []