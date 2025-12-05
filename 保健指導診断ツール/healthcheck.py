import streamlit as st

# --- タイトルと説明 ---
st.title("特定保健指導 階層化判定アプリ")
st.write("健診結果を入力すると、階層化（動機づけ支援・積極的支援）を自動判定します。")

# --- サイドバー：入力フォーム ---
st.header("数値入力フォーム")

# 1. 基本情報
st.subheader("1. 基本情報")
gender_option = st.radio("性別", ["男性", "女性"])
waist = st.number_input("腹囲(cm)", min_value=0.0, step=0.1)
bmi = st.number_input("BMI", min_value=0.0, step=0.1)

# 性別をシステム用の "1" か "2" に変換
gender = "1" if gender_option == "男性" else "2"


# 2. 検査値
st.subheader("2. 検査値（リスク判定）")
st.caption("※基準値を超えるか不明な場合は0のままにしてください")

# 血糖
bs = st.number_input("空腹時血糖(mg/dl)", min_value=0.0)
hba1c = st.number_input("HbA1c(%)", min_value=0.0, step=0.1)

# 脂質
tg = st.number_input("中性脂肪(mg/dl)", min_value=0.0)
hdl = st.number_input("HDLコレステロール(mg/dl)", min_value=0.0)

# 血圧
bp_sys = st.number_input("収縮期血圧(mmHg)", min_value=0.0)
bp_dia = st.number_input("拡張期血圧(mmHg)", min_value=0.0)

# 3. 喫煙
st.subheader("3. 生活習慣")
smoke_option = st.radio("喫煙習慣", ["なし", "あり"])
smoke_flg = True if smoke_option == "あり" else False


# --- 判定ボタン ---
if st.button("判定を実行する"):
    
    st.divider() # 区切り線
    st.subheader("診断結果")

    # === ロジック開始（前回のコードを移植） ===
    
    # 1. 内臓脂肪判定
    course_type = 0
    waist_limit = 85.0 if gender == "1" else 90.0

    if waist >= waist_limit:
        course_type = 1
        st.info(f"✅ 内臓脂肪型肥満（腹囲ルート）で判定します。（腹囲 {waist}cm）")
    elif bmi >= 25.0:
        course_type = 2
        st.info(f"✅ 内臓脂肪型肥満（BMIルート）で判定します。（BMI {bmi}）")
    else:
        st.success("🎉 肥満リスクはありません。【情報提供】レベルです。")
        st.stop() # ここで処理を止める

    # 2. リスクカウント
    metabolic_risks = 0
    risk_details = [] # 何のリスクがあったかメモするリスト

    # 血糖
    if bs >= 100 or hba1c >= 5.6:
        metabolic_risks += 1
        risk_details.append("血糖リスク")
    
    # 脂質
    is_lipid_risk = False
    if tg >= 150: is_lipid_risk = True
    if hdl > 0 and hdl < 40: is_lipid_risk = True
    if is_lipid_risk:
        metabolic_risks += 1
        risk_details.append("脂質リスク")

    # 血圧
    if bp_sys >= 130 or bp_dia >= 85:
        metabolic_risks += 1
        risk_details.append("血圧リスク")

    # 3. 喫煙判定（リスク1以上の場合のみ）
    smoking_risk = 0
    if metabolic_risks >= 1:
        if smoke_flg:
            smoking_risk = 1
            risk_details.append("喫煙リスク（追加）")
    
    # リスクの内訳を表示
    if len(risk_details) > 0:
        st.write(f"検出されたリスク: {', '.join(risk_details)}")
    else:
        st.write("検出された追加リスク: なし")

    # 4. 最終判定
    total_risks = metabolic_risks + smoking_risk
    
    result_text = ""
    result_color = "" # 結果によって色を変える

    if course_type == 1: # 腹囲ルート
        if total_risks >= 2:
            result_text = "【積極的支援】対象です"
            result_color = "error" # 赤色
        elif total_risks == 1:
            result_text = "【動機づけ支援】対象です"
            result_color = "warning" # 黄色
        else:
            result_text = "【情報提供】レベルです"
            result_color = "success" # 緑色

    elif course_type == 2: # BMIルート
        if total_risks >= 3:
            result_text = "【積極的支援】対象です"
            result_color = "error"
        elif total_risks >= 1:
            result_text = "【動機づけ支援】対象です"
            result_color = "warning"
        else:
            result_text = "【情報提供】レベルです"
            result_color = "success"

    # 結果を派手に表示！
    if result_color == "error":
        st.error(f"判定結果: {result_text}")
    elif result_color == "warning":
        st.warning(f"判定結果: {result_text}")
    else:
        st.success(f"判定結果: {result_text}")

else:
    st.info("数値を入力して、「判定を実行する」ボタンを押してください。")