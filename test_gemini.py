import os
from google import genai
from dotenv import load_dotenv
from app.server.utils.pdf_to_markdown_and_embed import (
    pdf_to_markdown_pages,
    create_page_embeddings_from_directory,
    query_top_k_chunks
)

load_dotenv()
client = genai.Client(vertexai=True, api_key=os.getenv("API_KEY"))

pdf_path = "/home/pratik/publicProjects/portfolio-dash-app/data/Resume_2025-2.pdf"
output_dir = "/home/pratik/publicProjects/portfolio-dash-app/data/pdf_md_pages"

# Step 1: Extract PDF pages as markdown files
md_dir = pdf_to_markdown_pages(pdf_path, output_dir)

# Step 2: Create page-level embeddings and store in ChromaDB
collection = create_page_embeddings_from_directory(md_dir)

# Step 3: Query for top-k relevant chunks
query = "Summarize the following resume in a concise manner, highlighting key skills and experiences. And role he might fit into if I want to hire him."
top_k_chunks = query_top_k_chunks(collection, query, k=3)

# Step 4: Pass top-k chunks as context to Gemini
model = "gemini-2.5-flash-lite"
response = client.models.generate_content(
    model=model,
    contents=[
        query,
        *top_k_chunks,
    ],
)
print(response.text, end="")
