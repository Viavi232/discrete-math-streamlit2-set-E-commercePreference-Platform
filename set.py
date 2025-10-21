import streamlit as st
import pandas as pd
from collections import defaultdict
from data_handler import load_data, save_data


# ---------------------- 核心推荐算法（保持不变） ----------------------
def calculate_jaccard(current, other):
    A = current["浏览"].union(current["购买"])
    B = other["浏览"].union(other["购买"])
    intersection = A & B
    union = A | B
    return round(len(intersection) / len(union), 2) if union else 0.0, intersection


def get_top3_similar_users(current_prefs, other_users):
    similar_list = []
    for user_name, user_prefs in other_users.items():
        sim_score, common_items = calculate_jaccard(current_prefs, user_prefs)
        if sim_score > 0:
            similar_list.append((user_name, sim_score, common_items, user_prefs))
    similar_list.sort(key=lambda x: x[1], reverse=True)
    return similar_list[:3]


def generate_recommendations(top3_users, current_prefs):
    current_all = current_prefs["浏览"].union(current_prefs["购买"])
    recommendations = {
        "common_goods": defaultdict(list),
        "suggested_goods": []
    }

    # 1. 统计共同偏好商品
    for user_name, sim_score, common_items, _ in top3_users:
        for item in common_items:
            recommendations["common_goods"][item].append(f"{user_name}（相似度：{sim_score}）")

    # 2. 筛选推荐商品（B-A）
    for user_name, sim_score, _, user_prefs in top3_users:
        user_purchased = user_prefs["购买"]
        to_suggest = user_purchased - current_all
        for item in to_suggest:
            recommendations["suggested_goods"].append({
                "name": item,
                "reason": f"{user_name}购买过，与您相似度：{sim_score}"
            })

    return recommendations


# ---------------------- 页面交互（删除按钮紧跟商品，保持不变） ----------------------
def preference_page():
    st.title("🛒 通用电商偏好设置")
    st.markdown("支持数码、家电、食品、家居等全品类商品")

    # 1. 用户信息设置
    with st.container(border=True):
        st.subheader("1. 您的信息")
        new_user_info = st.text_input(
            "输入您的信息（例：李华·28岁·深圳·独居）",
            value=st.session_state.current_user
        )
        if new_user_info != st.session_state.current_user:
            st.session_state.current_user = new_user_info
            st.success("用户信息已更新")

    # 2. 浏览记录管理（删除按钮紧跟商品）
    with st.container(border=True):
        st.subheader("2. 浏览过的商品")
        new_browse = st.text_input(
            "添加商品（例：百草味 芒果干·35元·100g）",
            key="browse_input"
        )
        if st.button("添加到浏览", key="add_browse") and new_browse.strip():
            st.session_state.current_preferences["浏览"].add(new_browse.strip())
            st.success(f"已添加：{new_browse.strip()}")

        st.markdown("### 已浏览商品列表：")
        if st.session_state.current_preferences["浏览"]:
            for item in st.session_state.current_preferences["浏览"]:
                col_item, col_del = st.columns([10, 1])
                with col_item:
                    st.markdown(f"📌 {item}")
                with col_del:
                    if st.button("×", key=f"del_browse_{item}", help="删除该商品"):
                        st.session_state.current_preferences["浏览"].remove(item)
                        st.rerun()
        else:
            st.info("暂无浏览记录，可添加商品")

    # 3. 购买记录管理（删除按钮紧跟商品）
    with st.container(border=True):
        st.subheader("3. 购买过的商品")
        new_purchase = st.text_input(
            "添加商品（例：维达 卷纸·45元·20卷）",
            key="purchase_input"
        )
        if st.button("添加到购买", key="add_purchase") and new_purchase.strip():
            st.session_state.current_preferences["购买"].add(new_purchase.strip())
            st.success(f"已添加：{new_purchase.strip()}")

        st.markdown("### 已购买商品列表：")
        if st.session_state.current_preferences["购买"]:
            for item in st.session_state.current_preferences["购买"]:
                col_item, col_del = st.columns([10, 1])
                with col_item:
                    st.markdown(f"🛒 {item}")
                with col_del:
                    if st.button("×", key=f"del_purchase_{item}", help="删除该商品"):
                        st.session_state.current_preferences["购买"].remove(item)
                        st.rerun()
        else:
            st.info("暂无购买记录，可添加商品")

    # 跳转推荐页
    if st.button("查看推荐结果", type="primary", use_container_width=True):
        save_data({
            "current_user": st.session_state.current_user,
            "current_preferences": st.session_state.current_preferences,
            "other_users": st.session_state.other_users
        })
        st.session_state.page = "recommendation"
        st.rerun()


def recommendation_page():
    st.title("🎯 通用电商个性化推荐")
    st.subheader(f"当前用户：{st.session_state.current_user}")

    # 1. 展示当前偏好
    with st.container(border=True):
        st.subheader("您的商品偏好")
        col_browse, col_purchase = st.columns(2)
        with col_browse:
            st.markdown("#### 浏览过：")
            for item in st.session_state.current_preferences["浏览"]:
                st.markdown(f"📌 {item}")
        with col_purchase:
            st.markdown("#### 购买过：")
            for item in st.session_state.current_preferences["购买"]:
                st.markdown(f"🛒 {item}")

    # 2. 获取推荐数据（自动按0.8→0.6→0.3排序）
    top3_similar = get_top3_similar_users(
        st.session_state.current_preferences,
        st.session_state.other_users
    )
    rec_data = generate_recommendations(top3_similar, st.session_state.current_preferences)

    # 3. 展示相似用户（明确显示相似度0.8→0.6→0.3）
    with st.container(border=True):
        st.subheader("相似用户（Top3·相似度梯度：0.8→0.6→0.3）")
        if top3_similar:
            sim_df = pd.DataFrame([
                {
                    "排名": idx + 1,
                    "用户信息": user,
                    "与您的相似度": score,
                    "共同商品数": len(common)
                }
                for idx, (user, score, common, _) in enumerate(top3_similar)
            ])
            st.dataframe(sim_df, hide_index=True, use_container_width=True)
        else:
            st.info("暂无相似用户")

    # 4. 展示共同偏好商品（含食品/家居）
    with st.container(border=True):
        st.subheader("共同偏好商品（您与相似用户都关注）")
        if rec_data["common_goods"]:
            for item, users in rec_data["common_goods"].items():
                st.markdown(f"🤝 **{item}** —— 相似用户：{', '.join(users)}")
        else:
            st.info("暂无共同偏好商品")

    # 5. 展示推荐商品（含食品/家居）
    with st.container(border=True):
        st.subheader("为您推荐（相似用户已购买·您未浏览）")
        if rec_data["suggested_goods"]:
            for goods in rec_data["suggested_goods"]:
                st.markdown(f"🎯 **{goods['name']}** —— {goods['reason']}")
        else:
            st.info("暂无新推荐")

    # 返回偏好页
    if st.button("返回偏好设置", use_container_width=True):
        st.session_state.page = "preference"
        st.rerun()


# ---------------------- 程序入口 ----------------------
def main():
    if "data_loaded" not in st.session_state:
        ecommerce_data = load_data()
        st.session_state.current_user = ecommerce_data["current_user"]
        st.session_state.current_preferences = ecommerce_data["current_preferences"]
        st.session_state.other_users = ecommerce_data["other_users"]
        st.session_state.page = "preference"
        st.session_state.data_loaded = True

    if st.session_state.page == "preference":
        preference_page()
    elif st.session_state.page == "recommendation":
        recommendation_page()


if __name__ == "__main__":
    main()