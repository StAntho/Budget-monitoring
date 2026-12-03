import json, os
from ingestion.creation_document import json_to_docs
from chunking.chunking import chunk_for_doc
import pandas as pd
from dotenv import load_dotenv
from embedding.embedder import embedding
from core.vector_store import Qdrant_vs
from pathlib import Path
import logging

load_dotenv()
logger = logging.getLogger(__name__)

EMBEDDING_MODEL_NAME_ST = os.getenv('ST_EMBEDDING_MODEL')

class ImporterService:

    def __init__(
        self,
        qdrant: Qdrant_vs
    ):
        self.qdrant = qdrant

    def process(self, payload):
        try:
            docs = json_to_docs(payload)
            print("✅ Tous les documents sont bien créés")

            chunks = chunk_for_doc(docs)
            print("✅ Chunks fait")

            vectorstore = self.qdrant.create_vectorestore(
                collection_name="test_embedding"
            )

            add_docs = self.qdrant.add_documents(
                vectorstore,
                chunks
            )

            return add_docs
        except Exception:
            logger.exception("Erreur pendant l'importation des documents")
            raise