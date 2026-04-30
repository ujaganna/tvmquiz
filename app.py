import streamlit as st
import time
import sqlite3
import pandas as pd
import random
import math
import json
import datetime

# Database setup 
DATABASE_NAME = 'tvm_quiz.db'

def init_db():
    conn = sqlite3.connect(DATABASE_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS quiz_data (
            roll_number TEXT PRIMARY KEY,
            question_params TEXT, -- Stores JSON string of all random numbers for all questions
            student_answers TEXT, -- Stores JSON string of student answers
            marks INTEGER,
            last_saved_at TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

def get_db_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row # This allows access to columns by name
    return conn

# --- Streamlit App ---

# --- Question Generation Functions ---

# Helper function to round numbers with specific precision
def generate_q1():
    r = random.randint(5, 15) / 100.0  # Interest rate between 5% and 15%
    n = random.randint(3, 10)         # Time in years between 3 and 10
    pvif = 1 / ((1 + r)**n)
    question_text = (
        f"**Question 1:** \n"
        f"What is the Present Value Interest Factor (PVIF) for a single sum if the interest rate is {int(r*100)}% per year and the time period is {n} years? "
        f"(Round your answer to 2 decimal places.)"
    )
    correct_answer = round(pvif, 2)
    return {"type": "PVIF", "params": {"r": r, "n": n}, "question": question_text, "answer": correct_answer, "col_names": ['q1_r', 'q1_n']}

# Q2: Calculate Future Value (FV = PV * FVIF)
def generate_q2():
    pv = random.randint(1000, 5000) * 100 # Present value between 100,000 and 500,000
    r = random.randint(4, 12) / 100.0     # Interest rate between 4% and 12%
    n = random.randint(5, 15)             # Time in years between 5 and 15
    fv = pv * ((1 + r)**n)
    question_text = (
        f"**Question 2:** \n"
        f"You invest ${pv:,.2f} today at an annual interest rate of {int(r*100)}% for {n} years. "
        f"What will be the future value of your investment? "
        f"(Round your answer to 2 decimal places.)"
    )
    correct_answer = round(fv, 2)
    return {"type": "FV", "params": {"pv": pv, "r": r, "n": n}, "question": question_text, "answer": correct_answer, "col_names": ['q2_pv', 'q2_r', 'q2_n']}

# Q3: Calculate Present Value of an Annuity (PVA = PMT * PVIFA)
def generate_q3():
    pmt = random.randint(500, 2000)      # Amount per period between 500 and 2000
    r = random.randint(6, 10) / 100.0    # Interest rate between 6% and 10%
    n = random.randint(8, 20)            # Time in years between 8 and 20
    if r == 0: # Avoid division by zero, though r is unlikely to be 0 with random.randint
        pva = pmt * n
    else:
        pva = pmt * ((1 - (1 + r)**-n) / r)
    question_text = (
        f"**Question 3:** \n"
        f"You will receive ${pmt:,.2f} at the end of each year for {n} years. "
        f"If the appropriate discount rate is {int(r*100)}% per year, what is the present value of this annuity? "
        f"(Round your answer to 2 decimal places.)"
    )
    correct_answer = round(pva, 2)
    return {"type": "PVA", "params": {"pmt": pmt, "r": r, "n": n}, "question": question_text, "answer": correct_answer, "col_names": ['q3_pmt', 'q3_r', 'q3_n']}

# Placeholder for other question generation functions (Q4-Q8)
def generate_q4():
    # FVIFA Amount per period, time and interest rate given, to calculate FVA
    pmt = random.randint(100, 500)
    r = random.randint(5, 12) / 100.0
    n = random.randint(5, 15)
    if r == 0:
        fva = pmt * n
    else:
        fva = pmt * (((1 + r)**n - 1) / r)
    question_text = (
        f"**Question 4:** \n"
        f"You plan to deposit ${pmt:,.2f} at the end of each year into an account that earns {int(r*100)}% annual interest. "
        f"How much will you have in the account after {n} years? "
        f"(Round your answer to 2 decimal places.)"
    )
    correct_answer = round(fva, 2)
    return {"type": "FVA", "params": {"pmt": pmt, "r": r, "n": n}, "question": question_text, "answer": correct_answer, "col_names": ['q4_pmt', 'q4_r', 'q4_n']}

def generate_q5():
    # Amortization, PVA, time and interest given, to calculate Amount per period
    pva = random.randint(50000, 200000) * 100
    r = random.randint(3, 8) / 100.0
    n = random.randint(10, 30)
    if r == 0:
        pmt = pva / n
    else:
        pmt = pva / ((1 - (1 + r)**-n) / r)
    question_text = (
        f"**Question 5:** \n"
        f"You are taking out a loan of ${pva:,.2f} to be repaid over {n} years. "
        f"If the annual interest rate is {int(r*100)}%, what will be your equal annual payment? "
        f"(Round your answer to 2 decimal places.)"
    )
    correct_answer = round(pmt, 2)
    return {"type": "PMT_Amortization", "params": {"pva": pva, "r": r, "n": n}, "question": question_text, "answer": correct_answer, "col_names": ['q5_pva', 'q5_r', 'q5_n']}

def generate_q6():
    # Equivalent Annual Rate (EAR), number of times and interest given, to calculate EAR
    # Assuming 'interest' here means nominal annual interest rate (APR)
    apr = random.randint(5, 15) / 100.0
    m_options = [2, 4, 12] # Semi-annual, quarterly, monthly, daily
    m = random.choice(m_options)
    if m == 2: compounding_period = "semi-annually"
    elif m == 4: compounding_period = "quarterly"
    else: compounding_period = "monthly"

    ear = (1 + (apr / m))**m - 1
    question_text = (
        f"**Question 6:** \n"
        f"Calculate the Effective Annual Rate (EAR) for a nominal annual interest rate of {int(apr*100)}% "
        f"compounded {compounding_period}. "
        f"(Round your answer to 4 decimal places. Enter your answer as a number, e.g., 0.1010 for 10.10%. Example: If your answer is 10.10%, enter 0.1010)"
    )
    correct_answer = round(ear, 4)
    return {"type": "EAR", "params": {"apr": apr, "m": m}, "question": question_text, "answer": correct_answer, "col_names": ['q6_apr', 'q6_m']}

def generate_q7():
    # Obtaining the Interest Rate using Interpolation, given PVA, AMOUNT And time
    # This is complex for direct calculation and usually involves trial and error or financial calculator.
    # For simplicity, we'll generate r and n, then calculate PMT, and ask for r.
    # Students would typically use interpolation or iterative methods.
    # Here, we will provide a range for interpolation and the actual 'r' as the answer.

    # Generate a 'true' interest rate (r_true) and years (n)
    r_true = random.randint(50, 100) / 1000.0 # 5% to 10%
    n = random.randint(10, 20)
    pmt = random.randint(100, 500)

    # Calculate PVA based on r_true and n
    if r_true == 0:
        pva = pmt * n
    else:
        pva = pmt * ((1 - (1 + r_true)**-n) / r_true)

    question_text = (
        "**Question 7:**\n"
        f"You are offered an annuity that pays $" + str(f"{pmt:,.2f}") + " at the end of each year for " + str(n) + " years. "
        f"If the present value of this annuity is $" + str(f"{round(pva, 2):,.2f}") + ", what is the implied annual interest rate? "
        "(Round your answer to 4 decimal places. Provide your answer as a decimal, e.g., 0.1010 for 10.10%. Example: If your answer is 10.10%, enter 0.1010)"
    )
    correct_answer = round(r_true, 4)
    return {"type": "Interest_Rate_Interpolation", "params": {"pva": pva, "pmt": pmt, "n": n, "r_true": r_true}, "question": question_text, "answer": correct_answer, "col_names": ['q7_pva', 'q7_pmt', 'q7_n']}

def generate_q8():
    # Continuous compounding, given the interest rate and time and present value, to calculate future value
    pv = random.randint(1000, 10000) * 10
    r = random.randint(4, 10) / 100.0
    n = random.randint(2, 8)
    fv = pv * math.exp(r * n)
    question_text = (
        f"**Question 8:** \n"
        f"What is the future value of ${pv:,.2f} invested for {n} years at an annual interest rate of {int(r*100)}% compounded continuously? "
        f"(Round your answer to 2 decimal places.)"
    )
    correct_answer = round(fv, 2)
    return {"type": "Continuous_Compounding", "params": {"pv": pv, "r": r, "n": n}, "question": question_text, "answer": correct_answer, "col_names": ['q8_pv', 'q8_r', 'q8_n']}

# Master function to generate all questions
def generate_all_questions():
    questions = [
        generate_q1(),
        generate_q2(),
        generate_q3(),
        generate_q4(),
        generate_q5(),
        generate_q6(),
        generate_q7(),
        generate_q8()
    ]
    return questions

st.set_page_config(layout="wide", page_title="TVM Quiz")
st.title("Time Value of Money Quiz")

# Session state initialization
if 'roll_number_submitted' not in st.session_state:
    st.session_state.roll_number_submitted = False
if 'roll_number' not in st.session_state:
    st.session_state.roll_number = ""
if 'question_data' not in st.session_state:
    st.session_state.question_data = {}
if 'student_answers' not in st.session_state:
    st.session_state.student_answers = {}
if 'quiz_completed' not in st.session_state:
    st.session_state.quiz_completed = False
if 'marks' not in st.session_state:
    st.session_state.marks = None
if 'last_autosave_time' not in st.session_state:
    st.session_state.last_autosave_time = datetime.datetime.now()
if 'saved_student_answers' not in st.session_state:
    st.session_state.saved_student_answers = {}
if 'quiz_completed_pending_confirmation' not in st.session_state:
    st.session_state.quiz_completed_pending_confirmation = False


# --- Roll Number Input and Admin Logic ---
if not st.session_state.roll_number_submitted:
    with st.form("roll_number_form"):
        st.session_state.roll_number = st.text_input("Enter your Roll Number:", key="roll_input").strip()
        submit_roll = st.form_submit_button("Start Quiz / Admin Login")

        if submit_roll:
            if not st.session_state.roll_number:
                st.error("Roll number cannot be empty.")
            elif st.session_state.roll_number == "admin001":
                st.session_state.roll_number_submitted = True
                st.success("Admin login successful.")
            else:
                conn = get_db_connection()
                c = conn.cursor()
                c.execute("SELECT * FROM quiz_data WHERE roll_number = ?", (st.session_state.roll_number,))
                existing_entry = c.fetchone()
                conn.close()

                if existing_entry:
                    st.error(f"Roll number '{st.session_state.roll_number}' already exists in the database. Please use a different roll number or contact support if this is an error.")
                else:
                    st.session_state.roll_number_submitted = True
                    st.success(f"Roll Number {st.session_state.roll_number} accepted. Starting quiz...")
                    st.session_state.question_data = {"dummy": "data"}


# --- Admin Dashboard ---
if st.session_state.get("roll_number_submitted", False) and st.session_state.get("roll_number", "") == "admin001":
    st.header("Admin Dashboard")

    # Clear Data Button with Confirmation
    if 'admin_clear_data_confirm' not in st.session_state:
        st.session_state.admin_clear_data_confirm = False
    if 'admin_clear_data_ok' not in st.session_state:
        st.session_state.admin_clear_data_ok = False

    if not st.session_state.admin_clear_data_confirm:
        if st.button("Clear All Student Data", key="clear_data_btn"):
            st.session_state.admin_clear_data_confirm = True
    else:
        st.warning("Are you sure you want to clear all student data? This cannot be undone.")
        col_ok, col_cancel = st.columns(2)
        with col_ok:
            if st.button("OK", key="clear_data_ok"):
                st.session_state.admin_clear_data_ok = True
        with col_cancel:
            if st.button("Cancel", key="clear_data_cancel"):
                st.session_state.admin_clear_data_confirm = False
                st.session_state.admin_clear_data_ok = False
                st.info("Clear data cancelled.")

    # Perform data clear if confirmed
    if st.session_state.admin_clear_data_ok:
        conn = get_db_connection()
        c = conn.cursor()
        try:
            c.execute("DELETE FROM quiz_data WHERE roll_number != 'admin001'")
            conn.commit()
            st.success("All student data cleared.")
        except Exception as e:
            st.error(f"Error clearing data: {e}")
        finally:
            conn.close()
        st.session_state.admin_clear_data_confirm = False
        st.session_state.admin_clear_data_ok = False

    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT roll_number, marks, last_saved_at FROM quiz_data WHERE roll_number != 'admin001' ORDER BY last_saved_at DESC")
    students = c.fetchall()
    conn.close()
    if students:
        st.subheader("Student Submissions")
        student_df = pd.DataFrame(students, columns=["Roll Number", "Score", "Answered At"])
        selected_student = st.selectbox("Select a student to view details:", student_df["Roll Number"].tolist())
        st.dataframe(student_df)
        if selected_student:
            conn = get_db_connection()
            c = conn.cursor()
            c.execute("SELECT * FROM quiz_data WHERE roll_number = ?", (selected_student,))
            student_row = c.fetchone()
            conn.close()
            if student_row:
                st.markdown(f"### Details for {selected_student}")
                st.markdown(f"**Answered At:** {student_row['last_saved_at']}")
                st.markdown(f"**Score:** {student_row['marks']}")
                st.markdown("**Answers:**")
                answers = json.loads(student_row['student_answers']) if student_row['student_answers'] else {}
                params = json.loads(student_row['question_params']) if student_row['question_params'] else {}
                for idx, (k, v) in enumerate(answers.items()):
                    st.markdown(f"Q{int(idx)+1}: {v}")
                st.markdown("**Question Parameters:**")
                st.json(params)
    else:
        st.info("No student submissions yet.")

# --- Student Quiz Logic ---
elif st.session_state.get("roll_number_submitted", False):
    # --- Timer Setup ---
    if 'quiz_start_time' not in st.session_state:
        st.session_state.quiz_start_time = datetime.datetime.now()
    if 'quiz_end_time' not in st.session_state:
        st.session_state.quiz_end_time = st.session_state.quiz_start_time + datetime.timedelta(minutes=20)

    now = datetime.datetime.now()
    time_left = st.session_state.quiz_end_time - now
    minutes, seconds = divmod(max(0, int(time_left.total_seconds())), 60)
    st.warning(f"Time left: {minutes:02d}:{seconds:02d}")

    # Auto-submit if time is up
    if time_left.total_seconds() <= 0 and not st.session_state.get('quiz_completed', False):
        st.session_state.quiz_completed = True
        st.session_state.quiz_completed_pending_confirmation = False
        st.info("Time is up! Quiz auto-submitted.")

    # Generate questions only once per student session
    if not st.session_state.question_data or st.session_state.question_data == {"dummy": "data"}:
        st.session_state.question_data = generate_all_questions()
        st.session_state.student_answers = {str(i): "" for i in range(len(st.session_state.question_data))}
        st.session_state.last_autosave_time = datetime.datetime.now()
        st.session_state.saved_student_answers = {}

    st.subheader("Quiz Questions")

    # Display questions and get answers outside a form to allow real-time updates to session_state
    current_student_answers_display = {}
    for i, q in enumerate(st.session_state.question_data):
        st.markdown(q["question"])
        current_student_answers_display[str(i)] = st.text_input("Your Answer:", value=st.session_state.student_answers.get(str(i), ""), key=f"q_{i}", disabled=st.session_state.get('quiz_completed', False))
        st.markdown("---")

    st.session_state.student_answers = current_student_answers_display

    # --- Autosave logic ---
    if not st.session_state.quiz_completed and not st.session_state.quiz_completed_pending_confirmation:
        current_time = datetime.datetime.now()
        answers_changed = (st.session_state.student_answers != st.session_state.saved_student_answers)
        time_for_autosave = (current_time - st.session_state.last_autosave_time).total_seconds() >= 10

        if answers_changed and time_for_autosave:
            conn = get_db_connection()
            c = conn.cursor()

            flat_question_params = {}
            for q_idx, q_data in enumerate(st.session_state.question_data):
                for param_name in q_data.get('col_names', []):
                    original_param_key = param_name.split('_', 1)[1]
                    flat_question_params[param_name] = q_data['params'].get(original_param_key, None)

            question_params_json = json.dumps(flat_question_params)
            student_answers_json = json.dumps(st.session_state.student_answers)
            last_saved = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            try:
                c.execute(
                    "INSERT OR REPLACE INTO quiz_data (roll_number, question_params, student_answers, marks, last_saved_at) VALUES (?, ?, ?, ?, ?)",
                    (st.session_state.roll_number, question_params_json, student_answers_json, st.session_state.marks, last_saved)
                )
                conn.commit()
                st.session_state.last_autosave_time = current_time
                st.session_state.saved_student_answers = st.session_state.student_answers.copy()
                st.success(f"Autosaved progress at {last_saved}!")
            except sqlite3.Error as e:
                st.error(f"Error autosaving progress: {e}")
            finally:
                conn.close()

    # --- Complete Quiz section ---
    if not st.session_state.quiz_completed and time_left.total_seconds() > 0:
        if not st.session_state.quiz_completed_pending_confirmation:
            if st.button("Complete Quiz", key="submit_quiz_button"):
                st.session_state.quiz_completed_pending_confirmation = True
        else:
            st.warning("Are you sure you want to submit the quiz? You cannot change your answers after submission.")
            col_ok, col_cancel = st.columns(2)
            with col_ok:
                if st.button("OK, Submit Quiz", key="confirm_submit"):
                    st.session_state.quiz_completed_pending_confirmation = False
                    st.session_state.quiz_completed = True
                    st.session_state.quiz_end_time = now  # End timer
                    # --- Scoring Logic ---
                    score = 0

                    for i, q in enumerate(st.session_state.question_data):
                        correct_answer = q["answer"]
                        student_answer_str = st.session_state.student_answers.get(str(i), "").strip()
                        try:
                            student_answer = float(student_answer_str)
                            # Determine tolerance based on decimals in correct_answer
                            # If answer has 2 decimals, allow ±0.05; if 4 decimals, allow ±0.0005
                            if isinstance(correct_answer, float):
                                str_ans = f"{correct_answer:.10f}".rstrip('0').rstrip('.')
                                if '.' in str_ans:
                                    decimals = len(str_ans.split('.')[-1])
                                else:
                                    decimals = 0
                                if decimals == 2:
                                    tolerance = 0.05
                                elif decimals == 4:
                                    tolerance = 0.0005
                                else:
                                    tolerance = 0.0001
                            else:
                                tolerance = 0.0001
                            if abs(student_answer - correct_answer) <= tolerance:
                                score += 1
                        except ValueError:
                            pass

                    st.session_state.marks = score
                    st.success(f"Quiz completed! Your score: {st.session_state.marks} out of {len(st.session_state.question_data)}")

                    # Save final score to database
                    conn = get_db_connection()
                    c = conn.cursor()
                    last_saved = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                    flat_question_params = {}
                    for q_idx, q_data in enumerate(st.session_state.question_data):
                        for param_name in q_data.get('col_names', []):
                            original_param_key = param_name.split('_', 1)[1]
                            flat_question_params[param_name] = q_data['params'].get(original_param_key, None)

                    try:
                        c.execute(
                            "INSERT OR REPLACE INTO quiz_data (roll_number, question_params, student_answers, marks, last_saved_at) VALUES (?, ?, ?, ?, ?)",
                            (st.session_state.roll_number, json.dumps(flat_question_params), json.dumps(st.session_state.student_answers), st.session_state.marks, last_saved)
                        )
                        conn.commit()
                        st.info("Final score and answers saved to database.")
                    except sqlite3.Error as e:
                        st.error(f"Error saving final score: {e}")
                    finally:
                        conn.close()

                    st.subheader("Correct Answers:")
                    for i, q in enumerate(st.session_state.question_data):
                        st.markdown(f"**Question {i+1}:** {q['question']}")
                        st.markdown(f"Your Answer: {st.session_state.student_answers.get(str(i), 'Not answered')}")
                        st.markdown(f"Correct Answer: {q['answer']:.4f}" if isinstance(q['answer'], float) else f"Correct Answer: {q['answer']}")
                        st.markdown("---")

            with col_cancel:
                if st.button("Cancel", key="cancel_submit"):
                    st.session_state.quiz_completed_pending_confirmation = False
                    st.info("Submission cancelled. You can continue answering.")
    elif st.session_state.quiz_completed:
        st.subheader("Quiz Results")
        st.success(f"You scored {st.session_state.marks} out of {len(st.session_state.question_data)} questions.")

    # Force rerun every second to update timer
    if not st.session_state.get('quiz_completed', False) and time_left.total_seconds() > 0:
        time.sleep(1)
        st.rerun()