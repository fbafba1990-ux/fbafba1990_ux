import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import random
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import webbrowser
import socket
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse

# ==================== خادم ويب مدمج (بدون Flask) ====================
class ExamHTTPHandler(BaseHTTPRequestHandler):
    """معالج طلبات HTTP"""
    
    def do_GET(self):
        """معالجة طلبات GET"""
        parsed_path = urllib.parse.urlparse(self.path)
        
        if parsed_path.path == '/':
            self.serve_html_page()
        elif parsed_path.path.startswith('/api/student/'):
            self.serve_student_result(parsed_path.path)
        else:
            self.send_error(404, "الصفحة غير موجودة")
    
    def serve_html_page(self):
        """إرسال صفحة HTML للبحث"""
        html_content = '''
<!DOCTYPE html>
<html dir="rtl" lang="ar">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>نظام الامتحانات الإلكتروني - الاستعلام عن النتيجة</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }
        
        .container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
            max-width: 500px;
            width: 100%;
            animation: fadeIn 0.5s ease;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(-20px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .header {
            background: linear-gradient(135deg, #2c3e50 0%, #3498db 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 28px;
            margin-bottom: 10px;
        }
        
        .header p {
            font-size: 14px;
            opacity: 0.9;
        }
        
        .content {
            padding: 30px;
        }
        
        .input-group {
            margin-bottom: 25px;
        }
        
        label {
            display: block;
            font-weight: bold;
            color: #2c3e50;
            margin-bottom: 8px;
            font-size: 14px;
        }
        
        input {
            width: 100%;
            padding: 15px;
            font-size: 18px;
            border: 2px solid #e0e0e0;
            border-radius: 12px;
            transition: all 0.3s ease;
            font-family: inherit;
            text-align: center;
        }
        
        input:focus {
            outline: none;
            border-color: #3498db;
            box-shadow: 0 0 15px rgba(52,152,219,0.3);
        }
        
        button {
            width: 100%;
            padding: 15px;
            background: linear-gradient(135deg, #2ecc71 0%, #27ae60 100%);
            color: white;
            border: none;
            border-radius: 12px;
            font-size: 18px;
            font-weight: bold;
            cursor: pointer;
            transition: transform 0.2s ease;
        }
        
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 25px rgba(46,204,113,0.4);
        }
        
        .result {
            margin-top: 25px;
            padding: 20px;
            border-radius: 12px;
            display: none;
            animation: slideDown 0.4s ease;
        }
        
        @keyframes slideDown {
            from { opacity: 0; transform: translateY(-10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .result.success {
            background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
            border-right: 5px solid #28a745;
        }
        
        .result.error {
            background: linear-gradient(135deg, #f8d7da 0%, #f5c6cb 100%);
            border-right: 5px solid #dc3545;
        }
        
        .result h3 {
            margin-bottom: 15px;
            font-size: 20px;
        }
        
        .result.success h3 {
            color: #155724;
        }
        
        .result.error h3 {
            color: #721c24;
        }
        
        .info-row {
            display: flex;
            justify-content: space-between;
            padding: 12px 0;
            border-bottom: 1px solid rgba(0,0,0,0.1);
        }
        
        .info-label {
            font-weight: bold;
            color: #555;
        }
        
        .info-value {
            color: #333;
            font-weight: 500;
        }
        
        .grade {
            font-size: 28px;
            font-weight: bold;
            text-align: center;
            padding: 20px;
            border-radius: 12px;
            margin-top: 15px;
        }
        
        .grade.pass {
            background: #28a745;
            color: white;
        }
        
        .grade.fail {
            background: #dc3545;
            color: white;
        }
        
        .footer {
            background: #f8f9fa;
            padding: 15px;
            text-align: center;
            color: #666;
            font-size: 12px;
            border-top: 1px solid #e0e0e0;
        }
        
        .spinner {
            display: none;
            text-align: center;
            margin-top: 20px;
        }
        
        .spinner.active {
            display: block;
        }
        
        .spinner div {
            width: 50px;
            height: 50px;
            margin: 0 auto;
            border: 5px solid #f3f3f3;
            border-top: 5px solid #3498db;
            border-radius: 50%;
            animation: spin 1s linear infinite;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        .badge {
            display: inline-block;
            padding: 5px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: bold;
        }
        
        .badge.pass {
            background: #28a745;
            color: white;
        }
        
        .badge.fail {
            background: #dc3545;
            color: white;
        }
        
        @media (max-width: 480px) {
            .header h1 { font-size: 22px; }
            .grade { font-size: 22px; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📚 نظام الامتحانات الإلكتروني</h1>
            <p>أدخل رقم الاكتتاب لمعرفة نتيجتك فوراً</p>
        </div>
        
        <div class="content">
            <div class="input-group">
                <label>🔢 رقم الاكتتاب</label>
                <input type="number" id="registrationNumber" placeholder="مثال: 2024001" autocomplete="off">
            </div>
            
            <button onclick="searchResult()">🔍 استعلام عن النتيجة</button>
            
            <div class="spinner" id="spinner">
                <div></div>
                <p>جاري البحث...</p>
            </div>
            
            <div id="result"></div>
        </div>
        
        <div class="footer">
            <p>© 2024 نظام الامتحانات الإلكتروني</p>
        </div>
    </div>
    
    <script>
        async function searchResult() {
            const regNumber = document.getElementById('registrationNumber').value;
            const resultDiv = document.getElementById('result');
            const spinner = document.getElementById('spinner');
            
            if (!regNumber) {
                showResult('error', '⚠️ خطأ', 'الرجاء إدخال رقم الاكتتاب');
                return;
            }
            
            spinner.classList.add('active');
            resultDiv.style.display = 'none';
            
            try {
                const response = await fetch('/api/student/' + regNumber);
                const data = await response.json();
                
                if (data.success) {
                    const gradeClass = data.grade >= 60 ? 'pass' : 'fail';
                    const statusText = data.grade >= 60 ? '✅ ناجح' : '❌ راسب';
                    
                    let resultHTML = `
                        <div class="result success">
                            <h3>🎓 نتيجة الطالب</h3>
                            <div class="info-row">
                                <span class="info-label">🆔 رقم الاكتتاب:</span>
                                <span class="info-value">${data.registration_number}</span>
                            </div>
                            <div class="info-row">
                                <span class="info-label">👤 الاسم الكامل:</span>
                                <span class="info-value">${data.full_name}</span>
                            </div>
                            <div class="info-row">
                                <span class="info-label">📚 الفرقة:</span>
                                <span class="info-value">${data.class_year}</span>
                            </div>
                            <div class="info-row">
                                <span class="info-label">📅 تاريخ الامتحان:</span>
                                <span class="info-value">${data.exam_date || 'لم يمتحن بعد'}</span>
                            </div>
                            <div class="grade ${gradeClass}">
                                ${data.grade}/100
                                <span class="badge ${gradeClass}">${statusText}</span>
                            </div>
                        </div>
                    `;
                    resultDiv.innerHTML = resultHTML;
                    resultDiv.style.display = 'block';
                } else {
                    showResult('error', '❌ لم يتم العثور', data.message || 'لا يوجد طالب بهذا الرقم');
                }
            } catch (error) {
                showResult('error', '⚠️ خطأ', 'حدث خطأ، يرجى المحاولة مرة أخرى');
            } finally {
                spinner.classList.remove('active');
            }
        }
        
        function showResult(type, title, message) {
            const resultDiv = document.getElementById('result');
            resultDiv.innerHTML = `
                <div class="result error">
                    <h3>${title}</h3>
                    <p style="font-size: 16px;">${message}</p>
                </div>
            `;
            resultDiv.style.display = 'block';
        }
        
        document.getElementById('registrationNumber').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                searchResult();
            }
        });
    </script>
</body>
</html>
        '''
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html_content.encode('utf-8'))
    
    def serve_student_result(self, path):
        """إرسال نتيجة الطالب كـ JSON"""
        global student_manager_global
        
        try:
            reg_number = int(path.split('/')[-1])
            
            if student_manager_global:
                student = student_manager_global.get_student_by_registration(reg_number)
                
                if student:
                    result = {
                        'success': True,
                        'registration_number': student.registration_number,
                        'full_name': student.full_name(),
                        'first_name': student.first_name,
                        'last_name': student.last_name,
                        'class_year': student.class_year,
                        'grade': student.grade,
                        'status': student.status,
                        'exam_date': student.exam_date
                    }
                else:
                    result = {'success': False, 'message': 'لم يتم العثور على الطالب'}
            else:
                result = {'success': False, 'message': 'النظام غير جاهز'}
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
            
        except Exception as e:
            result = {'success': False, 'message': str(e)}
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
    
    def log_message(self, format, *args):
        """تعطيل رسائل السجل"""
        pass

def start_web_server():
    """تشغيل خادم الويب"""
    try:
        server = HTTPServer(('0.0.0.0', 5000), ExamHTTPHandler)
        server.serve_forever()
    except Exception as e:
        print(f"خطأ في الخادم: {e}")

# ==================== باقي الكلاسات ====================
class ExamLogic:
    def __init__(self):
        self.questions = [
            {"question": "ما هو نظام التشغيل؟", "answer": "برنامج يدير موارد الحاسوب", "options": ["لعبة فيديو", "برنامج يدير موارد الحاسوب", "نوع من المعالجات", "لغة برمجة"]},
            {"question": "ما هو الـ Mutex؟", "answer": "آلية للتزامن تمنع الوصول المتزامن", "options": ["نوع من الذاكرة", "آلية للتزامن تمنع الوصول المتزامن", "أداة تصحيح أخطاء", "بروتوكول شبكي"]},
            {"question": "ما هي Race Condition؟", "answer": "تضارب عند وصول عمليتين لنفس المورد", "options": ["سباق سيارات", "تضارب عند وصول عمليتين لنفس المورد", "نوع من المعالجة", "حالة نظام مستقرة"]},
            {"question": "ما هو Deadlock؟", "answer": "حالة انتظار دائم بين العمليات", "options": ["قفل ميت", "حالة انتظار دائم بين العمليات", "نظام تشغيل متعدد", "معالج سريع"]},
            {"question": "ما هي عملية Context Switching؟", "answer": "تبديل السياق بين العمليات", "options": ["تبديل السياق بين العمليات", "تبديل الشاشة", "تغيير اللغة", "حفظ البيانات"]}
        ]
    
    def get_questions(self): 
        return self.questions
    
    def evaluate_answer(self, question, student_answer): 
        return 20 if student_answer.strip().lower() == question["answer"].lower() else 0

class Student:
    def __init__(self, first_name, last_name, class_year, registration_number):
        self.first_name = first_name
        self.last_name = last_name
        self.class_year = class_year
        self.registration_number = registration_number
        self.grade = 0
        self.status = "لم يمتحن بعد"
        self.exam_date = None
    
    def full_name(self): 
        return f"{self.first_name} {self.last_name}"

class StudentManager:
    def __init__(self):
        self.students = {}
        self.lock = threading.Lock()
        self.next_registration_number = 2024001
    
    def generate_registration_number(self):
        with self.lock:
            num = self.next_registration_number
            self.next_registration_number += 1
            return num
    
    def add_student(self, first_name, last_name, class_year):
        reg_num = self.generate_registration_number()
        student = Student(first_name, last_name, class_year, reg_num)
        with self.lock: 
            self.students[reg_num] = student
        return student
    
    def update_student_result(self, registration_number, grade, exam_date):
        with self.lock:
            if registration_number in self.students:
                self.students[registration_number].grade = grade
                self.students[registration_number].status = "ناجح" if grade >= 60 else "راسب"
                self.students[registration_number].exam_date = exam_date
                return True
        return False
    
    def get_statistics(self):
        with self.lock:
            students_list = list(self.students.values())
            total = len(students_list)
            passed = len([s for s in students_list if s.status == "ناجح"])
            failed = len([s for s in students_list if s.status == "راسب"])
            not_examined = len([s for s in students_list if s.status == "لم يمتحن بعد"])
            avg_grade = sum(s.grade for s in students_list if s.grade > 0) / total if total > 0 else 0
            return {
                "total": total, "passed": passed, "failed": failed, 
                "not_examined": not_examined, "avg_grade": avg_grade
            }
    
    def get_student_by_registration(self, registration_number):
        with self.lock: 
            return self.students.get(registration_number)
    
    def get_all_students(self):
        with self.lock: 
            return list(self.students.values())

class UserManager:
    def __init__(self):
        self.users = {
            "admin": {"password": "admin123", "role": "admin"}, 
            "teacher": {"password": "teacher123", "role": "teacher"}
        }
        self.current_user = None
        self.lock = threading.Lock()
    
    def login(self, username, password):
        with self.lock:
            if username in self.users and self.users[username]["password"] == password:
                self.current_user = {"username": username, "role": self.users[username]["role"]}
                return True, f"مرحباً {username}"
            return False, "خطأ في البيانات"
    
    def logout(self):
        with self.lock: 
            self.current_user = None

# ==================== نافذة الإحصائيات ====================
class StatisticsWindow:
    def __init__(self, parent, student_manager):
        self.student_manager = student_manager
        self.window = tk.Toplevel(parent)
        self.window.title("📊 إحصائيات الامتحان")
        self.window.geometry("650x500")
        self.window.configure(bg="#2c3e50")
        
        main_frame = tk.Frame(self.window, bg="#2c3e50")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        tk.Label(main_frame, text="📊 إحصائيات نتائج الطلاب", 
                 font=("Arial", 18, "bold"), bg="#2c3e50", fg="white").pack(pady=15)
        
        stats = self.student_manager.get_statistics()
        
        stats_frame = tk.Frame(main_frame, bg="#34495e", relief=tk.RAISED, bd=2)
        stats_frame.pack(fill=tk.X, pady=10, padx=20)
        
        passed_percentage = (stats["passed"] / stats["total"] * 100) if stats["total"] > 0 else 0
        failed_percentage = (stats["failed"] / stats["total"] * 100) if stats["total"] > 0 else 0
        
        stats_text = f"""
        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        
        📈 إجمالي عدد الطلاب: {stats["total"]}
        
        ✅ عدد الناجحين: {stats["passed"]} ({passed_percentage:.1f}%)
        
        ❌ عدد الراسبين: {stats["failed"]} ({failed_percentage:.1f}%)
        
        ⏳ لم يمتحنوا بعد: {stats["not_examined"]}
        
        📊 متوسط الدرجات: {stats["avg_grade"]:.1f}/100
        
        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        """
        
        tk.Label(stats_frame, text=stats_text, font=("Arial", 12, "bold"),
                 bg="#34495e", fg="white", justify=tk.LEFT).pack(pady=15, padx=20)
        
        progress_frame = tk.Frame(main_frame, bg="#2c3e50")
        progress_frame.pack(fill=tk.X, pady=15, padx=20)
        
        tk.Label(progress_frame, text="نسبة النجاح:", font=("Arial", 11),
                 bg="#2c3e50", fg="white").pack(anchor="w")
        
        passed_bar = ttk.Progressbar(progress_frame, length=400, mode='determinate', 
                                     maximum=100, value=passed_percentage)
        passed_bar.pack(pady=5)
        tk.Label(progress_frame, text=f"{passed_percentage:.1f}%", 
                 bg="#2c3e50", fg="#2ecc71", font=("Arial", 10, "bold")).pack(anchor="e")
        
        tk.Label(progress_frame, text="نسبة الرسوب:", font=("Arial", 11),
                 bg="#2c3e50", fg="white").pack(anchor="w", pady=(10,0))
        
        failed_bar = ttk.Progressbar(progress_frame, length=400, mode='determinate',
                                     maximum=100, value=failed_percentage)
        failed_bar.pack(pady=5)
        tk.Label(progress_frame, text=f"{failed_percentage:.1f}%", 
                 bg="#2c3e50", fg="#e74c3c", font=("Arial", 10, "bold")).pack(anchor="e")
        
        btn_frame = tk.Frame(main_frame, bg="#2c3e50")
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="📋 عرض تفاصيل الناجحين", command=self.show_passed_details,
                 bg="#2ecc71", fg="white", font=("Arial", 11, "bold"), padx=15, pady=5).pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="📋 عرض تفاصيل الراسبين", command=self.show_failed_details,
                 bg="#e74c3c", fg="white", font=("Arial", 11, "bold"), padx=15, pady=5).pack(side=tk.LEFT, padx=5)
        
        tk.Button(main_frame, text="إغلاق", command=self.window.destroy,
                 bg="#95a5a6", fg="white", font=("Arial", 11, "bold"), padx=20, pady=5).pack(pady=10)
    
    def show_passed_details(self):
        self.show_students_by_status("ناجح", "#2ecc71")
    
    def show_failed_details(self):
        self.show_students_by_status("راسب", "#e74c3c")
    
    def show_students_by_status(self, status, color):
        details_window = tk.Toplevel(self.window)
        details_window.title(f"📋 الطلاب {status}ين")
        details_window.geometry("600x450")
        details_window.configure(bg="#2c3e50")
        
        main_frame = tk.Frame(details_window, bg="#2c3e50")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        students = [s for s in self.student_manager.get_all_students() if s.status == status]
        
        tk.Label(main_frame, text=f"الطلاب {status}ين", font=("Arial", 16, "bold"),
                 bg="#2c3e50", fg=color).pack(pady=10)
        tk.Label(main_frame, text=f"العدد: {len(students)}", font=("Arial", 12),
                 bg="#2c3e50", fg="white").pack()
        
        list_frame = tk.Frame(main_frame, bg="#ecf0f1")
        list_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        listbox = tk.Listbox(list_frame, font=("Arial", 10), yscrollcommand=scrollbar.set)
        
        for student in sorted(students, key=lambda x: x.grade, reverse=True):
            listbox.insert(tk.END, f"🆔 {student.registration_number} | {student.full_name()} | الدرجة: {student.grade}/100")
        
        listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=listbox.yview)
        
        tk.Button(main_frame, text="إغلاق", command=details_window.destroy,
                 bg="#95a5a6", fg="white", font=("Arial", 10)).pack(pady=10)

# ==================== نافذة البحث ====================
class SearchStudentWindow:
    def __init__(self, parent, student_manager):
        self.student_manager = student_manager
        self.window = tk.Toplevel(parent)
        self.window.title("البحث عن طالب")
        self.window.geometry("550x500")
        self.window.configure(bg="#2c3e50")
        
        main_frame = tk.Frame(self.window, bg="#2c3e50")
        main_frame.pack(expand=True, fill=tk.BOTH, padx=30, pady=30)
        
        tk.Label(main_frame, text="🔍 البحث عن طالب برقم الاكتتاب", 
                 font=("Arial", 16, "bold"), bg="#2c3e50", fg="white").pack(pady=20)
        
        self.reg_entry = tk.Entry(main_frame, font=("Arial", 14), width=20, justify="center")
        self.reg_entry.pack(pady=10)
        
        tk.Button(main_frame, text="بحث", command=self.search, bg="#3498db", fg="white", font=("Arial", 12)).pack(pady=10)
        
        self.result_label = tk.Label(main_frame, text="", font=("Arial", 11), bg="#ecf0f1", fg="#2c3e50", justify=tk.RIGHT, relief=tk.SUNKEN, padx=10, pady=10)
        self.result_label.pack(fill=tk.X, pady=20)
        
        tk.Button(main_frame, text="إغلاق", command=self.window.destroy, bg="#95a5a6", fg="white").pack()
        
        self.reg_entry.bind('<Return>', lambda event: self.search())
    
    def search(self):
        try:
            reg_num = int(self.reg_entry.get())
            student = self.student_manager.get_student_by_registration(reg_num)
            if student:
                color = "#27ae60" if student.status == "ناجح" else "#e74c3c"
                self.result_label.config(text=f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
                                              f"🆔 رقم الاكتتاب: {student.registration_number}\n\n"
                                              f"👤 الاسم: {student.full_name()}\n\n"
                                              f"📚 الفرقة: {student.class_year}\n\n"
                                              f"📊 الدرجة: {student.grade}/100\n\n"
                                              f"🏆 الحالة: {student.status}\n\n"
                                              f"📅 التاريخ: {student.exam_date or 'لم يمتحن'}\n\n"
                                              f"━━━━━━━━━━━━━━━━━━━━━━━━━━", fg=color)
            else:
                self.result_label.config(text=f"❌ لا يوجد طالب برقم الاكتتاب: {reg_num}", fg="red")
        except:
            self.result_label.config(text="❌ رقم غير صالح", fg="red")

# ==================== نافذة عرض جميع الطلاب ====================
class AllStudentsWindow:
    def __init__(self, parent, student_manager):
        self.student_manager = student_manager
        self.window = tk.Toplevel(parent)
        self.window.title("جميع الطلاب")
        self.window.geometry("1000x650")
        self.window.configure(bg="#2c3e50")
        
        main_frame = tk.Frame(self.window, bg="#2c3e50")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        stats = self.student_manager.get_statistics()
        
        title_frame = tk.Frame(main_frame, bg="#2c3e50")
        title_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(title_frame, text=f"📋 قائمة جميع الطلاب", 
                 font=("Arial", 16, "bold"), bg="#2c3e50", fg="white").pack(side=tk.LEFT)
        tk.Label(title_frame, text=f"العدد: {stats['total']} | ✅ ناجح: {stats['passed']} | ❌ راسب: {stats['failed']}", 
                 font=("Arial", 11), bg="#2c3e50", fg="#bdc3c7").pack(side=tk.RIGHT)
        
        table_frame = tk.Frame(main_frame, bg="#ecf0f1")
        table_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        columns = ("رقم الاكتتاب", "الاسم", "الفرقة", "الدرجة", "الحالة", "تاريخ الامتحان")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=20)
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)
        
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.refresh_table()
        
        btn_frame = tk.Frame(main_frame, bg="#2c3e50")
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="📊 عرض الإحصائيات", command=self.show_statistics,
                 bg="#3498db", fg="white", font=("Arial", 11), padx=15).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="🔄 تحديث", command=self.refresh_table,
                 bg="#2ecc71", fg="white", font=("Arial", 11), padx=15).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="إغلاق", command=self.window.destroy,
                 bg="#95a5a6", fg="white", font=("Arial", 11), padx=15).pack(side=tk.LEFT, padx=5)
    
    def refresh_table(self):
        for item in self.tree.get_children(): 
            self.tree.delete(item)
        for student in self.student_manager.get_all_students():
            self.tree.insert("", tk.END, values=(
                student.registration_number, student.full_name(), student.class_year, 
                f"{student.grade}/100", student.status, student.exam_date if student.exam_date else "---"
            ))
    
    def show_statistics(self):
        StatisticsWindow(self.window, self.student_manager)

# ==================== واجهة الامتحان الرئيسية ====================
class MainExamWindow:
    def __init__(self, parent, user_manager, exam_logic, student_manager):
        self.parent = parent
        self.user_manager = user_manager
        self.exam_logic = exam_logic
        self.student_manager = student_manager
        self.questions = self.exam_logic.get_questions()
        
        self.window = tk.Toplevel(parent)
        self.window.title("نظام الامتحانات الإلكتروني - أداء الامتحان (3000 طالب)")
        self.window.geometry("1200x800")
        self.window.configure(bg="#2c3e50")
        
        self.lock = threading.Lock()
        self.results = {}
        self.completed_count = 0
        self.total_students = 3000
        self.speed_factor = 1.0
        
        self.setup_ui()
    
    def setup_ui(self):
        main_frame = tk.Frame(self.window, bg="#2c3e50")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        info_frame = tk.Frame(main_frame, bg="#34495e", relief=tk.RAISED, bd=2)
        info_frame.pack(fill=tk.X, pady=10)
        tk.Label(info_frame, text=f"مرحباً: {self.user_manager.current_user['username']}", bg="#34495e", fg="white", font=("Arial", 12)).pack(side=tk.LEFT, padx=10)
        tk.Label(info_frame, text=f"عدد الطلاب: {self.total_students}", bg="#34495e", fg="white", font=("Arial", 12)).pack(side=tk.RIGHT, padx=10)
        
        speed_frame = tk.Frame(main_frame, bg="#2c3e50")
        speed_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(speed_frame, text="⚡ سرعة الامتحان:", font=("Arial", 11, "bold"),
                 bg="#2c3e50", fg="white").pack(side=tk.LEFT, padx=10)
        
        self.speed_var = tk.DoubleVar(value=1.0)
        self.speed_scale = tk.Scale(speed_frame, from_=0.1, to=3.0, resolution=0.1, 
                                     orient=tk.HORIZONTAL, variable=self.speed_var,
                                     length=200, bg="#2c3e50", fg="white", 
                                     command=self.update_speed)
        self.speed_scale.pack(side=tk.LEFT, padx=10)
        
        self.speed_label = tk.Label(speed_frame, text="عادي (1x)", 
                                    font=("Arial", 10), bg="#2c3e50", fg="#bdc3c7")
        self.speed_label.pack(side=tk.LEFT, padx=10)
        
        tk.Button(speed_frame, text="🐢 بطيء", command=lambda: self.set_speed(0.3),
                 bg="#3498db", fg="white", font=("Arial", 9)).pack(side=tk.LEFT, padx=2)
        tk.Button(speed_frame, text="⚡ عادي", command=lambda: self.set_speed(1.0),
                 bg="#2ecc71", fg="white", font=("Arial", 9)).pack(side=tk.LEFT, padx=2)
        tk.Button(speed_frame, text="🚀 سريع", command=lambda: self.set_speed(3.0),
                 bg="#e74c3c", fg="white", font=("Arial", 9)).pack(side=tk.LEFT, padx=2)
        
        btn_frame = tk.Frame(main_frame, bg="#2c3e50")
        btn_frame.pack(pady=10)
        
        self.btn_without_lock = tk.Button(btn_frame, text="🚫 تشغيل بدون قفل (Race Condition)", 
                                         command=lambda: threading.Thread(target=self.run_exam, args=(False,)).start(), 
                                         bg="#e74c3c", fg="white", font=("Arial", 11, "bold"), padx=15, pady=5)
        self.btn_without_lock.pack(side=tk.LEFT, padx=10)
        
        self.btn_with_lock = tk.Button(btn_frame, text="✅ تشغيل مع قفل (Mutex)", 
                                      command=lambda: threading.Thread(target=self.run_exam, args=(True,)).start(), 
                                      bg="#2ecc71", fg="white", font=("Arial", 11, "bold"), padx=15, pady=5)
        self.btn_with_lock.pack(side=tk.LEFT, padx=10)
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress_var, maximum=self.total_students)
        self.progress_bar.pack(fill=tk.X, pady=10)
        self.progress_label = tk.Label(main_frame, text="جاهز", bg="#2c3e50", fg="white")
        self.progress_label.pack()
        
        self.time_label = tk.Label(main_frame, text="⏱️ وقت التنفيذ: --", 
                                   bg="#2c3e50", fg="#f39c12", font=("Arial", 12, "bold"))
        self.time_label.pack(pady=5)
        
        result_frame = tk.LabelFrame(main_frame, text="النتائج (آخر 20)", 
                                     font=("Arial", 12, "bold"), bg="#ecf0f1", fg="#2c3e50")
        result_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        columns = ("رقم الاكتتاب", "الاسم", "الدرجة", "الحالة")
        self.tree = ttk.Treeview(result_frame, columns=columns, show="headings", height=10)
        for col in columns: 
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)
        
        scrollbar = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.status_label = tk.Label(main_frame, text="جاهز", bg="#2c3e50", fg="#bdc3c7")
        self.status_label.pack(pady=5)
        
        back_btn = tk.Button(main_frame, text="العودة", command=self.window.destroy,
                            bg="#95a5a6", fg="white", font=("Arial", 10))
        back_btn.pack(pady=5)
    
    def update_speed(self, *args):
        self.speed_factor = self.speed_var.get()
        speed_text = "بطيء" if self.speed_factor < 0.8 else "عادي" if self.speed_factor < 1.5 else "سريع"
        self.speed_label.config(text=f"{speed_text} ({self.speed_factor}x)")
    
    def set_speed(self, value):
        self.speed_var.set(value)
        self.update_speed()
    
    def update_progress(self):
        self.progress_var.set(self.completed_count)
        percentage = (self.completed_count / self.total_students) * 100
        self.progress_label.config(text=f"{self.completed_count}/{self.total_students} ({percentage:.1f}%)")
        self.window.update_idletasks()
    
    def simulate_student(self, student, use_lock):
        total_grade = 0
        for question in self.questions:
            time.sleep(random.uniform(0.01, 0.05) / self.speed_factor)
            if random.random() < 0.6:
                total_grade += 20
        
        exam_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        if use_lock:
            with self.lock:
                self.student_manager.update_student_result(student.registration_number, total_grade, exam_date)
                self.results[student.registration_number] = total_grade
        else:
            self.student_manager.update_student_result(student.registration_number, total_grade, exam_date)
            self.results[student.registration_number] = total_grade
        
        self.completed_count += 1
        self.window.after(0, self.update_progress)
        self.window.after(0, lambda: self.tree.insert("", 0, values=(
            student.registration_number, student.full_name(), f"{total_grade}/100", 
            "✅ ناجح" if total_grade >= 60 else "❌ راسب"
        )))
    
    def generate_students(self):
        first_names = ["أحمد", "محمد", "علي", "حسن", "حسين", "فاطمة", "زهراء", "نور", "ليلى", "سارة", 
                       "مريم", "آية", "ريما", "أسامة", "خالد", "يوسف", "عمر", "أمير", "لينا", "ديما"]
        last_names = ["محمود", "علي", "حسن", "حسين", "كريم", "ناصر", "عبد الله", "سليم", "عباس", "حمدان"]
        
        students = []
        for i in range(self.total_students):
            fname = random.choice(first_names)
            lname = random.choice(last_names)
            students.append(self.student_manager.add_student(f"{fname}_{i+1}", lname, "الثالثة"))
        return students
    
    def run_exam(self, use_lock):
        self.btn_without_lock.config(state=tk.DISABLED)
        self.btn_with_lock.config(state=tk.DISABLED)
        self.results.clear()
        self.completed_count = 0
        self.progress_var.set(0)
        
        for item in self.tree.get_children(): 
            self.tree.delete(item)
        
        mode = "مع قفل" if use_lock else "بدون قفل"
        self.status_label.config(text=f"بدء الامتحان - {mode}")
        self.window.update()
        
        students = self.generate_students()
        start = time.time()
        
        with ThreadPoolExecutor(max_workers=50) as executor:
            futures = [executor.submit(self.simulate_student, s, use_lock) for s in students]
            for future in as_completed(futures):
                future.result()
        
        elapsed = time.time() - start
        grades = list(self.results.values())
        avg_grade = sum(grades) / len(grades) if grades else 0
        passed_count = len([g for g in grades if g >= 60])
        
        self.time_label.config(text=f"⏱️ الوقت: {elapsed:.1f} ثانية")
        self.status_label.config(text="✅ انتهى")
        
        summary = f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        summary += f"انتهى امتحان {self.total_students} طالب\n"
        summary += f"الوقت: {elapsed:.1f} ثانية\n"
        summary += f"المتوسط: {avg_grade:.1f}/100\n"
        summary += f"ناجح: {passed_count}\n"
        summary += f"راسب: {len(grades)-passed_count}\n"
        summary += f"الوضع: {mode}\n"
        
        messagebox.showinfo("النتائج", summary)
        
        self.btn_without_lock.config(state=tk.NORMAL)
        self.btn_with_lock.config(state=tk.NORMAL)

# ==================== الواجهة الرئيسية ====================
class MainWindow:
    def __init__(self, parent, user_manager):
        self.parent = parent
        self.user_manager = user_manager
        self.exam_logic = ExamLogic()
        self.student_manager = StudentManager()
        
        global student_manager_global
        student_manager_global = self.student_manager
        
        self.window = tk.Toplevel(parent)
        self.window.title("نظام الامتحانات الإلكتروني")
        self.window.geometry("750x700")
        self.window.configure(bg="#2c3e50")
        
        self.setup_ui()
        
        # تشغيل خادم الويب
        self.start_web_server()
    
    def setup_ui(self):
        main_frame = tk.Frame(self.window, bg="#2c3e50")
        main_frame.pack(expand=True, fill=tk.BOTH, padx=40, pady=40)
        
        tk.Label(main_frame, text=f"مرحباً {self.user_manager.current_user['username']}", 
                 font=("Arial", 20, "bold"), bg="#2c3e50", fg="white").pack(pady=20)
        
        tk.Label(main_frame, text="نظام إدارة الامتحانات - 3000 طالب", 
                 font=("Arial", 14), bg="#2c3e50", fg="#bdc3c7").pack(pady=10)
        
        # إطار روابط الويب
        web_frame = tk.LabelFrame(main_frame, text="🌐 روابط الاستعلام عن النتائج (للطلاب)", 
                                   font=("Arial", 12, "bold"), bg="#34495e", fg="white", padx=15, pady=15)
        web_frame.pack(fill=tk.X, pady=15)
        
        # الرابط المحلي
        tk.Label(web_frame, text="📱 الرابط المحلي (للجهاز نفسه):", font=("Arial", 11),
                 bg="#34495e", fg="#bdc3c7").pack(anchor="w")
        
        local_link = tk.Label(web_frame, text="👉 http://localhost:5000 👈", 
                              font=("Arial", 13, "bold"), bg="#34495e", fg="#3498db", cursor="hand2")
        local_link.pack(anchor="w", pady=5)
        local_link.bind("<Button-1>", lambda e: webbrowser.open("http://localhost:5000"))
        
        tk.Label(web_frame, text="💡 انسخ هذا الرابط وضعه في المتصفح", 
                 font=("Arial", 9), bg="#34495e", fg="#f39c12").pack(anchor="w")
        
        # الرابط للشبكة
        try:
            hostname = socket.gethostname()
            local_ip = socket.gethostbyname(hostname)
            
            tk.Label(web_frame, text="🌐 رابط الشبكة (للأجهزة الأخرى على نفس الواي فاي):", 
                     font=("Arial", 11), bg="#34495e", fg="#bdc3c7").pack(anchor="w", pady=(10,0))
            
            network_link = tk.Label(web_frame, text=f"👉 http://{local_ip}:5000 👈", 
                                    font=("Arial", 13, "bold"), bg="#34495e", fg="#2ecc71", cursor="hand2")
            network_link.pack(anchor="w", pady=5)
            network_link.bind("<Button-1>", lambda e: webbrowser.open(f"http://{local_ip}:5000"))
            
            tk.Label(web_frame, text="⭐ يمكن للطلاب فتح هذا الرابط على هواتفهم", 
                     font=("Arial", 9), bg="#34495e", fg="#f39c12").pack(anchor="w")
        except:
            pass
        
        tk.Label(web_frame, text="\n📌 ملاحظة: الرابط يعمل فقط أثناء تشغيل هذا البرنامج", 
                 font=("Arial", 9), bg="#34495e", fg="#e74c3c").pack(anchor="w", pady=(10,0))
        
        # الأزرار
        buttons = [
            ("📝 أداء الامتحان (3000 طالب)", self.open_exam),
            ("🔍 بحث برقم الاكتتاب", self.open_search),
            ("📋 عرض جميع الطلاب", self.open_all_students),
            ("📊 إحصائيات متقدمة", self.open_statistics),
            ("🌐 فتح رابط البحث في المتصفح", self.open_web_browser),
            ("🚪 تسجيل الخروج", self.logout)
        ]
        
        for text, cmd in buttons:
            tk.Button(main_frame, text=text, command=cmd, 
                     bg="#34495e", fg="white", font=("Arial", 11, "bold"), 
                     padx=20, pady=8, width=30).pack(pady=5)
    
    def start_web_server(self):
        """تشغيل خادم الويب"""
        def run():
            start_web_server()
        
        thread = threading.Thread(target=run, daemon=True)
        thread.start()
        time.sleep(1)  # انتظار بدء الخادم
    
    def open_web_browser(self):
        """فتح المتصفح على رابط البحث"""
        webbrowser.open("http://localhost:5000")
    
    def open_exam(self):
        MainExamWindow(self.window, self.user_manager, self.exam_logic, self.student_manager)
    
    def open_search(self):
        SearchStudentWindow(self.window, self.student_manager)
    
    def open_all_students(self):
        AllStudentsWindow(self.window, self.student_manager)
    
    def open_statistics(self):
        if len(self.student_manager.get_all_students()) > 0:
            StatisticsWindow(self.window, self.student_manager)
        else:
            messagebox.showinfo("تنبيه", "لا توجد بيانات، قم بتشغيل الامتحان أولاً!")
    
    def logout(self):
        self.user_manager.logout()
        self.window.destroy()
        root = tk.Tk()
        root.withdraw()
        LoginWindow(root, self.user_manager)
        root.mainloop()

# ==================== نافذة تسجيل الدخول ====================
class LoginWindow:
    def __init__(self, parent, user_manager):
        self.parent = parent
        self.user_manager = user_manager
        self.window = tk.Toplevel(parent)
        self.window.title("تسجيل الدخول")
        self.window.geometry("400x400")
        self.window.configure(bg="#2c3e50")
        
        main_frame = tk.Frame(self.window, bg="#2c3e50")
        main_frame.pack(expand=True, fill=tk.BOTH, padx=40, pady=40)
        
        tk.Label(main_frame, text="🔐 نظام الامتحانات", 
                 font=("Arial", 18, "bold"), bg="#2c3e50", fg="white").pack(pady=20)
        
        tk.Label(main_frame, text="اسم المستخدم:", bg="#2c3e50", fg="white", font=("Arial", 12)).pack(anchor="w")
        self.username_entry = tk.Entry(main_frame, font=("Arial", 12))
        self.username_entry.pack(fill=tk.X, pady=5)
        
        tk.Label(main_frame, text="كلمة المرور:", bg="#2c3e50", fg="white", font=("Arial", 12)).pack(anchor="w", pady=(10,0))
        self.password_entry = tk.Entry(main_frame, font=("Arial", 12), show="*")
        self.password_entry.pack(fill=tk.X, pady=5)
        
        tk.Button(main_frame, text="دخول", command=self.login, 
                 bg="#3498db", fg="white", font=("Arial", 12, "bold"), 
                 padx=20, pady=5).pack(pady=20)
        
        info_frame = tk.Frame(main_frame, bg="#34495e", relief=tk.SUNKEN, bd=1)
        info_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(info_frame, text="📝 معلومات الدخول:", font=("Arial", 10, "bold"),
                 bg="#34495e", fg="white").pack(anchor="w", padx=10, pady=5)
        tk.Label(info_frame, text="المعلم: admin / admin123", font=("Arial", 9),
                 bg="#34495e", fg="#bdc3c7").pack(anchor="w", padx=10)
    
    def login(self):
        success, msg = self.user_manager.login(self.username_entry.get(), self.password_entry.get())
        if success:
            messagebox.showinfo("نجاح", msg)
            self.window.destroy()
            MainWindow(self.parent, self.user_manager)
        else:
            messagebox.showerror("خطأ", msg)

# ==================== تشغيل البرنامج ====================
if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    user_manager = UserManager()
    LoginWindow(root, user_manager)
    root.mainloop()