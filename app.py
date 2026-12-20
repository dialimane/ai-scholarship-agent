import streamlit as st
import asyncio
import json
import os
import tkinter as tk
from tkinter import simpledialog
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from browser_use import Agent, Controller

load_dotenv()

# --- إعداد الصفحة والتنسيق الجمالي (RTL) ---
st.set_page_config(page_title="وكيل المنح الذكي", page_icon="🎓", layout="wide")

st.markdown("""
<style>
    .stApp { direction: rtl; text-align: right; }
    .stTextInput input, .stTextArea textarea, .stSelectbox div { direction: rtl; text-align: right; }
    .block-container { padding-top: 2rem; }
    h1, h2, h3 { color: #1E88E5; }
</style>
""", unsafe_allow_html=True)

st.title("🎓 وكيل التقديم التلقائي على الجامعات والمنح")
st.caption("ارفع وثائقك، املأ بياناتك مرة واحدة، واترك الذكاء الاصطناعي يسجل عنك ويسألك فقط عند الحاجة.")

DOCS_DIR = os.path.abspath("docs")
PROFILE_FILE = "profile.json"
os.makedirs(DOCS_DIR, exist_ok=True)

# --- تحميل البيانات المحفوظة سابقاً إن وجدت ---
def load_saved_profile():
    if os.path.exists(PROFILE_FILE):
        try:
            with open(PROFILE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

saved = load_saved_profile()
p_info = saved.get("personal_info", {})
g_info = saved.get("guardian_info", {})
e_info = saved.get("education_info", {})

# --- تقسيم الواجهة إلى 3 تبويبات أنيقة ---
tab1, tab2, tab3 = st.tabs(["👤 البيانات الشخصية والعائلية", "🏫 التعليم والوثائق", "🚀 الجامعات والتشغيل"])

with tab1:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("معلوماتك الشخصية")
        first_name = st.text_input("الاسم (First Name)", value=p_info.get("first_name", "Dia Eddine"))
        last_name = st.text_input("اللقب (Last Name)", value=p_info.get("last_name", "Limane"))
        dob = st.text_input("تاريخ الميلاد (YYYY-MM-DD)", value=p_info.get("date_of_birth", "2008-01-01"))
        gender = st.selectbox("الجنس", ["Male", "Female"], index=0 if p_info.get("gender", "Male") == "Male" else 1)
        phone = st.text_input("رقم هاتفك (مع رمز الدولة)", value=p_info.get("phone", "+213"))
        email = st.text_input("البريد الإلكتروني (Gmail)", value=p_info.get("email", "limanediaedden@gmail.com"))
        password = st.text_input("كلمة السر للحسابات الجديدة", value=p_info.get("password_for_portals", "StrongPass@2027!"), type="password")
        passport_num = st.text_input("رقم جواز السفر (إن وجد)", value=p_info.get("passport_number", ""))

    with c2:
        st.subheader("العنوان وبيانات الولي (الطوارئ)")
        nationality = st.text_input("الجنسية", value=p_info.get("nationality", "Algeria"))
        city = st.text_input("المدينة / الولاية", value=p_info.get("city", "Touggourt"))
        neighborhood = st.text_input("الحي / العنوان الكامل", value=p_info.get("address", ""))
        postal_code = st.text_input("الرمز البريدي (Postal Code)", value=p_info.get("postal_code", "30200"))
        
        st.divider()
        guardian_name = st.text_input("اسم الولي الكامل (الأب / الوصي)", value=g_info.get("name", "Bachir Limane"))
        guardian_relation = st.text_input("صلة القرابة", value=g_info.get("relationship", "Father"))
        guardian_phone = st.text_input("رقم هاتف الولي", value=g_info.get("phone", "+213"))
        guardian_job = st.text_input("مهنة الولي (تُطلب كثيراً)", value=g_info.get("occupation", ""))

with tab2:
    c3, c4 = st.columns(2)
    with c3:
        st.subheader("المسار الدراسي")
        high_school = st.text_input("اسم الثانوية التي درست فيها", value=e_info.get("high_school_name", ""))
        grad_year = st.text_input("سنة الحصول على البكالوريا", value=e_info.get("graduation_year", "2026"))
        bac_gpa = st.text_input("معدل البكالوريا (من 20)", value=e_info.get("bac_gpa", ""))
        major = st.text_input("التخصص المطلوب في المنحة", value=e_info.get("major", "Computer Science"))
        degree = st.selectbox("الدرجة العلمية المطلوبة", ["Bachelor / Undergraduate", "Master", "PhD"], index=0)

    with c4:
        st.subheader("رفع الوثائق (اترك غير المتوفر فارغاً)")
        passport_file = st.file_uploader("جواز السفر (Passport)", type=["pdf", "jpg", "png"])
        bac_file = st.file_uploader("كشف نقاط البكالوريا (Transcript)", type=["pdf", "jpg", "png"])
        cv_file = st.file_uploader("السيرة الذاتية (CV)", type=["pdf"])
        photo_file = st.file_uploader("صورة شمسية شخصية (Photo)", type=["jpg", "png"])
        ielts_file = st.file_uploader("شهادة اللغة (اختياري)", type=["pdf"])
        rec_file = st.file_uploader("رسالة توصية (اختياري)", type=["pdf"])

# --- دالة حفظ الملفات المرفوعة ---
def save_uploaded_file(uploaded_file, filename, old_path=None):
    if uploaded_file is not None:
        file_path = os.path.join(DOCS_DIR, filename)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        return file_path.replace("\\", "/")
    return old_path

# --- بناء قاموس البيانات الحالي ---
old_docs = saved.get("documents", {})
current_profile = {
    "personal_info": {
        "first_name": first_name,
        "last_name": last_name,
        "date_of_birth": dob,
        "gender": gender,
        "phone": phone,
        "email": email,
        "password_for_portals": password,
        "passport_number": passport_num or None,
        "nationality": nationality,
        "city": city,
        "address": neighborhood or None,
        "postal_code": postal_code or None
    },
    "guardian_info": {
        "name": guardian_name,
        "relationship": guardian_relation,
        "phone": guardian_phone,
        "occupation": guardian_job or None
    },
    "education_info": {
        "high_school_name": high_school or None,
        "graduation_year": grad_year,
        "bac_gpa": bac_gpa or None,
        "major": major,
        "degree": degree
    },
    "documents": {
        "passport": save_uploaded_file(passport_file, "passport.pdf", old_docs.get("passport")),
        "high_school_transcript": save_uploaded_file(bac_file, "bac.pdf", old_docs.get("high_school_transcript")),
        "cv": save_uploaded_file(cv_file, "cv.pdf", old_docs.get("cv")),
        "personal_photo": save_uploaded_file(photo_file, "photo.jpg", old_docs.get("personal_photo")),
        "ielts_certificate": save_uploaded_file(ielts_file, "ielts.pdf", old_docs.get("ielts_certificate")),
        "recommendation_letter": save_uploaded_file(rec_file, "recommendation.pdf", old_docs.get("recommendation_letter"))
    }
}

# --- أداة "اسأل المستخدم" (تفتح نافذة منبثقة عند نقص أي معلومة) ---
controller = Controller()

@controller.action('Ask the user for missing information or OTP code when a required field is not in the profile')
def ask_user_for_info(question: str) -> str:
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    answer = simpledialog.askstring("🤖 الوكيل يحتاج مساعدتك", f"المعلومة المطلوبة لإكمال التسجيل:\n\n{question}", parent=root)
    root.destroy()
    if answer:
        return f"User provided this answer: {answer}"
    return "User skipped this question. Treat it as optional or save draft if required."

# --- دالة تشغيل الوكيل ---
async def apply_to_university(uni_name, profile_data):
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        api_key=os.getenv("GOOGLE_API_KEY")
    )

    task_prompt = f"""
    أنت وكيل ذكي مهمتك التقديم على منحة/قبول جامعي في: {uni_name}.

    بيانات الطالب والوثائق المتوفرة:
    {json.dumps(profile_data, ensure_ascii=False, indent=2)}

    اتبع هذه القواعد بدقة:
    1. ابحث عن بوابة التقديم الرسمية للطلاب الدوليين للجامعة المستهدفة وافتحها.
    2. أنشئ حساباً جديداً (أو سجل الدخول إن كان موجوداً) باستخدام الإيميل وكلمة السر في البيانات.
    3. إذا طلب الموقع كود تفعيل (OTP) أو معلومة نصية إجبارية غير موجودة في البيانات (قيمتها null أو غير مذكورة)، استخدم الأداة `ask_user_for_info` فوراً لسؤال المستخدم ثم أكمل التسجيل بإجابته.
    4. بالنسبة للوثائق (ملفات PDF/صور): إذا كانت قيمتها null وكان الحقل اختيارياً تخطَّه، أما إذا كان إجبارياً فاحفظ الطلب كمسودة واذكر اسم الوثيقة الناقصة في التقرير.
    5. احفظ الطلب كمسودة (Save Draft) قبل الضغط على زر الإرسال النهائي (Submit)، وأعطني تقريراً ملخصاً بما تم إنجازه.
    """

    agent = Agent(task=task_prompt, llm=llm, controller=controller)
    result = await agent.run()
    return result.final_result()

with tab3:
    st.subheader("قائمة الجامعات المستهدفة (جامعة في كل سطر)")
    universities_text = st.text_area(
        "أدخل أسماء الجامعات أو روابط بوابات التقديم:",
        value="Jiangsu University\nNUIST Nanjing\nUniversity of Camerino\nUniversity of Messina",
        height=200
    )

    col_btn1, col_btn2 = st.columns([1, 2])
    with col_btn1:
        if st.button("💾 حفظ بياناتي فقط", use_container_width=True):
            with open(PROFILE_FILE, "w", encoding="utf-8") as f:
                json.dump(current_profile, f, ensure_ascii=False, indent=2)
            st.success("تم حفظ جميع بياناتك في profile.json بنجاح!")

    with col_btn2:
        start_btn = st.button("🚀 احفظ البيانات وابدأ التقديم الآن", type="primary", use_container_width=True)

    if start_btn:
        # حفظ تلقائي قبل البدء
        with open(PROFILE_FILE, "w", encoding="utf-8") as f:
            json.dump(current_profile, f, ensure_ascii=False, indent=2)

        uni_list = [u.strip() for u in universities_text.split("\n") if u.strip()]
        if not uni_list:
            st.error("الرجاء إدخال جامعة واحدة على الأقل.")
        elif not os.getenv("GOOGLE_API_KEY"):
            st.error("مفتاح GOOGLE_API_KEY غير موجود في ملف .env")
        else:
            st.info(f"جاري البدء بالعمل على {len(uni_list)} جامعة بالترتيب...")
            for index, uni in enumerate(uni_list, start=1):
                st.markdown(f"### 🏫 ({index}/{len(uni_list)}) جاري العمل على: **{uni}**")
                with st.spinner(f"الوكيل يعمل الآن على {uni}... (راقب الشاشة لأي نافذة سؤال)"):
                    try:
                        report = asyncio.run(apply_to_university(uni, current_profile))
                        st.success(f"انتهى العمل على {uni}")
                        st.write(report)
                    except Exception as e:
                        st.error(f"حدث خطأ مع {uni}: {e}")
            st.balloons()
            st.success("تم الانتهاء من جميع الجامعات في القائمة!")