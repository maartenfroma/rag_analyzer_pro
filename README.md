RAG ANALYZER PRO
================

1. Start Application
--------------------
- Start Docker Compose
- Start PostgreSQL
- Start Streamlit

2. Upload Document
------------------
Supported file types:
- PDF
- DOCX
- CSV
- XLSX
- PPTX
- MP3
- WAV
- MP4

3. Processing
-------------
ProcessorFactory automatically selects the appropriate processor.

Example:
PDF -> PdfProcessor
CSV -> CsvProcessor
DOCX -> DocxProcessor

4. Chunking
-----------
The document is split into chunks.

Settings:
- chunk_size = 1000
- chunk_overlap = 200

5. Embeddings
-------------
Model:
models/gemini-embedding-001

6. ChromaDB
-----------
Chunks are stored in:

chroma_db/

7. PostgreSQL
-------------
Documents table:

- id
- file_name
- file_size
- chunk_count
- uploaded_at
- embedding_model
- status

Chat_history table:

- id
- question
- answer
- created_at

8. Ask a Question
-----------------
RAG Engine:

Question
↓
Retriever
↓
Gemini
↓
Answer

9. Export
---------
Available:

- JSON
- Excel
- PDF

PDF includes:

- document name
- file size
- chunk count
- questions
- answers
- metadata

10. Future Enhancements
-----------------------
- Dashboard
- Analytics
- Login system
- Django portal
- Client management
- Metadata filtering