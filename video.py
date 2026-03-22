import streamlit as st
import pandas as pd
import os
from PIL import Image

# ================= 1. 环境初始化 =================
# 自动创建一个 images 文件夹用于存放上传的图片
UPLOAD_DIR = "images"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# 生成一个默认的占位头像（防止刚运行时找不到图片报错）
DEFAULT_AVATAR = os.path.join(UPLOAD_DIR, "default.png")
if not os.path.exists(DEFAULT_AVATAR):
    img = Image.new('RGB', (200, 200), color=(200, 200, 200))
    img.save(DEFAULT_AVATAR)

# ================= 2. 页面配置与状态 =================
st.set_page_config(page_title="星耀主播每日业绩排行榜", page_icon="🏆", layout="wide")

if 'streamers' not in st.session_state:
    st.session_state.streamers = pd.DataFrame({
        '姓名': ['Alice', 'Bob', 'Charlie', 'Diana'],
        '照片': [DEFAULT_AVATAR, DEFAULT_AVATAR, DEFAULT_AVATAR, DEFAULT_AVATAR], # 使用本地路径
        '业绩': [12500, 8900, 15600, 4200]
    })

def get_sorted_streamers():
    return st.session_state.streamers.sort_values(by='业绩', ascending=False).reset_index(drop=True)

# ================= 3. 页面侧边栏：后台管理区 =================
with st.sidebar:
    st.header("⚙️ 主播数据管理")
    st.markdown("---")
    
    # 1. 添加新主播 (支持本地图片上传)
    st.subheader("➕ 添加新主播")
    new_name = st.text_input("主播姓名")
    
    # 替换原本的 text_input，使用文件上传组件
    uploaded_file = st.file_uploader("上传主播照片", type=['png', 'jpg', 'jpeg'])
    new_score = st.number_input("初始业绩", min_value=0, value=0, step=100)
    
    if st.button("添加主播", use_container_width=True):
        if new_name:
            # 处理图片保存逻辑
            if uploaded_file is not None:
                # 将上传的文件保存到本地 images 文件夹
                file_path = os.path.join(UPLOAD_DIR, uploaded_file.name)
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
            else:
                # 如果没有上传，使用默认头像
                file_path = DEFAULT_AVATAR

            new_row = pd.DataFrame({'姓名': [new_name], '照片': [file_path], '业绩': [new_score]})
            st.session_state.streamers = pd.concat([st.session_state.streamers, new_row], ignore_index=True)
            st.success(f"已成功添加主播 {new_name}！")
            st.rerun()
        else:
            st.error("请输入主播姓名！")
            
    st.markdown("---")

    # 2. 更新主播业绩
    st.subheader("📈 更新业绩")
    current_names = get_sorted_streamers()['姓名'].tolist()
    if current_names:
        update_name = st.selectbox("选择主播", current_names, key="update_select")
        update_score = st.number_input("最新业绩", min_value=0, step=100, key="update_score")
        if st.button("更新业绩并重新排序", type="primary", use_container_width=True):
            st.session_state.streamers.loc[st.session_state.streamers['姓名'] == update_name, '业绩'] = update_score
            st.success(f"{update_name} 的业绩已更新为 {update_score}！")
            st.rerun()
            
    st.markdown("---")

    # 3. 删除旧主播
    st.subheader("🗑️ 删除主播")
    if current_names:
        delete_name = st.selectbox("选择要删除的主播", current_names, key="delete_select")
        if st.button("确认删除", use_container_width=True):
            st.session_state.streamers = st.session_state.streamers[st.session_state.streamers['姓名'] != delete_name]
            st.warning(f"已删除主播 {delete_name}！")
            st.rerun()

# ================= 4. 页面主内容：前台展示区 =================
st.title("🏆 今日主播业绩排行榜")
st.markdown("实时更新，见证每一次超越！")

df_sorted = get_sorted_streamers()

# --- 顶部的冠亚季军特殊展示区 ---
if len(df_sorted) > 0:
    st.markdown("### 🌟 荣耀三甲")
    cols = st.columns(3)
    medals = ["🥇 冠军", "🥈 亚军", "🥉 季军"]
    
    for i in range(min(3, len(df_sorted))):
        with cols[i]:
            row = df_sorted.iloc[i]
            with st.container(border=True): # 添加卡片边框
                st.markdown(f"#### {medals[i]}")
                # 渲染本地图片
                st.image(row['照片'], use_container_width=True) 
                st.markdown(f"### {row['姓名']}")
                st.markdown(f"**业绩: ¥ {row['业绩']:,}**")

st.markdown("---")

# --- 完整排行榜列表 (放弃表格，使用自定义 UI 渲染) ---
st.markdown("### 📊 完整榜单")

if len(df_sorted) > 0:
    # 建立表头
    header_col1, header_col2, header_col3, header_col4 = st.columns([1, 2, 4, 3])
    with header_col1: st.markdown("**排名**")
    with header_col2: st.markdown("**头像**")
    with header_col3: st.markdown("**姓名**")
    with header_col4: st.markdown("**当前业绩**")
    st.markdown("---")

    # 循环遍历渲染每一行
    for index, row in df_sorted.iterrows():
        col1, col2, col3, col4 = st.columns([1, 2, 4, 3], vertical_alignment="center")
        
        with col1:
            st.subheader(f"#{index + 1}")
        with col2:
            st.image(row['照片'], width=60) # 控制列表里的头像尺寸
        with col3:
            st.markdown(f"#### {row['姓名']}")
        with col4:
            st.markdown(f"#### ¥ {row['业绩']:,}")
        
        # 行与行之间的分割线
        st.divider()
else:
    st.info("当前暂无主播数据，请在左侧添加。")