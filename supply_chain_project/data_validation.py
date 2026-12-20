#Sample code for data quality framework

from typing import Any,Dict,List,Tuple
from dataclasses import dataclass,field
from math import isfinite
from collections import Counter

# --------------------------------------------------
# 1. DATA QUALITY RESULT
# --------------------------------------------------

@dataclass
class DataQualityResult:
    #List[Dict[str, Any]] — A type hint indicating this attribute holds a list of dictionaries, where keys are strings (str) and values can be any data type (Any).
    #field(default_factory=list) — Comes from Python's dataclasses module. It tells Python to create a brand-new empty list ([]) every time a new instance of the class is initialized.

# Why default_factory=list is used

# In Python, setting a mutable default directly (like valid_records: list = []) causes all instances of the class to share the exact same list in memory. Modifying the list on one object would unintentionally modify it on all others. Using field(default_factory=list) prevents this bug by generating a fresh list for each instance.

    valid_records: List[Dict[str,Any]] = field(default_factory=list)
    rejected_records: List[Dict[str,Any]] = field(default_factory=list)
    total_records: int =0 

    @property
    def valid_count(self):
        return len(self.valid_records)
    
    @property
    def rejected_count(self):
        return len(self.rejected_records)

    @property
    def quality_percentage(self):
        if self.total_records== 0:
            return 100.0

        return round((self.valid_count/self.total_records)*100,2)

# --------------------------------------------------
# 2. DATA VALIDATOR
# --------------------------------------------------

class TelemetryValidator:

    def __init__(self):
        self.required_fields = ["vehicle_id","speed"]

    def validate(self,record: Dict[str,Any]) -> List[str]:
        errors = []

        #Check mandatory fields
        for field_name in self.required_fields:
            if field_name not in record:
                errors.append(f"Missing field: {field_name}")

            elif record[field_name] is None:
                errors.append(f"Null value: {field_name}")

            #Validate vehicle ID
            vehicle_id = record.get("vehicle_id")

            if vehicle_id is not None:
                if not isinstance(vehicle_id,str):
                    errors.append("Vehicle id must be a string")

                if not vehicle_id.strip():
                    errors.append("Vehicle id cannot be empty")

            #Validate speed
            speed = record.get("speed")

            if isinstance(speed,bool) or not isinstance(speed,(int,float)):
                errors.append("Speed must be numeric")

            elif not isfinite(speed):
                errors.append("Speed must be finite")

            elif speed<0:    
                errors.append("Speed cannot be negative")

            elif speed>200:
                errors.append("Speed exceeds configured limit")

            return errors

    
# --------------------------------------------------
# 3. DATA QUALITY PROCESSOR
# --------------------------------------------------

class DataQualityProcessor:
    def __init__(self):
        self.validator = TelemetryValidator()

    def process(
            self,
            records: List[Dict[str,Any]]
                ) -> DataQualityResult:
        result = DataQualityResult(total_records=len(records))
        
        seen_vehicle_ids = set()

        for index,record in enumerate(records):

            #Check record structure 
            if not isinstance(record,dict):
                result.rejected_records.append({
                    "record_index": index,
                    "record": record,
                    "errors": ["Record must be a dictionary"]
                })
                
                continue

            #Validate individual record

            errors = self.validator.validate(record)

            vehicle_id = record.get("vehicle_id")

            #Duplicate detection
            if isinstance(vehicle_id,str) and vehicle_id.strip():
                if vehicle_id in seen_vehicle_ids:
                    errors.append("Duplicate vehicle id")

                else:
                    seen_vehicle_ids.add(vehicle_id)

            #Route records
            if errors:
                result.rejected_records.append({
                    "record_index": index,
                    "record": record,
                    "errors": errors
                })

            else:
                result.valid_records.append(record)

        return result

# --------------------------------------------------
# 4. DATA QUALITY REPORT
# --------------------------------------------------

def generate_report(result: DataQualityResult):
    
    print("\n========== DATA QUALITY REPORT ==========")

    print("Total records: ", result.total_records)
    print("Valid records: ", result.valid_count)
    print("Rejected records: ", result.rejected_count)

    print
    ("Data quality percentage:", result.quality_percentage, "%")

    print("\nReject record details:")

    for item in result.rejected_records:
        print("\nRecord index:", item["record_index"])
        print("Record:", item["record"])

        for error in item["errors"]:
            print(" -",error)

    

# --------------------------------------------------
# 5. EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    telemetry_data = [
        {"vehicle_id": "V101", "speed": 65},
        {"vehicle_id": "V102", "speed": None},
        {"vehicle_id": "V103", "speed": -10},
        {"vehicle_id": "V104", "speed": 0},
        {"vehicle_id": "V105"},
        {"vehicle_id": "V106", "speed": 80},
        {"vehicle_id": "V101", "speed": 70},
        {"vehicle_id": "V107", "speed": 250},
        {"vehicle_id": "V108", "speed": "fast"}
    ]

    processor = DataQualityProcessor()

    result = processor.process(telemetry_data)

    generate_report(result)

    print("\nValid records:")
    print(result.valid_records)





