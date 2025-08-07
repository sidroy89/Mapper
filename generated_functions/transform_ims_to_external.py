```python
import json

def transform_ims_payload(ims_payload):
    rms_payload = {
        "booking_reference_number": ims_payload["jobDetails"]["booking_info"]["booking_reference_number"],
        "booking_type": ims_payload["jobDetails"]["booking_info"]["booking_type"],
        "origin_code": ims_payload["jobDetails"]["booking_info"]["origin_code"],
        "destination_code": ims_payload["jobDetails"]["booking_info"]["destination_code"],
        "status": ims_payload["jobDetails"]["booking_info"]["status"],
        "supplier": ims_payload["jobDetails"]["booking_info"]["exporter"],
        "customs_house_agent": ims_payload["jobDetails"]["booking_info"]["forwarder"],
        "consignee": None,  # This field is not available in the IMS payload
        "booking_date": ims_payload["jobDetails"]["booking_info"]["booking_date"]
    }
    return json.dumps(rms_payload)
```
This function transforms the input `ims_payload` into a new JSON object that matches the RMS schema. The function uses the field mappings provided to copy or transform values from the IMS payload into the correct location in the target format. The function returns the new JSON object as a string.