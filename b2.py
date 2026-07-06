from fastapi import FastAPI
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/ecommerce_db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class OrderModel(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True)
    customer_name = Column(String(100))
    total_price = Column(Integer)

app = FastAPI()

@app.get("/orders/{order_id}")
def get_order_detail(order_id: int):
    #  LỖI 1: KHÔNG GIẢI PHÓNG / ĐÓNG SESSION
    # Mở `db` nhưng không đóng kết nối ở cuối hàm (thiếu db.close()).
    # HẬU QUẢ: Treo kết nối trong Connection Pool của MySQL, hệ thống dễ bị cạn kiệt pool khi có nhiều người truy cập.
    db = SessionLocal()
    
    #  LỖI 2: SỬ DỤNG PHƯƠNG THỨC .one() NGUY HIỂM
    # Phương thức `.one()` bắt buộc database phải trả về ĐÚNG 1 bản ghi duy nhất.
    # HẬU QUẢ (Bẫy dữ liệu id = 999): Khi không tìm thấy đơn hàng, `.one()` lập tức ném ra ngoại lệ `NoResultFound`.
    # Vì code không bọc trong khối `try...except`, ngoại lệ này làm sập luồng xử lý của FastAPI, 
    # khiến hệ thống trả về mã lỗi thô 500 Internal Server Error và lộ toàn bộ cấu trúc Stack Trace bảo mật ra ngoài.
    order = db.query(OrderModel).filter(OrderModel.id == order_id).one() 

    return {"id": order.id, "customer": order.customer_name}
