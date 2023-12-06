import pytesseract
import cv2
import base64
import numpy as np
import time
from ..utils import image_utils as ImgUtils
from datetime import datetime
from .ocr_mrz_service import OcrMrzService
from dst_ekyc_s3.service.s3_storage_service import S3StorageService
import logging
logger = logging.getLogger("dst-ekyc-mrz")
# pytesseract.pytesseract.tesseract_cmd = '/usr/local/tesseract-5.3.2/bin/tesseract'

class OcrService:

    bucket_id = "MRZ"

    def __init__(self, image):
        self.image = image
        self.storageService = S3StorageService()

    def perform_tesseract_ocr(self, language='eng'):
        image_data = base64.b64decode(self.image)
        image_array = np.frombuffer(image_data, np.uint8)
        image_cv = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
        try:
            current_timestamp = time.time()
            formatted_time = datetime.fromtimestamp(current_timestamp).strftime('%Y_%m_%d_%H_%M_%S')
            self.storageService.put_object(self.image, self.bucket_id, f"image_{formatted_time}.jpeg")
            return pytesseract.image_to_data(image_cv, output_type=pytesseract.Output.DICT, lang=language)
        except pytesseract.TesseractError as e:
            logger.error(f"failed at reformating mrz result : {e}")
            raise e

        
    def perform_ocr_mrz(self, language='eng'):
        data = self.perform_tesseract_ocr(language)
        ocr_mrz_service = OcrMrzService("TD3")
        return ocr_mrz_service.process(data)