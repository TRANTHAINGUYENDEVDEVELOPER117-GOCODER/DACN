from paypal_api import PayPalAPI
import logging

# Cấu hình logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    try:
        # Khởi tạo PayPal API
        paypal = PayPalAPI()
        
        # Kiểm tra kết nối
        if paypal.check_connection():
            logger.info("✅ Kết nối thành công với PayPal Sandbox!")
            
            # Thử tạo một đơn hàng test
            order = paypal.create_order(10.00)  # $10.00
            logger.info(f"✅ Tạo đơn hàng thành công: {order}")
        else:
            logger.error("❌ Không thể kết nối với PayPal Sandbox")
            
    except Exception as e:
        logger.error(f"❌ Lỗi: {str(e)}")

if __name__ == "__main__":
    main() 