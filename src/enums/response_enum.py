from enum import Enum

from regex import F

class ResponseEnum(Enum):
    DIRECTORY_NOT_FOUND_ENG = "The path you entered {dir_path} does not exist or can't be accessed.\nPlease check the path and try again."
    DIRECTORY_NOT_FOUND_ARA = "المسار الذي أدخلته {dir_path} غير موجود أو لا يمكن الوصول إليه.\nيرجى التحقق من المسار والمحاولة مرة أخرى."
    
    DIRECTORY_FOUND_ENG = "The directory {dir_path} is valid and accessible."
    DIRECTORY_FOUND_ARA = "الدليل {dir_path} صالح ويمكن الوصول إليه."
    
    PROJECT_CREATEF_ENG = "Project '{project_name}' has been successfully created in repo '{dir_path}', containing {module_count} modules."
    PROJECT_CREATEF_ARA = "تم إنشاء البروجكت '{project_name}' بنجاح في الريبو '{dir_path}'، ويحتوي على {module_count} موديول."
    
    ROOT_NOT_SET_ENG = "Project root or output file not set. Please validate the project first."
    ROOT_NOT_SET_ARA = "لم يتم تعيين ريبو المشروع أو ملف الإخراج. يرجى التحقق من المشروع أولاً."
    
    LANG_NOT_SUPPORTED_ENG = "Programming Language is not valid or not supported .\nsupported lanuages: {langs}"
    LANG_NOT_SUPPORTED_ARA = "اللغة البرمجة غير صحيحة أو غير مدعومة. \n اللغات المدعومة: <{langs}"        
    
    FILE_TYPE_NOT_SUPPORTED_ENG = "File Type Not Supported: \n Supported types: mp4, mpeg , x-msvideo, webm, x-matroska, webm, ogg, quicktime, x-flv"
    FILE_TYPE_NOT_SUPPORTED_ARA = "نوع الملف غير مدعوم:\nالأنواع المدعومة: mp4، mpeg، x-msvideo، webm، x-matroska، ogg، quicktime، x-flv"
    
    FILE_SIZE_EXCEEDED_ENG = "File Size Exceeded: \n Maximum Allowed Size: {file_max_allowed_size}MB"
    FILE_SIZE_EXCEEDED_ARA = "تجاوز حجم الملف:\nالحد الأقصى المسموح به: {file_max_allowed_size} ميجابايت"
    
    FILE_UPLOADED_SUCCESSFULLY_ENG = "The brd file was uploaded successfully.\n"
    FILE_UPLOADED_SUCCESSFULLY_ARA = "تم رفع ملف ال brd بنجاح \n ."
    
    MODEL_ID_WAS_SET_SUCCESSFULLY_ENG = "Chat Model ID was set successfully to {model_id}.\n"
    MODEL_ID_WAS_SET_SUCCESSFULLY_ARA = "تم اختيار مودل  {model_id} بنجاح . \n"
    
    FILE_ID_WAS_SET_SUCCESSFULLY_ENG = "File {filename} was selected succussfully.\n"
    FILE_ID_WAS_SET_SUCCESSFULLY_ARA = "تم اختيار الفايل  {filename} بنجاح . \n"
    
    MODEL_ID_FAILED_ENG = "Failed to set Chat Model ID to {model_id}.\n"
    MODEL_ID_FAILED_ARA = "فشلت عملية اختيار مودل {model_id}.\n"
    
    CHAT_CREATED_SUCCESSFULLY_ENG = "Chat was created successfully with id {chat_id} .\n"
    CHAT_CREATED_SUCCESSFULLY_ARA = "تم إنشاء الشات بنجاج بid  {chat_id} .\n"
    
    CHAT_FOUND_ENG = "Chat '{name}' found successfully.\n"
    CHAT_FOUND_ARA = "تم استرجاع الشات {name} بنجاح.\n" 
    
    CHAT_DOESNT_EXIST_ENG = "Chat '{name}' doesn't exist or has been deleted."
    FILE_DOESNT_EXIST_ENG = "File '{name}' doesn't exist or cannot be found."
    MODEL_DOESNT_EXIST_ENG = "Model '{name}' doesn't exist or is not available."
    
    CHAT_DOESNT_EXIST_ARA = "الشات '{name}' غير موجودة أو تم حذفها."
    FILE_DOESNT_EXIST_ARA = "الملف '{name}' غير موجود أو لا يمكن العثور عليه."
    MODEL_DOESNT_EXIST_ARA = "المودل '{name}' غير موجود أو غير متاح."
    
    RETRIEVED_SUCCESSFULLY_ENG = "ٌRetrieved successfully! ✅"
    RETRIEVED_SUCCESSFULLY_ARA = "تم الاسترجاع بنجاح! ✅"

    RETRIEVAL_ERROR_ENG = "Sorry, we encountered an error while retrieving. Please try again. ❌"
    RETRIEVAL_ERROR_ARA = "عذرًا، حدث خطأ أثناء الاسترجاع. يرجى المحاولة مرة أخرى. ❌"
    
    
    NOT_FOUND_ENG = "item {id} found. 🔍"
    NOT_FOUND_ARA = "لم يتم العثور على {id}. 🔍"