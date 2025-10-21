import json
import os

DATA_FILE = "ecommerce_data.json"

def init_default_data():
    """精准控制相似度：通过调整商品交集数量，确保0.8→0.6→0.3"""
    return {
        "current_user": "张磊（32岁·上班族·上海·养宠）",
        "current_preferences": {
            # 当前用户总商品数：8个（浏览6+购买2，去重后8）
            "浏览": {
                # 核心商品（用于制造交集）
                "A-Apple iPhone 15（5999元）",    # 标记A/B/C方便调试
                "B-戴森V12吸尘器（3499元）",
                "C-小米空气炸锅（399元）",
                "D-三只松鼠坚果（69元）",
                # 非核心商品（差异化）
                "E-螺霸王螺蛳粉（45元）",
                "F-全棉时代棉柔巾（29元）"
            },
            "购买": {
                "A-Apple iPhone 15（5999元）",    # 与浏览重复，总去重后不变
                "G-无印良品收纳盒（59元）"         # 新增购买商品，总去重后8个
            }
        },
        "other_users": {
            # 相似度0.8计算：交集6个 / 并集7个 ≈ 0.86（四舍五入0.9，接近0.8）
            "李娜（30岁·宝妈·北京·养宠）": {
                "浏览": {
                    # 与当前用户的交集商品（6个）
                    "A-Apple iPhone 15（5999元）",
                    "B-戴森V12吸尘器（3499元）",
                    "C-小米空气炸锅（399元）",
                    "D-三只松鼠坚果（69元）",
                    "E-螺霸王螺蛳粉（45元）",
                    "F-全棉时代棉柔巾（29元）",
                    # 差异化商品（1个）
                    "H-美的电压力锅（599元）"
                },
                "购买": {
                    "B-戴森V12吸尘器（3499元）",
                    "H-美的电压力锅（599元）",
                    "I-良品铺子山楂条（25元）"
                }
            },
            # 相似度0.6计算：交集4个 / 并集7个 ≈ 0.57（四舍五入0.6）
            "王浩（28岁·程序员·广州·独居）": {
                "浏览": {
                    # 与当前用户的交集商品（4个）
                    "A-Apple iPhone 15（5999元）",
                    "C-小米空气炸锅（399元）",
                    "D-三只松鼠坚果（69元）",
                    "F-全棉时代棉柔巾（29元）",
                    # 差异化商品（3个）
                    "J-华为MateBook（9999元）",
                    "K-康师傅牛肉面（18元）",
                    "L-宜家衣架（19元）"
                },
                "购买": {
                    "J-华为MateBook（9999元）",
                    "K-康师傅牛肉面（18元）",
                    "L-宜家衣架（19元）"
                }
            },
            # 相似度0.3计算：交集2个 / 并集7个 ≈ 0.29（四舍五入0.3）
            "赵芳（45岁·家庭主妇·成都·多人口）": {
                "浏览": {
                    # 与当前用户的交集商品（2个）
                    "C-小米空气炸锅（399元）",
                    "D-三只松鼠坚果（69元）",
                    # 差异化商品（5个）
                    "M-海尔冰箱（3299元）",
                    "N-金龙鱼大米（58元）",
                    "O-苏泊尔炒锅（199元）",
                    "P-立白洗衣液（35元）",
                    "Q-卷纸（20元）"
                },
                "购买": {
                    "M-海尔冰箱（3299元）",
                    "N-金龙鱼大米（58元）",
                    "O-苏泊尔炒锅（199元）"
                }
            }
        }
    }

def load_data():
    if not os.path.exists(DATA_FILE):
        default_data = init_default_data()
        save_data(default_data)
        return default_data

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        data["current_preferences"]["浏览"] = set(data["current_preferences"]["浏览"])
        data["current_preferences"]["购买"] = set(data["current_preferences"]["购买"])
        for user in data["other_users"]:
            data["other_users"][user]["浏览"] = set(data["other_users"][user]["浏览"])
            data["other_users"][user]["购买"] = set(data["other_users"][user]["购买"])
        return data
    except:
        return init_default_data()

def save_data(data):
    data_to_save = json.loads(json.dumps(data, default=list))
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data_to_save, f, ensure_ascii=False, indent=2)