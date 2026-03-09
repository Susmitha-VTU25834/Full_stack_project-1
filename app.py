from flask import Flask, render_template, request, session, redirect, url_for, send_file
from datetime import datetime
import sqlite3
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from io import BytesIO

app = Flask(__name__)
app.secret_key = "quiz_secret_key"

# ------------------ DATABASE INIT ------------------
def init_db():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS scores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        score INTEGER,
        total INTEGER,
        date TEXT
    )''')
    conn.commit()
    conn.close()

init_db()

# ------------------ QUESTIONS ------------------
questions = {
    "technical": {
        "Easy": [
            {"q": "Which data structure is used in recursion?", "options": ["Queue", "Stack", "Heap", "Graph"], "answer": 1, "explanation": "Recursion uses the call stack to keep track of function calls."},
            {"q": "Which SQL command removes a table?", "options": ["DELETE", "DROP", "REMOVE", "TRUNCATE"], "answer": 1, "explanation": "DROP TABLE deletes the table completely from the database."},
            {"q": "Which principle does a Stack follow?", "options": ["FIFO", "LIFO", "Random", "Circular"], "answer": 1, "explanation": "Stack follows Last-In-First-Out (LIFO) principle."},
            {"q": "Which language is used for web page structure?", "options": ["Python", "HTML", "C++", "Java"], "answer": 1, "explanation": "HTML is the standard markup language for creating web pages."},
            {"q": "Which of the following is a version control system?", "options": ["Git", "Docker", "Jenkins", "Nginx"], "answer": 0, "explanation": "Git is used to track changes in source code."},
            {"q": "Which symbol is used to end a statement in Python?", "options": [";", ".", ":", ","], "answer": 0, "explanation": "Python uses ; optionally to separate statements."},
            {"q": "Which operator is used for assignment in Python?", "options": ["=", "==", ":=", "<-"], "answer": 0, "explanation": "The '=' operator assigns values to a variable."}
        ],
        "Medium": [
            {"q": "What does HTTP stand for?", "options": ["HyperText Transfer Protocol", "Hyperlink Transfer Protocol", "High Transfer Text Protocol", "Hyper Text Transmission Protocol"], "answer": 0, "explanation": "HTTP is the foundation of data communication for the web."},
            {"q": "Which data type allows storing multiple values in Python?", "options": ["List", "Integer", "Float", "Boolean"], "answer": 0, "explanation": "Lists can store multiple values."},
            {"q": "Which HTTP status code indicates success?", "options": ["404", "200", "500", "301"], "answer": 1, "explanation": "200 OK indicates a successful HTTP request."},
            {"q": "Which keyword is used to define a function in Python?", "options": ["func", "def", "function", "define"], "answer": 1, "explanation": "The 'def' keyword defines a function."},
            {"q": "Which HTML tag is used for a paragraph?", "options": ["<p>", "<h1>", "<div>", "<span>"], "answer": 0, "explanation": "The <p> tag defines a paragraph."},
            {"q": "Which operator is used for exponentiation in Python?", "options": ["^", "**", "exp()", "pow()"], "answer": 1, "explanation": "Python uses ** for exponentiation."},
            {"q": "Which SQL command retrieves data from a table?", "options": ["SELECT", "GET", "FIND", "EXTRACT"], "answer": 0, "explanation": "SELECT retrieves data from a database."}
        ],
        "Hard": [
            {"q": "What does TCP guarantee?", "options": ["No guarantee", "Reliable delivery", "Fastest delivery", "Stateless communication"], "answer": 1, "explanation": "TCP ensures packets are delivered in order.", "hint": "Think of reliable communication in internet protocols."},
            {"q": "Which sorting algorithm has O(n log n) average case?", "options": ["Bubble Sort", "Merge Sort", "Selection Sort", "Insertion Sort"], "answer": 1, "explanation": "Merge Sort has O(n log n) average complexity.", "hint": "Divide and conquer approach."},
            {"q": "What is the output of 2 ** 3 ** 2 in Python?", "options": ["64", "512", "16", "256"], "answer": 1, "explanation": "Exponentiation is right associative: 2**(3**2)=512.", "hint": "Python exponentiation is right-to-left."},
            {"q": "Which HTTP method updates resources?", "options": ["GET", "POST", "PUT", "DELETE"], "answer": 2, "explanation": "PUT updates resources on the server.", "hint": "Think RESTful APIs."},
            {"q": "Which layer of OSI handles routing?", "options": ["Transport", "Network", "Data Link", "Application"], "answer": 1, "explanation": "Network layer is responsible for routing.", "hint": "Layer responsible for IP addresses."},
            {"q": "What is the time complexity of binary search?", "options": ["O(n)", "O(log n)", "O(n log n)", "O(1)"], "answer": 1, "explanation": "Binary search divides the array in half each time.", "hint": "Divide and conquer strategy."},
            {"q": "Which protocol is used for secure web browsing?", "options": ["HTTP", "HTTPS", "FTP", "SMTP"], "answer": 1, "explanation": "HTTPS is the secure version of HTTP.", "hint": "SSL/TLS secured protocol."}
        ]
    },
    "aptitude": {
        "Easy": [
            {"q": "What is 15 + 27?", "options": ["32", "42", "40", "52"], "answer": 1, "explanation": "15 + 27 = 42"},
            {"q": "Largest among 3,7,2,5?", "options": ["2", "3", "5", "7"], "answer": 3, "explanation": "7 is the largest number."},
            {"q": "What is 12 - 7?", "options": ["4", "5", "6", "7"], "answer": 1, "explanation": "12 - 7 = 5"},
            {"q": "5 × 6 = ?", "options": ["11", "30", "25", "35"], "answer": 1, "explanation": "5 × 6 = 30"},
            {"q": "10 ÷ 2 = ?", "options": ["2", "4", "5", "6"], "answer": 2, "explanation": "10 ÷ 2 = 5"},
            {"q": "Next in sequence: 2,4,6,8,?", "options": ["9", "10", "11", "12"], "answer": 1, "explanation": "Sequence increases by 2."},
            {"q": "What is 7 + 5?", "options": ["10", "11", "12", "13"], "answer": 2, "explanation": "7 + 5 = 12"}
        ],
        "Medium": [
            {"q": "Train travels 60 km in 1.5 h, speed?", "options": ["40 km/h", "50 km/h", "60 km/h", "45 km/h"], "answer": 0, "explanation": "Speed = Distance/Time = 60/1.5 = 40 km/h"},
            {"q": "Next number: 2,4,8,16,?", "options": ["20", "32", "24", "30"], "answer": 1, "explanation": "Series multiplies by 2 each time."},
            {"q": "25% of 200?", "options": ["25", "50", "75", "100"], "answer": 3, "explanation": "25% of 200 = 50"},
            {"q": "If 3x=12, x=?", "options": ["2", "3", "4", "6"], "answer": 2, "explanation": "3x = 12 ⇒ x=4"},
            {"q": "Next number: 5,10,15,20,?", "options": ["22", "24", "25", "30"], "answer": 2, "explanation": "Sequence increases by 5."},
            {"q": "Fibonacci: 1,1,2,3,5,?", "options": ["7","8","9","10"], "answer": 1, "explanation": "Next Fibonacci number is 8."},
            {"q": "If a=b=5, a*b=?", "options": ["5","10","20","25"], "answer": 3, "explanation": "5*5=25"}
        ],
        "Hard": [
            {"q": "A bag has 4 red,5 blue,6 green balls. P(red)?", "options": ["4/15","1/3","1/2","4/6"], "answer": 0, "explanation": "Probability = favorable/total = 4/15", "hint": "Count total balls and favorable ones."},
            {"q": "Solve 3x+7=22", "options": ["3","5","7","6"], "answer": 1, "explanation": "3x=15 ⇒ x=5", "hint": "Isolate x."},
            {"q": "Next number: 5,10,20,40,?", "options": ["60","80","70","100"], "answer": 1, "explanation": "Each term ×2 = next term", "hint": "Multiply previous by 2."},
            {"q": "Probability of rolling even number on dice?", "options": ["1/2","1/3","1/4","2/3"], "answer": 0, "explanation": "Even numbers 2,4,6 out of 6", "hint": "Favorable/Total outcomes."},
            {"q": "If 5x-3=2x+6, x=?", "options": ["2","3","4","5"], "answer": 1, "explanation": "3x=9 ⇒ x=3", "hint": "Move variables to one side."},
            {"q": "Train travels 90 km in 1.5 h, speed?", "options": ["50","55","60","65"], "answer": 2, "explanation": "Speed = 90/1.5=60", "hint": "Distance/time."},
            {"q": "Box has 10 balls:4 red,6 white. P(white)?", "options": ["2/5","3/5","1/2","4/5"], "answer": 1, "explanation": "6/10=3/5", "hint": "Favorable/total."}
        ]
    }
}

# ------------------ ROUTES ------------------
@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method=='POST':
        username=request.form['username']
        password=request.form['password']
        conn=sqlite3.connect('users.db')
        cursor=conn.cursor()
        try:
            cursor.execute("INSERT INTO users(username,password) VALUES(?,?)",(username,password))
            conn.commit()
        except sqlite3.IntegrityError:
            return "Username already exists"
        finally:
            conn.close()
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        username=request.form['username']
        password=request.form['password']
        conn=sqlite3.connect('users.db')
        cursor=conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username=? AND password=?",(username,password))
        user=cursor.fetchone()
        conn.close()
        if user:
            session['username']=username
            return redirect(url_for('quiz'))
        else:
            return "Invalid Username or Password"
    return render_template('login.html')

@app.route('/quiz',methods=['GET','POST'])
def quiz():
    if 'username' not in session:
        return redirect(url_for('login'))

    if request.method=='POST':
        quiz_type=request.form.get("quiz_type")
        difficulty=request.form.get("difficulty")
        if quiz_type and difficulty:
            selected_questions=questions.get(quiz_type,{}).get(difficulty,[])
            for q in selected_questions:
                q['difficulty']=difficulty
            session['quiz_questions']=selected_questions
            session['quiz_type']=quiz_type
            session['difficulty']=difficulty
        else:
            selected_questions=session.get('quiz_questions',[])
    else:
        selected_questions=session.get('quiz_questions',[])

    return render_template("quiz.html", questions=selected_questions)

@app.route('/submit',methods=['POST'])
def submit():
    if 'username' not in session:
        return redirect(url_for('login'))

    quiz_questions=session.get('quiz_questions',[])
    score=0
    total=len(quiz_questions)
    details=[]

    for i,q in enumerate(quiz_questions):
        selected=request.form.get(f"q{i}")
        correct_index=q["answer"]
        selected_index=int(selected) if selected is not None else -1
        if selected_index==correct_index:
            score+=1
        details.append({
            "question":q["q"],
            "selected":selected_index,
            "correct_answer":q["options"][correct_index],
            "options":q["options"],
            "explanation":q.get("explanation",""),
            "difficulty":q.get("difficulty",session.get('difficulty',''))
        })

    percentage=round((score/total)*100,2) if total else 0
    result="PASS" if percentage>=50 else "FAIL"

    session.update({'score':score,'total':total,'percentage':percentage,'result':result,'details':details})

    conn=sqlite3.connect('users.db')
    cursor=conn.cursor()
    cursor.execute("INSERT INTO scores(username,score,total,date) VALUES(?,?,?,?)",(session['username'],score,total,datetime.now().strftime("%d-%m-%Y %H:%M:%S")))
    conn.commit()
    conn.close()

    return render_template("result.html",score=score,total=total,percentage=percentage,result=result,details=details)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/certificate')
def certificate():
    if 'username' not in session:
        return redirect(url_for('login'))

    username=session.get('username')
    score=session.get('score',0)
    total=session.get('total',0)
    percentage=session.get('percentage',0)

    buffer=BytesIO()
    doc=SimpleDocTemplate(buffer,pagesize=landscape(A4))
    elements=[]
    styles=getSampleStyleSheet()
    title_style=ParagraphStyle('TitleStyle',parent=styles['Title'],fontSize=28,alignment=1,textColor=colors.darkblue)
    normal_center=ParagraphStyle('NormalCenter',parent=styles['Normal'],fontSize=16,alignment=1)
    bold_name=ParagraphStyle('BoldName',parent=styles['Normal'],fontSize=22,alignment=1)

    elements.append(Spacer(1,1.2*inch))
    elements.append(Paragraph("CERTIFICATE OF ACHIEVEMENT",title_style))
    elements.append(Spacer(1,0.8*inch))
    elements.append(Paragraph("This is to certify that",normal_center))
    elements.append(Spacer(1,0.3*inch))
    elements.append(Paragraph(f"<b>{username.upper()}</b>",bold_name))
    elements.append(Spacer(1,0.5*inch))
    if percentage>=50:
        elements.append(Paragraph("has successfully completed the Online Quiz.",normal_center))
    else:
        elements.append(Paragraph("has attempted the Online Quiz.",normal_center))
    elements.append(Spacer(1,0.3*inch))
    elements.append(Paragraph(f"Score: <b>{score} / {total}</b>",normal_center))
    elements.append(Spacer(1,0.3*inch))
    elements.append(Paragraph(f"Percentage: <b>{percentage}%</b>",normal_center))
    elements.append(Spacer(1,1*inch))
    elements.append(Paragraph(f"Date: {datetime.now().strftime('%d %B %Y')}",normal_center))

    def draw_border(canvas_obj,doc):
        width,height=landscape(A4)
        canvas_obj.setStrokeColor(colors.HexColor("#C5A000"))
        canvas_obj.setLineWidth(6)
        canvas_obj.rect(20,20,width-40,height-40)
        canvas_obj.setLineWidth(2)
        canvas_obj.rect(40,40,width-80,height-80)

    doc.build(elements,onFirstPage=draw_border)
    buffer.seek(0)
    return send_file(buffer,as_attachment=True,download_name=f"certificate_{username}.pdf",mimetype='application/pdf')

if __name__=="__main__":
    app.run(debug=True)