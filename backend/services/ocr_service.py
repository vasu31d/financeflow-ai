from abc import ABC, abstractmethod
import os
from pypdf import PdfReader
from utils.logger import logger


class OCRService(ABC):
    @abstractmethod
    def extract_text(self, file_path: str) -> str:
        pass


class MockOCRService(OCRService):

    def extract_text(self, file_path: str) -> str:
        logger.info(f"[MockOCRService] Reading PDF: {file_path}")

        try:
            reader = PdfReader(file_path)

            text = ""

            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

            logger.info("PDF text extracted successfully.")

            return text

        except Exception as e:
            logger.error(f"PDF extraction failed: {e}")

            return ""


class PaddleOCRService(OCRService):
    def __init__(self):
        self.initialized = False

        try:
            from paddleocr import PaddleOCR

            self.ocr = PaddleOCR(
                use_angle_cls=True,
                lang="en",
                )

            self.initialized = True
            logger.info("PaddleOCR initialized successfully.")

        except Exception as e:
            logger.warning(f"PaddleOCR unavailable: {e}")

    def extract_text(self, file_path: str) -> str:

        ext = os.path.splitext(file_path)[1].lower()

        # ---------- PDF ----------
        if ext == ".pdf":

            # First try PyPDF
            try:
                reader = PdfReader(file_path)

                text = ""

                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"

                if text.strip():
                    logger.info("Extracted PDF using PyPDF.")
                    return text

            except Exception as e:
                logger.warning(f"PyPDF failed: {e}")

            # If PDF has no selectable text, use OCR
            if self.initialized:

                logger.info("Running PaddleOCR on scanned PDF.")

                try:
                    result = self.ocr.ocr(file_path, cls=True)

                    lines = []

                    for page in result:
                        for line in page:
                            lines.append(line[1][0])

                    return "\n".join(lines)

                except Exception as e:
                    logger.error(e)

            return MockOCRService().extract_text(file_path)

        # ---------- Images ----------

        if self.initialized:

            result = self.ocr.ocr(file_path, cls=True)

            lines = []

            for line in result[0]:
                lines.append(line[1][0])

            return "\n".join(lines)

        return MockOCRService().extract_text(file_path)


def get_ocr_service():

    if os.getenv("USE_MOCK_OCR", "false").lower() == "true":
        return MockOCRService()

    return PaddleOCRService()