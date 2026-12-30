# #!/bin/bash

# # PayPal API credentials
# CLIENT_ID="$PAYPAL_CLIENT_ID"
# CLIENT_SECRET="$PAYPAL_CLIENT_SECRET"

# echo "👉 Đang lấy access token từ PayPal Sandbox..."

# # Gửi request để lấy access tokenx
# TOKEN_RESPONSE=$(curl -s -X POST "https://api-m.sandbox.paypal.com/v1/oauth2/token" \
#   -u "$CLIENT_ID:$CLIENT_SECRET" \
#   -H "Content-Type: application/x-www-form-urlencoded" \
#   -d "grant_type=client_credentials")

# # In ra response để debug
# echo "Token Response:"
# echo "$TOKEN_RESPONSE"

# # Trích xuất access token từ response
# ACCESS_TOKEN=$(echo $TOKEN_RESPONSE | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

# if [ -z "$ACCESS_TOKEN" ]; then
#     echo "❌ Không thể lấy access token. Response:"
#     echo "$TOKEN_RESPONSE"
#     exit 1
# fi

# echo "✅ Đã lấy access token thành công!"

# # URL để kiểm tra
# URL="https://api-m.sandbox.paypal.com/v1/identity/oauth2/userinfo?schema=paypalv1.1"

# echo "👉 Đang kiểm tra kết nối đến PayPal Sandbox..."

# # Gửi request GET
# RESPONSE=$(curl -s -w "\nHTTP_STATUS:%{http_code}" -X GET "$URL" \
#   -H "Content-Type: application/json" \
#   -H "Authorization: Bearer $ACCESS_TOKEN")

# # Tách phần nội dung và status code
# BODY=$(echo "$RESPONSE" | sed -e 's/HTTP_STATUS\:.*//g')
# STATUS=$(echo "$RESPONSE" | tr -d '\n' | sed -e 's/.*HTTP_STATUS://')

# echo "-----------------------------"
# echo "HTTP Status Code: $STATUS"
# echo "Phản hồi từ API:"
# echo "$BODY"
# echo "-----------------------------"

# # Kiểm tra trạng thái
# if [ "$STATUS" == "200" ]; then
#   echo "✅ Kết nối thành công! Access token hợp lệ."
# elif [ "$STATUS" == "401" ]; then
#   echo "❌ Access token không hợp lệ hoặc đã hết hạn."
# else
#   echo "⚠️ Có lỗi xảy ra. Mã phản hồi: $STATUS"
# fi
