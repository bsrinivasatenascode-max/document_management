import logging

logger = logging.getLogger(__name__)

def log_approval(document_id: int, admin_id: int):
    logger.info(f"Document {document_id} was approved by admin {admin_id}")