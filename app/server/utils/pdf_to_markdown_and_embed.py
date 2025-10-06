import os
import glob
from docling.datamodel.base_models import InputFormat
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.pipeline_options import PdfPipelineOptions
from google.cloud import storage
from sentence_transformers import SentenceTransformer
from pathlib import Path
from app.server.vectorstore.chroma_client import get_chroma_client
from app.server.vectorstore.store import ChromaStore
from app.server.embeddings.embedder import embedder

# Set up ChromaDB client
chroma_client = get_chroma_client()

# Use a sentence transformer for embeddings


def pdf_to_markdown_pages(pdf_path, output_dir):
    """
    Extract each page from PDF and save as markdown file using docling.
    Returns list of markdown file paths.
    """
    pipeline_options = PdfPipelineOptions(
        generate_page_images=True,
        generate_picture_images=True,
        do_table_structure=True
    )
    pipeline_options.table_structure_options.do_cell_matching = False
    doc_converter = DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)

        }
    )
    doc = doc_converter.convert(pdf_path)
    file_directory = Path(output_dir)
    file_directory.mkdir(parents=True, exist_ok=True)
    markDownDirectory = file_directory / "markdown_pages"
    markDownDirectory.mkdir(parents=True, exist_ok=True)
    for page in doc.document.pages:
        page_md_path = markDownDirectory / f"page_{page}.md"
        # print(page.parsed_page)
        # print(page.predictions)
        doc.document.save_as_markdown(page_md_path,page_no=page)
    with open(file_directory / f"{Path(pdf_path).stem}_confidenceScore.json", "w") as f:
        f.write(str(doc.confidence.model_dump_json()))
    return str(markDownDirectory)



def upload_markdown_files_to_gcs(md_files, bucket_name, gcs_prefix):
    """
    Upload markdown files to GCS bucket under gcs_prefix.
    Returns list of GCS URIs.
    """
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)
    gcs_uris = []
    for md_path in md_files:
        blob_name = os.path.join(gcs_prefix, os.path.basename(md_path))
        blob = bucket.blob(blob_name)
        blob.upload_from_filename(md_path)
        gcs_uris.append(f"gs://{bucket_name}/{blob_name}")
    return gcs_uris

def create_page_embeddings(md_files, collection_name="pdf_pages"):
    """
    Create embeddings for each markdown file and store in persistent ChromaDB using ChromaStore.
    """
    store = ChromaStore(collection_name=collection_name)
    ids = []
    documents = []
    metadatas = []
    embeddings = []
    for md_path in md_files:
        with open(md_path, "r") as f:
            text = f.read()
        embedding = embedder.model.encode(text)
        ids.append(os.path.basename(md_path))
        documents.append(text)
        metadatas.append({"filename": os.path.basename(md_path)})
        embeddings.append(embedding)
    store.add_documents(ids, documents, metadatas, embeddings)
    return store

def create_page_embeddings_from_directory(markdown_dir, collection_name="pdf_pages"):
    """
    Create embeddings for each markdown file in the directory and store in persistent ChromaDB using ChromaStore.
    Returns the ChromaStore instance.
    """
    md_files = glob.glob(os.path.join(markdown_dir, "*.md"))
    return create_page_embeddings(md_files, collection_name)

def query_top_k_chunks(store, query, k=3):
    """
    Query ChromaDB for top-k relevant chunks for the query using ChromaStore.
    """
    query_embedding = embedder.embed_query(query)
    results = store.query(query_embedding, top_k=k)
    return results  # Return full chunk dicts, not just document strings
