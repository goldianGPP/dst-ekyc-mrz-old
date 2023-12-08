import pytesseract
import cv2
import base64
import numpy as np
import time
from ..utils import image_utils as ImgUtils
from datetime import datetime
from .ocr_mrz_service import OcrMrzService
from dst_ekyc_s3.service.s3_storage_service import S3StorageService
from dst_ekyc_maintenance.service.country_service import CountryService
from dst_ekyc_maintenance.service.gender_service import GenderService

import logging
logger = logging.getLogger("dst-ekyc-mrz")
# pytesseract.pytesseract.tesseract_cmd = '/usr/local/tesseract-5.3.2/bin/tesseract'

class OcrService:

    bucket_id = "MRZ"

    def __init__(self, image):
        self.image = image
        self.storageService = S3StorageService()
        self.genderService = GenderService()
        self.countryService = CountryService()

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
        return self.to_dto(ocr_mrz_service.process(data))
    
    #assumingly private fungtion below
    def to_dto(self, mrz_result):
        dto = {}
        gender = self.genderService.by_code(mrz_result['sex'])
        country = self.countryService.by_alpha3(mrz_result['nationality'])

        dto['identityNo'] = mrz_result['optional_data1']
        dto['fullName'] = mrz_result['names']
        dto['dateOfBirth'] = self.convert_date(mrz_result['birth_date'])
        dto['expiryDate'] = self.convert_date(mrz_result['expiry_date'])
        dto['genderCode'] = gender.code
        dto['genderValue'] = gender.name
        dto['nationalityCode'] = country.alpha3
        dto['nationalityValue'] = country.description

        return dto
    
    def convert_date(self, input_date):
        input_date = str(input_date)
        date_object = datetime.strptime(input_date, '%y%m%d')
        formatted_date = date_object.strftime('%d/%m/%Y')

        return formatted_date
