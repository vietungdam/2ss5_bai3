from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()

students = [
    {"id": 1, "name": "Nguyen Van A"},
    {"id": 2, "name": "Tran Thi B"},
    {"id": 3, "name": "Le Van C"}
]

courses = [
    {"id": 1, "name": "FastAPI Basic", "capacity": 2},
    {"id": 2, "name": "Python OOP", "capacity": 2}
]

registrations = [
    {"id": 1, "student_id": 1, "course_id": 1},
    {"id": 2, "student_id": 2, "course_id": 1}
]

class RegistrationCreate(BaseModel):
    student_id: int
    course_id: int

# --- API ENDPOINT ---
@app.post("/registrations", status_code=status.HTTP_201_CREATED)
def create_registration(reg_in: RegistrationCreate):
    
    # 1. Kiểm tra student_id có tồn tại không
    student_exists = any(s["id"] == reg_in.student_id for s in students)
    if not student_exists:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")

    # 2. Kiểm tra course_id có tồn tại không và lấy thông tin khóa học
    course = next((c for c in courses if c["id"] == reg_in.course_id), None)
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")

    # 3. Bẫy 1: Học viên không được đăng ký trùng một khóa học
    for reg in registrations:
        if reg["student_id"] == reg_in.student_id and reg["course_id"] == reg_in.course_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Student already registered this course"
            )

    # 4. Bẫy 2: Khóa học đã đủ sĩ số thì không cho đăng ký thêm
    current_enrollment_count = sum(1 for reg in registrations if reg["course_id"] == reg_in.course_id)
    if current_enrollment_count >= course["capacity"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Course is full"
        )

    # 5. Nếu thỏa mãn mọi điều kiện, tiến hành tạo mới
    new_id = len(registrations) + 1
    new_registration = {
        "id": new_id,
        "student_id": reg_in.student_id,
        "course_id": reg_in.course_id
    }
    registrations.append(new_registration)

    return new_registration

# Kiểm tra tồn tại: Duyệt qua danh sách students và courses để xác nhận student_id và course_id gửi lên có tồn tại hay không. Nếu không, trả về lỗi 404.

# Bẫy 1 (Chống trùng lặp): Duyệt danh sách registrations, nếu tìm thấy bản ghi có trùng cả student_id và course_id với request gửi lên, lập tức ném ra lỗi 400 với thông báo "Student already registered this course".

# Bẫy 2 (Kiểm tra sĩ số): Đếm số lượng học viên đang đăng ký khóa học đó trong danh sách registrations. So sánh con số này với capacity của khóa học. Nếu lớn hơn hoặc bằng, ném ra lỗi 400 với thông báo "Course is full".

# Tạo mới: Nếu vượt qua toàn bộ các kiểm tra trên, tạo một bản ghi registration mới, thêm vào danh sách và trả về kết quả.