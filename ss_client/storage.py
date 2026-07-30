# ============================================
# SmartLab Student Space Client
# storage.py
# API Quota Reader
# ============================================

import requests

from config import (
    SERVER_IP
)


# ============================================
# API Port
# ============================================

QUOTA_API_PORT = 5005


# ============================================
# Get Storage Information
# ============================================

def get_storage_info(student_id):

    try:

        url = (
            f"http://{SERVER_IP}:"
            f"{QUOTA_API_PORT}/quota/"
            f"{student_id}"
        )


        response = requests.get(
            url,
            timeout=5
        )


        if response.status_code != 200:

            raise Exception(
                "Quota data unavailable"
            )


        data = response.json()


        return {

            "total_gb": data["total_gb"],

            "used_gb": data["used_gb"],

            "free_gb": data["free_gb"],

            "percent": data["percent"]

        }


    except Exception as e:

        raise Exception(
            f"Unable to read quota: {e}"
        )