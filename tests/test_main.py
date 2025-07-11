from fastapi.testclient import TestClient
from app.main import app
import io

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()

def test_excel_convert_json():
    # تست تبدیل JSON به اکسل
    json_data = '[{"name": "Ali", "age": 30}, {"name": "Sara", "age": 25}]'
    files = {"file": ("test.json", io.BytesIO(json_data.encode()), "application/json")}
    response = client.post("/api/v1/excel/convert", files=files)
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

def test_excel_convert_csv():
    # تست تبدیل CSV به اکسل
    csv_data = "name,age\nAli,30\nSara,25"
    files = {"file": ("test.csv", io.BytesIO(csv_data.encode()), "text/csv")}
    response = client.post("/api/v1/excel/convert", files=files)
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

def test_excel_convert_text():
    # تست تبدیل متن ساده به اکسل
    text_data = "Line 1\nLine 2\nLine 3"
    files = {"file": ("test.txt", io.BytesIO(text_data.encode()), "text/plain")}
    response = client.post("/api/v1/excel/convert", files=files)
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
