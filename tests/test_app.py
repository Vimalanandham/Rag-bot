from medical_rag_bot import chunk_overlap, load_documents_from_folder


def test_chunk_overlap_returns_chunks():
    text = "a" * 1000
    chunks = chunk_overlap(text, chunk_size=300, overlap=60)
    assert chunks
    assert len(chunks) > 1


def test_load_documents_from_folder_reads_markdown_files(tmp_path):
    (tmp_path / "one.md").write_text("hello", encoding="utf-8")
    (tmp_path / "two.md").write_text("world", encoding="utf-8")

    docs = load_documents_from_folder(str(tmp_path))

    assert docs["one"] == "hello"
    assert docs["two"] == "world"
