import requests

def get_zoho_access_token():
    url = "https://accounts.zoho.com/oauth/v2/token"
    payload = {
        'refresh_token': '1000.91782844da3311f82d29506b0a984cbf.46bfe4c7aa546913ba2b48274eec7192',
        'client_id': '1000.OU0Z1XG0EAJ1C39J5PL04NGBQ91GKV',
        'client_secret': '3a25123bdbbb3ebc71763c9af9f5e74fa59a0db4f4',
        'grant_type': 'refresh_token'
    }
    headers = {'Content-Type': 'application/x-www-form-urlencoded'}
    
    try:
        response = requests.post(url, data=payload, headers=headers)
        response_data = response.json()
        return response_data.get("access_token")
    except Exception as e:
        print(f"Lỗi lấy Access Token: {str(e)}")
        return None

def get_zoho_messages():
    access_token = get_zoho_access_token()
    if not access_token:
        return {"error": "Không lấy được Access Token"}
        
    ACCOUNT_ID = "5280020000000008002"
    headers = {"Authorization": f"Zoho-oauthtoken {access_token}"}
    
    try:
        # Bước 1: Lấy danh sách các thư mục để tìm ID của Inbox
        folder_url = f"https://mail.zoho.com/api/v1/accounts/{ACCOUNT_ID}/folders"
        folder_response = requests.get(folder_url, headers=headers)
        folder_data = folder_response.json()
        
        if "data" not in folder_data:
            return {"error": "Không thể lấy danh sách thư mục", "details": folder_data}
            
        folders_list = folder_data["data"]
        inbox_folder = next((f for f in folders_list if f.get("folderName") == "Inbox"), None)
        
        if not inbox_folder:
            return {"error": "Không tìm thấy thư mục Inbox trên hệ thống Zoho"}
            
        inbox_id = inbox_folder.get("folderId")
        
        # BƯỚC ĐỔI MỚI CHÍNH XÁC: Thay đổi URL sang cấu trúc phẳng kèm tham số bộ lọc folderId
        messages_url = f"https://mail.zoho.com/api/v1/accounts/{ACCOUNT_ID}/messages"
        params = {
            "folderId": inbox_id,
            "startRow": 1,
            "numberOfRows": 10
        }
        
        mail_response = requests.get(messages_url, headers=headers, params=params)
        return mail_response.json()
        
    except Exception as e:
        print(f"Lỗi kết nối API Zoho Mail: {str(e)}")
        return {"error": str(e)}