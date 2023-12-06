import re
from ..config import MRZ_PATTERN
import logging
logger = logging.getLogger("dst-ekyc-mrz")


class OcrMrzService:
    def __init__(self, mrz_type=None):
        self.mrz_type = mrz_type
        self.mrz_type_counts = {mrz_type: 0 for mrz_type in MRZ_PATTERN.keys()}
        self.mrz_results = {
            mrz_type: {
                "mrz": [],
                "mrz_type": None,
                "pattern": [],
                "group": {},
            }
            for mrz_type in MRZ_PATTERN.keys()
        }

    def get_matched_groups(self, match):
        return match.groupdict()

    def find_detected_mrz_type(self):
        detected_mrz_type = max(self.mrz_type_counts, key=self.mrz_type_counts.get)
        return detected_mrz_type

    def process(self, data):
        if self.mrz_type:
            return self.processWithType(data, self.mrz_type)
        else:
            return self.processWithoutType(data)

    def processWithoutType(self, data):
        if data:
            for i in range(len(data["text"])):
                text = data["text"][i].strip()
                if text:
                    for mrz_type, regex_patterns in MRZ_PATTERN.items():
                        if self.mrz_type_counts[mrz_type] < len(regex_patterns):
                            regex_pattern = regex_patterns[
                                self.mrz_type_counts[mrz_type]
                            ]
                            match = re.match(regex_pattern, text)
                            logger.info(text)
                            if match:
                                self.mrz_type_counts[mrz_type] += 1
                                self.mrz_results[mrz_type]["group"].update(
                                    self.get_matched_groups(match)
                                )
                                self.mrz_results[mrz_type]["pattern"].append(
                                    regex_pattern
                                )
                                self.mrz_results[mrz_type]["mrz"].append(text)

        return self.get_result()

    def processWithType(self, data, mrz_type):
        if data:
            for i in range(len(data["text"])):
                text = data["text"][i].strip()
                if text:
                    regex_patterns = MRZ_PATTERN[mrz_type]

                    if self.mrz_type_counts[mrz_type] < len(regex_patterns):
                        regex_pattern = regex_patterns[self.mrz_type_counts[mrz_type]]
                        match = re.match(regex_pattern, text)
                        if match:
                            self.mrz_type_counts[mrz_type] += 1
                            self.mrz_results[mrz_type]["group"].update(
                                self.get_matched_groups(match)
                            )
                            self.mrz_results[mrz_type]["pattern"].append(regex_pattern)
                            self.mrz_results[mrz_type]["mrz"].append(text)

        return self.get_result()

    def get_result(self, mrz_type=None):
        detected_mrz_type = None
        if mrz_type:
            detected_mrz_type = mrz_type
        else:
            detected_mrz_type = self.find_detected_mrz_type()

        result = {}
        if self.mrz_type_counts[detected_mrz_type] == len(
            MRZ_PATTERN[detected_mrz_type]
        ):
            try:
                for key, value in self.mrz_results[detected_mrz_type]["group"].items():
                    if key == "names":
                        result["names"] = (
                            self.mrz_results[detected_mrz_type]["group"]["names"]
                            .replace("<", " ")
                            .strip()
                            .replace("  ", " ")
                            .strip()
                        )
                    else:
                        result[key] = value.replace("<", "")
                result['mrz_type'] = detected_mrz_type
            except Exception as e:
                logger.error(f"failed at reformating mrz result : {e}")
                raise e

            return result
        else:
            return None
