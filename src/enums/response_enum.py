from enum import Enum
from typing import Dict



class ResponseEnum(Dict, Enum):
    SUCCESS = {
        "en": "success",
        "ar": "نجح"
    }   
    FAIL = {
        "en": "fail",
        "ar": "فشل"
    } 
    UPDATED = {
        "en": "updated successfully.",
        "ar": "تم التحديث بنجاح."
    }
    ERROR_PARSING = {
        "en": "error parsing request",
        "ar": "ايرور بارسينج ريكويست"
    }
    LIMIT_EXCEEDED = {
        "en": "You have exceeded your allowed limit of {service_en}. Please upgrade your plan to continue using the service.",
        "ar": "لقد تجاوزت الحد المسموح به من {service_ar}. يرجى ترقية خطتك لمواصلة استخدام الخدمة."
    }
    DELETED_SUCCESSFULLY = {
        "en": "Deleted successfully.",
        "ar": "تم الحذف بنجاح."
    }
    COULD_NOT_DELETE = {
        "en": "Could not delete.",
        "ar": "تعذّر الحذف."
    }
    COULD_NOT_EDIT = {
        "en": "Could not edit.",
        "ar": "تعذّر التعديل."
    }
    INVALID_JSON = {
        "en": "Invalid JSON format. Please send a valid JSON body.",
        "ar": "تنسيق JSON غير صالح. الرجاء إرسال جسم JSON صالح."
    }
    INVALID_SCHEMA = {
        "en": "Invalid json schema. The request body does not match the required format.",
        "ar": "المخطط غير صالح. جسم الطلب لا يتطابق مع التنسيق المطلوب."
    }
    INVALID_FORM_DATA = {
        "en": "Invalid form data. Please provide valid form fields.",
        "ar": "بيانات النموذج غير صالحة. الرجاء تقديم حقول نموذج صحيحة."
    }
    
    def with_details(self, details):
        return self.value | {"errors" : details}
    
    def format_dict(self, **kwargs) -> Dict[str, str]:
        formatted: Dict[str, str] = {}
        for lang, template in self.value.items():
            try:
                formatted[lang] = template.format(**kwargs)
            except Exception:
                formatted[lang] = template
        return formatted