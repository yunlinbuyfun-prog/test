import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# 設定頁面配置 (必須是第一個 Streamlit 指令)
st.set_page_config(
    page_title="CSV 數據分析神器",
    page_icon="📊",
    layout="wide"
)

# --- 應用程式標題與介紹 ---
st.title("📊 CSV 數據分析與視覺化工具")
st.markdown("""
這是一個通用的數據分析應用程式。
請上傳您的 **CSV 檔案**，系統將自動進行解析並讓您自訂圖表。
**特色：** 支援繁體中文顯示，互動式圖表。
""")

# --- 側邊欄：檔案上傳 ---
st.sidebar.header("1. 上傳資料")
uploaded_file = st.sidebar.file_uploader("請選擇 CSV 檔案", type=["csv"])

# --- 核心邏輯 ---
if uploaded_file is not None:
    # 嘗試讀取檔案 (處理編碼問題，這是中文環境常見的痛點)
    try:
        df = pd.read_csv(uploaded_file, encoding='utf-8')
    except UnicodeDecodeError:
        try:
            # 如果 utf-8 失敗，嘗試 big5 (常見於 Excel 輸出的 CSV)
            uploaded_file.seek(0)
            df = pd.read_csv(uploaded_file, encoding='big5')
        except Exception as e:
            st.error(f"檔案讀取失敗，請確認編碼格式。錯誤訊息: {e}")
            st.stop()

    # --- 側邊欄：過濾器 (可選功能) ---
    st.sidebar.header("2. 資料過濾 (選填)")
    # 取得所有欄位
    all_columns = df.columns.tolist()
    
    # --- 主要內容區 ---
    
    # 分頁顯示不同功能
    tab1, tab2, tab3 = st.tabs(["📋 資料預覽", "📈 繪圖分析", "🧮 統計摘要"])

    with tab1:
        st.subheader("資料集預覽")
        st.write(f"資料大小: {df.shape[0]} 列, {df.shape[1]} 欄")
        st.dataframe(df, use_container_width=True)
        
        st.subheader("檢查遺漏值")
        missing_data = df.isnull().sum()
        if missing_data.sum() > 0:
            st.warning("警告：偵測到資料中有遺漏值 (NaN)")
            st.write(missing_data[missing_data > 0])
        else:
            st.success("太棒了！資料中沒有遺漏值。")

    with tab2:
        st.subheader("自訂視覺化圖表")
        
        # 選擇圖表類型
        chart_type = st.selectbox(
            "選擇圖表類型",
            ["長條圖 (Bar Chart)", "折線圖 (Line Chart)", "散佈圖 (Scatter Plot)", 
             "圓餅圖 (Pie Chart)", "盒鬚圖 (Box Plot)", "相關係數熱力圖 (Correlation Heatmap)"]
        )

        # 根據圖表類型顯示不同的設定選項
        col1, col2, col3 = st.columns(3)
        
        # 用於存放繪圖物件
        fig = None
        
        # 區分數值欄位和類別欄位，方便使用者選擇
        numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()

        try:
            if "熱力圖" in chart_type:
                if len(numeric_cols) > 1:
                    st.write("顯示數值欄位之間的相關性：")
                    corr_matrix = df[numeric_cols].corr()
                    fig = px.imshow(
                        corr_matrix, 
                        text_auto=True, 
                        aspect="auto",
                        color_continuous_scale='RdBu_r',
                        title="數值欄位相關係數熱力圖"
                    )
                else:
                    st.warning("需要至少兩個數值欄位才能繪製熱力圖。")

            elif "圓餅圖" in chart_type:
                with col1:
                    pie_names = st.selectbox("標籤欄位 (Names)", all_columns)
                with col2:
                    pie_values = st.selectbox("數值欄位 (Values)", numeric_cols)
                
                if pie_names and pie_values:
                    fig = px.pie(df, names=pie_names, values=pie_values, title=f"{pie_names} 分佈圓餅圖")

            else:
                # 通用設定 (X軸, Y軸, 分組顏色)
                with col1:
                    x_axis = st.selectbox("選擇 X 軸", all_columns)
                with col2:
                    y_axis = st.selectbox("選擇 Y 軸", numeric_cols) if "盒鬚圖" not in chart_type else None
                with col3:
                    color_encode = st.selectbox("顏色分組 (Color) [選填]", [None] + all_columns)

                if "長條圖" in chart_type:
                    fig = px.bar(df, x=x_axis, y=y_axis, color=color_encode, title=f"{x_axis} 與 {y_axis} 的長條圖", text_auto=True)
                
                elif "折線圖" in chart_type:
                    fig = px.line(df, x=x_axis, y=y_axis, color=color_encode, markers=True, title=f"{x_axis} 與 {y_axis} 的趨勢圖")
                
                elif "散佈圖" in chart_type:
                    size_encode = st.selectbox("點的大小 (Size) [選填]", [None] + numeric_cols)
                    fig = px.scatter(df, x=x_axis, y=y_axis, color=color_encode, size=size_encode, title=f"{x_axis} 與 {y_axis} 的散佈圖")
                
                elif "盒鬚圖" in chart_type:
                    # 盒鬚圖通常 X 是類別，Y 是數值
                    y_box = st.selectbox("選擇數值分佈 (Y 軸)", numeric_cols)
                    fig = px.box(df, x=x_axis, y=y_box, color=color_encode, title=f"{x_axis} 的 {y_box} 分佈情形")

            # --- 顯示圖表 ---
            if fig:
                # 設定中文字型顯示優化 (Plotly 通常預設支援，但這裡做個保險)
                fig.update_layout(font=dict(family="Microsoft JhengHei, Arial, sans-serif"))
                st.plotly_chart(fig, use_container_width=True)
                
        except Exception as e:
            st.error(f"繪圖發生錯誤，可能是資料類型不符。錯誤訊息: {e}")

    with tab3:
        st.subheader("敘述性統計")
        if len(numeric_cols) > 0:
            st.dataframe(df.describe(), use_container_width=True)
        else:
            st.info("此資料集沒有數值欄位可供統計。")
            
        st.divider()
        st.subheader("欄位詳細資訊")
        # 製作一個簡單的欄位資訊表
        dtypes_df = pd.DataFrame(df.dtypes, columns=['資料型態'])
        dtypes_df['非空值數量'] = df.count()
        dtypes_df['唯一值數量'] = df.nunique()
        st.dataframe(dtypes_df, use_container_width=True)

else:
    # 如果未上傳檔案，顯示歡迎畫面
    st.info("👈 請從左側側邊欄上傳 CSV 檔案以開始分析。")
    
    # 產生範例資料按鈕
    if st.button("使用範例資料試用"):
        # 建立一個帶有中文的範例 DataFrame
        data = {
            '產品名稱': ['筆記型電腦', '智慧型手機', '平板電腦', '無線耳機', '智慧手錶', '筆記型電腦', '智慧型手機'],
            '銷售月份': ['一月', '一月', '一月', '一月', '一月', '二月', '二月'],
            '銷售數量': [50, 120, 30, 80, 45, 60, 130],
            '單價': [30000, 20000, 15000, 5000, 8000, 30000, 20000],
            '顧客滿意度': [4.5, 4.2, 4.0, 4.8, 3.9, 4.6, 4.3]
        }
        df_sample = pd.DataFrame(data)
        df_sample['總銷售額'] = df_sample['銷售數量'] * df_sample['單價']
        
        st.success("已載入範例資料！請切換分頁查看圖表。")
        st.dataframe(df_sample, use_container_width=True)
        
        # 為了讓邏輯簡單，這裡僅顯示資料，若要完整互動建議使用者下載此 csv 再上傳
        st.caption("提示：請將上表複製或存為 CSV 上傳，即可體驗完整繪圖功能。")